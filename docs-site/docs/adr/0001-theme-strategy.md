# ADR-0001 — Theme strategy

**Status:** Accepted for experiment  
**Date:** 2026-12-15

## Context

We want to test how a WinUI 3 / Fluent 2 aesthetic looks in web documentation for Windows-related tools without replacing Starlight's working interaction model.

## Decision

Use Starlight with custom CSS tokens, system Segoe UI/Cascadia typography, a small Astro-only illustrative component, and example documentation pages. Keep dependencies at Astro + Starlight.

## Alternatives

- Bespoke docs framework: more ownership and maintenance for no clear test benefit.
- Third-party Fluent theme: useful to assess later, but obscures which small styling choices matter during the first prototype.

## Consequences

Fast, reversible, docs-only customization. Theme fidelity is visual, not a native WinUI implementation. New functionality should be reconsidered when a genuine user interaction requires it.
