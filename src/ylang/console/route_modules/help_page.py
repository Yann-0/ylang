"""Console Help page."""

from __future__ import annotations

from html import escape

from starlette.requests import Request
from starlette.responses import Response

from ylang.console.context import ConsoleContext
from ylang.console.layout import render_console_page
from ylang.help_catalog import FEATURE_CATALOG


def render_help_page() -> str:
    """Render the feature catalog inside the console chrome."""
    sections: list[str] = []
    for section in FEATURE_CATALOG:
        items = "".join(
            "<li><strong>"
            + escape(item.name)
            + "</strong> — "
            + escape(item.summary)
            + "</li>"
            for item in section.items
        )
        sections.append(f"<h2>{escape(section.title)}</h2><ul>{items}</ul>")
    body = (
        "<p>Same catalog as <code>ylang help</code> and "
        "<a href=\"https://github.com/Yann-0/ylang/blob/main/docs/features.md\">docs/features.md</a>.</p>"
        + "".join(sections)
    )
    return render_console_page(
        title="Help",
        subtitle="Every Ylang feature",
        body_html=body,
        active_nav="help",
    )


def register_help_routes(ctx: ConsoleContext) -> None:
    """Register GET /console/help."""

    @ctx.server.custom_route("/console/help", methods=["GET"])
    async def console_help(_request: Request) -> Response:
        return ctx.render(render_help_page)
