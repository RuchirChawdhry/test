"""Human-readable CLI and script-friendly JSON output."""

from __future__ import annotations

import json as jsonlib

from cyclopts import App
from rich.console import Console
from rich.table import Table

from . import store

app = App(name="markbox", help="A tiny local-first bookmark manager.")
console = Console()


def _present_bookmarks(items: list[dict]) -> None:
    table = Table(title="Markbox bookmarks")
    table.add_column("ID", style="cyan")
    table.add_column("Title")
    table.add_column("URL")
    table.add_column("Tags", style="green")
    for item in items:
        table.add_row(item["id"], item["title"], item["url"], ", ".join(item["tags"]))
    console.print(table)


@app.command
def add(url: str, *, title: str = "", tags: str = "", json: bool = False) -> None:
    """Add a web bookmark (use --tags dev,docs for tags)."""
    try:
        item = store.add_bookmark(
            store.database_path(), url, title=title, tags=tags.split(",") if tags else []
        )
    except ValueError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise SystemExit(2) from exc
    if json:
        print(jsonlib.dumps(item))
    else:
        console.print(f"Added [bold cyan]{item['id']}[/bold cyan]: {item['title']}")


@app.command
def list(*, json: bool = False) -> None:
    """List saved bookmarks."""
    items = store.list_bookmarks(store.database_path())
    if json:
        print(jsonlib.dumps(items))
    else:
        _present_bookmarks(items)


@app.command
def search(query: str, *, json: bool = False) -> None:
    """Search bookmark URLs, titles, and tags."""
    items = store.search_bookmarks(store.database_path(), query)
    if json:
        print(jsonlib.dumps(items))
    else:
        _present_bookmarks(items)


@app.command
def remove(identifier: str, *, json: bool = False) -> None:
    """Remove a bookmark using its 12-character ID."""
    removed = store.remove_bookmark(store.database_path(), identifier)
    if json:
        print(jsonlib.dumps({"removed": removed}))
    else:
        console.print("Removed." if removed else "No matching bookmark.")


@app.command
def stats(*, json: bool = False) -> None:
    """Summarize bookmark and tag counts."""
    result = store.stats(store.database_path())
    if json:
        print(jsonlib.dumps(result))
    else:
        console.print(f"Bookmarks: [bold]{result['total']}[/bold]")
        for tag, count in result["tags"].items():
            console.print(f"  {tag}: {count}")


def main() -> None:
    app()
