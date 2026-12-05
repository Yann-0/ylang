"""Human promotion and rejection of prompt candidates."""

from __future__ import annotations

import difflib
import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ylang.importer.convert import normalize_body
from ylang.importer.evaluate import measure_template_observational
from ylang.importer.policy import MAX_INGEST_ITEMS
from ylang.importer.source_store import PromptSourceStore
from ylang.importer.source_types import (
    PUBLIC_BULK_PROMOTE_SOURCE_IDS,
    RiskLevel,
    SourceItem,
)
from ylang.library.store import Library
from ylang.library.types import Template, TemplateParam

if TYPE_CHECKING:
    from ylang.usage.store import UsageStore


class PromotionError(ValueError):
    """Raised when a candidate cannot be promoted."""


def candidate_diff_text(item: SourceItem, library: Library) -> str:
    """Unified diff against previous upstream body or linked local template."""
    old = item.previous_body or ""
    if not old and item.linked_template_id:
        template = library.recall(item.linked_template_id)
        if template is not None:
            old = template.body
    if not old:
        return item.body
    return "".join(
        difflib.unified_diff(
            old.splitlines(keepends=True),
            item.body.splitlines(keepends=True),
            fromfile="local-or-previous",
            tofile="upstream",
        )
    )


def _params_from_item(item: SourceItem) -> list[TemplateParam]:
    try:
        raw = json.loads(item.params_json)
    except json.JSONDecodeError:
        raw = None
    if not isinstance(raw, list) or not raw:
        _body, params = normalize_body(item.body)
        return params
    params: list[TemplateParam] = []
    for entry in raw:
        if not isinstance(entry, dict) or "name" not in entry:
            continue
        params.append(
            TemplateParam(
                name=str(entry["name"]),
                description=str(entry.get("description") or ""),
                default=entry.get("default"),
            )
        )
    if not params:
        _body, params = normalize_body(item.body)
    return params


def _promotion_template_id(library: Library, item: SourceItem, requested: str | None) -> str:
    if requested:
        return requested
    if item.linked_template_id:
        return item.linked_template_id
    from ylang.importer.convert import slugify

    base = slugify(item.title)
    candidate = base
    existing = library.recall(candidate)
    if existing is None:
        return candidate
    if existing.source == "seed":
        candidate = f"{item.source_id}-{base}"
        if library.recall(candidate) is None:
            return candidate
    suffix = 2
    while library.recall(f"{candidate}-{suffix}") is not None:
        suffix += 1
    return f"{candidate}-{suffix}"


def promote_candidate(
    store: PromptSourceStore,
    library: Library,
    item_id: str,
    *,
    acknowledge_risk: bool = False,
    template_id: str | None = None,
    visibility: str = "public",
    usage_store: UsageStore | None = None,
) -> Template:
    """Create an immutable local template version. Never auto-called by refresh."""
    item = store.get_item(item_id)
    if item is None:
        raise PromotionError(f"unknown candidate: {item_id}")
    if item.candidate_state == "rejected":
        raise PromotionError("rejected candidates cannot be promoted")
    if item.candidate_state == "removed_upstream" and not item.body:
        raise PromotionError("removed upstream item has no body to promote")
    if item.risk_level == "high" and not acknowledge_risk:
        raise PromotionError(
            "high-risk candidates require explicit review (--acknowledge-risk)"
        )
    if item.risk_level == "high" and item.candidate_state == "quarantined" and not acknowledge_risk:
        raise PromotionError("quarantined high-risk candidate requires --acknowledge-risk")
    target_id = _promotion_template_id(library, item, template_id)
    existing = library.recall(target_id)
    if existing is not None and existing.source == "seed" and existing.template_id == target_id:
        raise PromotionError(
            f"refusing to overwrite seed template {target_id}; pass --template-id"
        )
    baseline = (
        measure_template_observational(library, usage_store, target_id)
        if existing is not None
        else None
    )
    tags = [item.task_family, f"source:{item.source_id}"]
    template = library.save(
        target_id,
        name=item.title,
        body=item.body,
        params=_params_from_item(item),
        source="user",
        visibility=visibility,  # type: ignore[arg-type]
        tags=tags,
    )
    store.link_promotion(
        item_id,
        template_id=template.template_id,
        version=template.version,
    )
    store.save_promotion_baseline(
        template_id=template.template_id,
        version=template.version,
        item_id=item.item_id,
        accept_rate=baseline.accept_rate if baseline is not None else None,
        avg_cost=baseline.avg_cost if baseline is not None else None,
        avg_latency_ms=baseline.avg_latency_ms if baseline is not None else None,
        injections=baseline.injections if baseline is not None else 0,
    )
    return template


