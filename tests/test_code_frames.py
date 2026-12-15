"""Contracts for styled Windows-like code editor and terminal blocks."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs-site"


def test_expressive_code_uses_windows_editor_and_terminal_styles():
    config = (DOCS / "astro.config.mjs").read_text()
    css = (DOCS / "src/styles/fluent.css").read_text()
    assert "expressiveCode:" in config
    assert "themes: ['dark-plus', 'light-plus']" in config
    assert "editorTabBarBackground" in config
    assert "terminalTitlebarBackground" in config
    assert "showCopyToClipboardButton: false" not in config
    for token in ("--win-code-bg", "--win-code-tabbar", "--win-code-accent"):
        assert css.count(token) >= 2  # Defined once for each color theme
    assert ".expressive-code .frame.has-title:not(.is-terminal)" in css
    assert ".expressive-code .frame.is-terminal" in css


def test_code_examples_have_explicit_frame_metadata():
    xaml = (DOCS / "src/content/docs/guides/winui3.md").read_text()
    powershell = (DOCS / "src/content/docs/reference/powershell.md").read_text()
    assert 'title="MainPage.xaml" frame="code"' in xaml
    assert '<Page' in xaml
    assert powershell.count('frame="terminal"') == 3


def test_code_frame_render_checks_are_part_of_site_build():
    workflow = (ROOT / ".github/workflows/docs.yml").read_text()
    assert "Verify rendered editor and terminal frames" in workflow
    assert "node scripts/verify-code-frames.mjs" in workflow
