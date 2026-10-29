# Profile redesign prototype

This branch turns the `RuchirChawdhry/test` repository's root README into a temporary profile-design preview.

- **Source repository:** `RuchirChawdhry/test`
- **Branch:** `design/profile-editorial-20261029`
- **Unchanged:** `main`, source code, tests, CI configuration, and Python packaging.
- **Preserved Markbox README:** [markbox-original-readme.md](./markbox-original-readme.md)

## Design choices

- Dark and light SVG hero images via `<picture>` and `prefers-color-scheme`.
- Real Markdown / HTML project links instead of a non-interactive collage.
- No third-party stat-card services or dynamically generated GIFs.
- Minimal GitHub-compatible HTML with no JavaScript, external fonts, or external image URLs.
- Graphite / cool-blue aesthetic; typography is native Segoe UI / Arial and monospace.

## Transfer to the real profile later

Copy `README.md` and `assets/profile-hero-{dark,light}.svg` to the root of
`RuchirChawdhry/RuchirChawdhry`. Relative asset links will continue to work.

## Review checklist

1. Open the [branch](https://github.com/RuchirChawdhry/test/tree/design/profile-editorial-20261029) while signed in (this is a private repository).
2. Check the SVG banner in GitHub's dark and light appearances.
3. Check the two-column project table at desktop and mobile widths.
4. Verify project and LinkedIn links.
5. Do not merge this branch into `test/main` unless you deliberately want to replace Markbox's front-page README.
