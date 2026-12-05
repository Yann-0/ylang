"""Login next-path guard."""

from ylang.console.route_modules.static_auth import safe_console_next


def test_safe_console_next_rejects_offsite_targets() -> None:
    assert safe_console_next("/console/help") == "/console/help"
    assert safe_console_next("") == "/console"
    assert safe_console_next("https://evil.example/phish") == "/console"
    assert safe_console_next("//evil.example") == "/console"
    assert safe_console_next("/\\evil") == "/console"
