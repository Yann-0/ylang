"""Unit tests for console navigation IA and empty-state helpers."""

from __future__ import annotations

from ylang.console.layout import (
    ConsoleNavContext,
    console_nav_scope,
    render_console_page,
    render_empty_state,
)
from ylang.console.pages import render_experiments_page, render_templates_page
from ylang.console.pages_full import render_feedback_page
from ylang.console.template_list import TemplateListFilters, TemplateListPage


def _sidebar_nav(html: str) -> str:
    start = html.index('class="console-sidebar"')
    end = html.index("</aside>", start)
    return html[start:end]


def test_sidebar_includes_control_in_work_section() -> None:
    with console_nav_scope(ConsoleNavContext()):
        html = render_console_page(title="Overview", body_html="<p>x</p>")
    nav = _sidebar_nav(html)
    assert "Work" in nav
    assert "Control" in nav
    assert 'href="/console/control"' in nav


def test_sidebar_hides_gated_flags_by_default() -> None:
    with console_nav_scope(ConsoleNavContext()):
        html = render_console_page(title="Overview", body_html="<p>x</p>")
    nav = _sidebar_nav(html)
    assert 'href="/console/experiments"' not in nav
    assert 'href="/console/feedback"' not in nav
    assert "Experiments" not in nav
    assert "Feedback" not in nav
    assert "Control" in nav
    assert "Parameters" in nav
    assert "Today" in nav


def test_sidebar_shows_experiments_and_feedback_when_enabled() -> None:
    ctx = ConsoleNavContext(
        experiments_enabled=True,
        edit_feedback_enabled=True,
        setup_complete=True,
    )
    with console_nav_scope(ctx):
        html = render_console_page(title="Overview", body_html="<p>x</p>")
    nav = _sidebar_nav(html)
    assert "Experiments" in nav
    assert "Feedback" in nav
    assert "Setup" in nav


def test_setup_listed_in_system_sidebar() -> None:
    with console_nav_scope(ConsoleNavContext(setup_complete=False)):
        html = render_console_page(title="Overview", body_html="<p>x</p>")
    nav = _sidebar_nav(html)
    assert "System" in nav
    assert "Setup" in nav


def test_sidebar_marks_active_nav_link() -> None:
    with console_nav_scope(ConsoleNavContext()):
        html = render_console_page(
            title="Data",
            body_html="<p>x</p>",
            active_nav="data",
        )
    assert '<a href="/console/data" class="active">' in html


def test_render_empty_state_includes_cta() -> None:
    html = render_empty_state(
        title="Nothing here",
        body="Do the thing.",
        primary_href="/console/settings",
        primary_label="Go to Settings",
    )
    assert "Nothing here" in html
    assert 'href="/console/settings"' in html
    assert "Go to Settings" in html
    assert "empty-state" in html


def test_experiments_empty_state_when_disabled() -> None:
    with console_nav_scope(ConsoleNavContext()):
        html = render_experiments_page([], [], experiments_enabled=False)
    assert "Experiments are off" in html
    assert "Open Parameters" in html
    assert 'href="/console/settings"' in html


def test_experiments_empty_state_when_enabled_no_variants() -> None:
    with console_nav_scope(ConsoleNavContext(experiments_enabled=True)):
        html = render_experiments_page([], [], experiments_enabled=True)
    assert "No variants yet" in html
    assert "Create variant" in html


def test_feedback_empty_state_when_disabled() -> None:
    with console_nav_scope(ConsoleNavContext()):
        html = render_feedback_page([], edit_feedback_enabled=False)
    assert "Edit feedback is off" in html
    assert "Open Parameters" in html
    assert "YLANG_CAPTURE_EDIT_FEEDBACK=1" in html
    assert "edit_feedback" in html


def test_feedback_empty_state_when_enabled_no_events() -> None:
    with console_nav_scope(ConsoleNavContext(edit_feedback_enabled=True)):
        html = render_feedback_page([], edit_feedback_enabled=True)
    assert "No feedback events yet" in html
    assert "YLANG_CAPTURE_EDIT_FEEDBACK=1" in html


def _empty_template_page(**filter_kwargs: object) -> TemplateListPage:
    filters = TemplateListFilters(**filter_kwargs)  # type: ignore[arg-type]
    return TemplateListPage(rows=(), total=0, page=1, per_page=25, filters=filters)


def test_templates_empty_state_when_library_empty() -> None:
    with console_nav_scope(ConsoleNavContext()):
        html = render_templates_page(_empty_template_page())
    assert "No templates yet" in html
    assert "empty-state" in html
    assert 'href="#template-create"' in html
    assert 'id="template-create" open' in html or 'id="template-create"open' in html
    nav = _sidebar_nav(html)
    assert "Library" in nav
    assert "Templates" in nav


def test_templates_empty_state_when_filters_match_nothing() -> None:
    with console_nav_scope(ConsoleNavContext()):
        html = render_templates_page(
            _empty_template_page(unused_only=True, source="user")
        )
    assert "No matching templates" in html
    assert 'href="/console/templates"' in html
    assert "Clear filters" in html
    assert 'id="template-create" open' not in html


def test_console_page_includes_loading_overlay() -> None:
    html = render_console_page(title="Overview", body_html="<p>x</p>")
    assert "console-busy-overlay" in html
    assert "ylangLoadingDone" in html
    assert "console-busy" in html


def test_console_page_uses_sidebar_shell() -> None:
    html = render_console_page(title="Overview", body_html="<p>x</p>")
    assert "console-shell" in html
    assert "console-sidebar" in html
    assert "console-main" in html
    assert 'class="nav-section-label"' in html