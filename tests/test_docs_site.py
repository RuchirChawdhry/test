"""Static, low-cost checks for the separate Windows Starlight theme experiment."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs-site"


def test_starlight_source_and_pinned_dependencies():
    package = json.loads((DOCS / "package.json").read_text())
    lock = json.loads((DOCS / "package-lock.json").read_text())
    assert package["scripts"]["build"] == "astro build"
    assert package["devDependencies"]["@astrojs/starlight"] == "0.42.7"
    assert lock["packages"][""]["devDependencies"] == package["devDependencies"]
    assert (DOCS / "src/content.config.ts").exists()
    config = (DOCS / "astro.config.mjs").read_text()
    assert "base: '/test'" in config
    assert "customCss: ['./src/styles/fluent.css']" in config


def test_theme_is_windows_inspired_and_accessible():
    css = (DOCS / "src/styles/fluent.css").read_text()
    assert "Segoe UI Variable" in css
    assert "Cascadia Code" in css
    assert ":root[data-theme='light']" in css
    assert "prefers-reduced-motion" in css
    assert ":focus-visible" in css
    assert "@media (max-width:" in css


def test_illustration_is_explicitly_nonfunctional_and_docs_are_present():
    preview = (DOCS / "src/components/ToolPreview.astro").read_text()
    assert 'aria-hidden="true"' in preview
    assert "not a functioning Windows app" in preview
    for relative in [
        "index.mdx", "design-system.md", "guides/winui3.md",
        "guides/file-search.md", "guides/shell-integration.md",
        "reference/powershell.md",
    ]:
        assert (DOCS / "src/content/docs" / relative).exists()


def test_pages_deployment_is_isolated_to_main():
    workflow = (ROOT / ".github/workflows/docs.yml").read_text()
    assert "docs-site/dist" in workflow
    assert "npm ci" in workflow
    assert "github.ref == 'refs/heads/main'" in workflow
    assert "github.event_name != 'pull_request'" in workflow
