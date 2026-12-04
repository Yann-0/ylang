"""CLI and catalog help."""

from ylang.help_catalog import FEATURE_CATALOG, render_cli_help


def test_cli_help_covers_features() -> None:
    text = render_cli_help()
    assert "ylang help" in text
    assert "improve_prompt" in text
    assert "operator-local-skills" in text
    assert "deploy/claude-plugin" in text
    assert "deploy/codex-plugin" in text
    assert "deploy/grok-plugin" in text
    assert "Bounded providers" in text
    names = {item.name for section in FEATURE_CATALOG for item in section.items}
    assert "Console" in names
    assert "ylang prompts drift" in names
