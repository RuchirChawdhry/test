# Windows Toolkit documentation lab

A separate Starlight prototype in this repository for evaluating **WinUI 3 / Fluent 2-inspired documentation** for Windows utilities. The existing Python Markbox project is not modified.

## Run locally

Requires **Node.js 24+**.

~~~bash
cd docs-site
npm ci
npm run dev
npm run build
~~~

The site uses the GitHub Pages project base path `/test/`. To preview the full production path, run `npm run preview` after a build.

## What to inspect

- Overview: realistic (but non-interactive) Windows tooling design illustration.
- Design system: palette, typography, responsive and accessibility considerations.
- Three Windows tooling guides plus a PowerShell reference page.
- Theme switcher, Pagefind search, left navigation, on-page TOC, code highlighting and mobile layout.

Styles live in `src/styles/fluent.css`; there are **no native WinUI controls, custom hosted fonts, or added browser JS libraries**.

## Publication

`.github/workflows/docs.yml` builds Starlight on docs changes and deploys on `main` using GitHub Pages, provided Pages is enabled for the repository.

GitHub currently reports the repository as **private**. Public preview availability depends on the repository visibility and GitHub Pages plan/configuration. Do not change visibility automatically. To enable deployment, set **Settings → Pages → Build and deployment → GitHub Actions**.

On a GitHub Pages-enabled repository, the expected project URL is `https://ruchirchawdhry.github.io/test/`.

## Manual QA

Run through light/dark appearances, 320px mobile and wide desktop layouts, keyboard navigation, code blocks, table legibility, and search for "PowerShell" and "USN".
