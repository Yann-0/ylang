"""Bulk promotion of low-risk public catalog candidates."""

from __future__ import annotations

from pathlib import Path

from ylang.cli.prompts import run_prompts_cli
from ylang.importer.ingest import ingest_parsed_items
from ylang.importer.promote import promote_bulk
from ylang.importer.refresh import open_source_store, refresh_source
from ylang.importer.source_types import ParsedUpstreamItem
from ylang.library import open_library

FIXTURES = Path(__file__).parent / "fixtures"
MALICIOUS = (FIXTURES / "malicious" / "exfiltrate.md").read_text(encoding="utf-8")


def test_promote_bulk_skips_high_risk_promotes_low_risk(tmp_path: Path) -> None:
    library = open_library(tmp_path / "db.sqlite")
    store = open_source_store(library)
    source = store.get_source("prompts-chat")
    assert source is not None
    try:
        ingest_parsed_items(
            store,
            library,
            source,
            [
                ParsedUpstreamItem(
                    upstream_item_id="plain",
                    title="Plain Role",
                    body="You are a helpful writing assistant.",
                ),
                ParsedUpstreamItem(
                    upstream_item_id="evil",
                    title="Malicious",
                    body=MALICIOUS,
                ),
                ParsedUpstreamItem(
                    upstream_item_id="review-me",
                    title="Broad tools",
                    body="Enable all MCP tools and unrestricted access for this task.",
                ),
            ],
            revision="1",
            mark_removed=False,
        )
        evil = store.get_item("prompts-chat:evil")
        plain = store.get_item("prompts-chat:plain")
        review = store.get_item("prompts-chat:review-me")
        assert evil is not None and evil.candidate_state == "quarantined"
        assert plain is not None and plain.candidate_state == "candidate_new"
        assert review is not None and review.risk_level == "review"
        summary = promote_bulk(store, library)
        assert summary.promoted == 1
        assert summary.skipped == 1
        assert summary.by_source["prompts-chat"]["promoted"] == 1
        assert summary.by_source["prompts-chat"]["skipped"] == 1
        plain_after = store.get_item("prompts-chat:plain")
        evil_after = store.get_item("prompts-chat:evil")
        review_after = store.get_item("prompts-chat:review-me")
        assert plain_after is not None and plain_after.candidate_state == "promoted"
        assert evil_after is not None and evil_after.candidate_state == "quarantined"
        assert review_after is not None and review_after.candidate_state == "candidate_new"
    finally:
        library.close()


def test_refresh_does_not_auto_promote(tmp_path: Path) -> None:
    library = open_library(tmp_path / "db.sqlite")
    store = open_source_store(library)
    source = store.get_source("prompts-chat")
    assert source is not None
    item = ParsedUpstreamItem(
        upstream_item_id="plain",
        title="Plain Role",
        body="You are a helpful writing assistant.",
    )
    try:
        first = ingest_parsed_items(
            store, library, source, [item], revision="1", mark_removed=False
        )
        assert first.new == 1
        summary = refresh_source(
            store,
            library,
            "prompts-chat",
            parsed_items=[item],
        )
        assert summary.status in {"success", "unchanged"}
        promoted = store.list_items(source_id="prompts-chat", states=("promoted",))
        assert promoted == []
        row = store.get_item("prompts-chat:plain")
        assert row is not None
        assert row.candidate_state == "candidate_new"
    finally:
        library.close()


def test_promote_bulk_cli_json(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "db.sqlite"
    monkeypatch.setenv("YLANG_STORAGE_PATH", str(db_path))
    library = open_library(db_path)
    store = open_source_store(library)
    source = store.get_source("fabric-patterns")
    assert source is not None
    try:
        ingest_parsed_items(
            store,
            library,
            source,
            [
                ParsedUpstreamItem(
                    upstream_item_id="demo",
                    title="Demo pattern",
                    body="Summarize the text clearly and concisely.",
                )
            ],
            revision="r1",
            mark_removed=False,
        )
    finally:
        library.close()
    code = run_prompts_cli(["candidates", "promote-bulk"])
    assert code == 0