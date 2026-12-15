# Documentation experiment instructions

- This is a scoped Windows-inspired Starlight docs prototype, not the Markbox product.
- Prefer built-in Starlight components and Astro over custom JS or third-party visual dependencies.
- Keep docs under `docs-site/` and avoid modifying the Python package.
- Before design changes, preserve a concise checkpoint in `docs/checkpoints/` describing current visual behavior.
- For consequential tradeoffs, add an ADR to `docs/adr/` documenting motivation, alternatives and reversibility.
- Run `npm ci && npm run build` under `docs-site/` and repository tests when touching the docs.
- Verify both themes, mobile/desktop layouts, keyboard focus and reduced-motion behavior.
- Never describe the illustrative UI as a functioning Windows app or real Mica/Acrylic.
