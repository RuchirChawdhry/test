"""Accessible foreground/background contrast for Starlight selected navigation."""
import re
from pathlib import Path

import pytest

CSS = (Path(__file__).resolve().parents[1] / "docs-site/src/styles/fluent.css").read_text()


def theme_tokens(theme: str) -> dict[str, str]:
    scope = r":root\s*\{" if theme == "dark" else r":root\[data-theme='light'\]\s*\{"
    match = re.search(scope + r"(.*?)\}", CSS, re.DOTALL)
    assert match is not None, f"Theme {theme} definition not found"
    return dict(re.findall(r"(--[\w-]+):\s*([^;]+);", match.group(1)))


def rgb(hex_color: str) -> tuple[float, float, float]:
    value = hex_color.lstrip("#")
    assert len(value) == 6
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def luminance(color: tuple[float, float, float]) -> float:
    def linear(x: float) -> float:
        srgb = x / 255
        return srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4

    r, g, b = (linear(channel) for channel in color)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    lighter, darker = sorted((luminance(a), luminance(b)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_selected_sidebar_text_meets_wcag_aa(theme: str) -> None:
    tokens = theme_tokens(theme)
    foreground = rgb(tokens["--win-nav-selected-fg"])
    sidebar = rgb(tokens["--sl-color-bg-sidebar"])
    selection = re.fullmatch(
        r"rgb\((\d+) (\d+) (\d+) / (\d+)%\)",
        tokens["--win-selection"],
    )
    assert selection is not None
    red, green, blue, percentage = map(int, selection.groups())
    alpha = percentage / 100
    background = tuple(
        alpha * tint + (1 - alpha) * surface
        for tint, surface in zip((red, green, blue), sidebar)
    )
    ratio = contrast(foreground, background)
    assert ratio >= 4.5, f"{theme} active sidebar contrast is only {ratio:.2f}:1"


def test_selected_link_explicitly_sets_foreground_across_states() -> None:
    assert ":root .sidebar-content a[aria-current='page']" in CSS
    assert ":root .sidebar-content a[aria-current='page']:hover" in CSS
    assert ":root .sidebar-content a[aria-current='page']:focus-visible" in CSS
    assert "color: var(--win-nav-selected-fg)" in CSS
