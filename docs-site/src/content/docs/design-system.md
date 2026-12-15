---
title: Design system
description: Visual tokens, components, interaction states, and verification criteria for the Windows-inspired Starlight docs theme.
---

## Design goals

The visual system should feel familiar to Windows 11 users while remaining a lightweight website. It prioritizes a calm left navigation pane, readable content, blue selection cues, and Starlight's built-in capabilities.

| Element | Design decision |
| --- | --- |
| Body font | Segoe UI Variable, falling back to Segoe UI and system fonts |
| Code font | Cascadia Code, Cascadia Mono, then Consolas |
| Accent | Windows-blue palette with separate light/dark contrast tokens |
| Corners | 6–12 px for surfaces and controls |
| Elevation | Quiet borders; shadows reserved for the showcase |
| Navigation | Compact states, active indicator, full keyboard focus |
| Content | 54rem readable column, 18rem docs sidebar |

## Light and dark themes

Use Starlight's appearance switcher to compare both palettes. Dark mode uses subdued graphite surfaces; light mode uses warm white panels against a very pale blue-gray canvas.

:::tip[Build for contrast, not just aesthetics]
Verify links, disabled controls, focus outlines, inline code, tables, and notices in **both** color themes. Automated contrast testing and manual keyboard review are recommended before reuse in another repository.
:::

## Technical boundaries

- The theme is isolated to `src/styles/fluent.css` using Starlight's supported `customCss` option.
- System fonts require no external downloads.
- The sample app is rendered as semantic HTML/CSS in `src/components/ToolPreview.astro`.
- This theme does not claim actual Windows material effects such as Mica or Acrylic.
- Mobile navigation and full-text search remain maintained by Starlight.

## Manual checks

1. Open the overview at a wide desktop viewport and a narrow mobile viewport.
2. Switch between light and dark themes.
3. Use Tab to inspect focus indication and arrow keys to explore navigation.
4. Search the built site for "PowerShell" and "USN".
5. Confirm code blocks, asides, tables, and right-hand table of contents remain readable.
