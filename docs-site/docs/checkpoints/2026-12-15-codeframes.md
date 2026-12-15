# Windows code frames

The Starlight code editor/terminal uses Expressive Code's built-in renderer, with Windows 11 / Fluent-like frame styles.

- XAML fences specify `title="MainPage.xaml" frame="code"` to force a proper filename tab.
- PowerShell snippets use `frame="terminal"` for Windows Terminal-style chrome.
- `astro.config.mjs` configures editor/terminal style tokens, VS Code dark/light syntax palettes, and Cascadia font preferences.
- `src/styles/fluent.css` adds Windows caption silhouettes, file icons, tab spacing, focus outlines, and surface/shadow treatments.
- Caption icons are CSS-only decorations, not clickable buttons. Copy-to-clipboard stays the original accessible Expressive Code button.
- Run `node scripts/verify-code-frames.mjs` after `npm run build` to verify actual generated HTML.

Keep a screenshot comparison in light/dark mode and at narrow viewport widths before considering the theme complete.