_BULK_PROMOTE_STATES: tuple[str, ...] = ("candidate_new", "candidate_changed")


@dataclass(frozen=True, slots=True)
class BulkPromoteSkip:
    """One candidate skipped during bulk promotion."""

    item_id: str
    source_id: str
    reason: str


@dataclass(frozen=True, slots=True)
class BulkPromoteSummary:
    """Aggregate outcome of ``promote_bulk``."""

    promoted: int
    skipped: int
    by_source: dict[str, dict[str, int]]
    skipped_items: tuple[BulkPromoteSkip, ...] = ()


def promote_bulk(
    store: PromptSourceStore,
    library: Library,
    *,
    source_ids: tuple[str, ...] = PUBLIC_BULK_PROMOTE_SOURCE_IDS,
    risk_levels: tuple[RiskLevel, ...] = ("low",),
    usage_store: UsageStore | None = None,
) -> BulkPromoteSummary:
    """Promote low-risk public-catalog candidates. Never called by refresh."""
    allowed_risk = frozenset(risk_levels)
    by_source: dict[str, dict[str, int]] = {
        source_id: {"promoted": 0, "skipped": 0} for source_id in source_ids
    }
    promoted = 0
    skipped = 0
    skipped_items: list[BulkPromoteSkip] = []

    for source_id in source_ids:
        items = store.list_items(
            source_id=source_id,
            states=_BULK_PROMOTE_STATES,
            limit=MAX_INGEST_ITEMS,
        )
        for item in items:
            if item.candidate_state == "quarantined":
                skipped += 1
                by_source[source_id]["skipped"] += 1
                skipped_items.append(
                    BulkPromoteSkip(item.item_id, source_id, "quarantined")
                )
                continue
            if item.risk_level == "high":
                skipped += 1
                by_source[source_id]["skipped"] += 1
                skipped_items.append(
                    BulkPromoteSkip(item.item_id, source_id, "high-risk")
                )
                continue
            if item.risk_level not in allowed_risk:
                skipped += 1
                by_source[source_id]["skipped"] += 1
                skipped_items.append(
                    BulkPromoteSkip(item.item_id, source_id, f"risk={item.risk_level}")
                )
                continue
            try:
                promote_candidate(
                    store,
                    library,
                    item.item_id,
                    usage_store=usage_store,
                )
            except PromotionError as exc:
                skipped += 1
                by_source[source_id]["skipped"] += 1
                skipped_items.append(
                    BulkPromoteSkip(item.item_id, source_id, str(exc))
                )
                continue
            promoted += 1
            by_source[source_id]["promoted"] += 1
    return BulkPromoteSummary(
        promoted=promoted,
        skipped=skipped,
        by_source=by_source,
        skipped_items=tuple(skipped_items),
    )


def reject_candidate(store: PromptSourceStore, item_id: str) -> SourceItem:
    """Reject a candidate. Unchanged hashes will not resurface as new."""
    item = store.get_item(item_id)
    if item is None:
        raise PromotionError(f"unknown candidate: {item_id}")
    updated = store.set_state(item_id, "rejected")
    if updated is None:
        raise PromotionError(f"unknown candidate: {item_id}")
    return updated


def review_candidate(store: PromptSourceStore, item_id: str) -> SourceItem:
    """Mark a candidate reviewed without promoting it."""
    item = store.get_item(item_id)
    if item is None:
        raise PromotionError(f"unknown candidate: {item_id}")
    if item.candidate_state in {"promoted", "rejected"}:
        raise PromotionError(f"cannot review {item.candidate_state} candidate")
    updated = store.set_state(item_id, "reviewed")
    if updated is None:
        raise PromotionError(f"unknown candidate: {item_id}")
    return updated
