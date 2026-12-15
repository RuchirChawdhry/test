# Markbox 🔖

A tiny, local-first bookmark manager for the terminal. This is a **sample GitHub integration project** with real persistence, tests, and CI. No account, server, or database daemon required.

**Stack:** Python 3.11+, [uv](https://docs.astral.sh/uv/), [Cyclopts](https://cyclopts.readthedocs.io/), Rich, ruamel.yaml, pytest, Ruff.

## Install and run

```bash
uv sync
uv run markbox --help
uv run markbox add https://python.org --title "Python" --tags dev,docs
uv run markbox add https://docs.astral.sh/uv/ --title "uv" --tags dev
uv run markbox list
uv run markbox search docs
uv run markbox stats
```

For scripts and agents, every command also accepts `--json`:

```bash
uv run markbox list --json
uv run markbox add https://example.org --tags sample --json
uv run markbox remove BOOKMARK_ID --json
```

Bookmarks are stored in `~/.local/share/markbox/bookmarks.yaml`, unless you set `XDG_DATA_HOME` or `MARKBOX_DB` (explicit file path).

## Test and lint

```bash
uv run pytest -q
uv run ruff check .
```

The code separates the storage/domain operations (`src/markbox/store.py`) from the terminal interface (`src/markbox/cli.py`). The acceptance tests were committed **before** implementation as a simple test-driven development demonstration.

Data is written with an atomic replace to avoid partially written files. This example is intended for single-process use, not simultaneous writers.

## Windows UI documentation experiment

A separate [WinUI 3-inspired Starlight documentation prototype](docs-site/README.md) lives in `docs-site/`. It does not alter the Markbox CLI. Run `cd docs-site && npm ci && npm run dev` with Node.js 24+ to preview the design locally.
