"""Bookmark storage and pure-ish domain operations, independent from the CLI."""

from __future__ import annotations

import os
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from ruamel.yaml import YAML


def database_path() -> Path:
    """Prefer MARKBOX_DB, otherwise use the user's XDG data directory."""
    override = os.environ.get("MARKBOX_DB")
    if override:
        return Path(override).expanduser()
    data_home = os.environ.get("XDG_DATA_HOME")
    base = Path(data_home).expanduser() if data_home else Path.home() / ".local" / "share"
    return base / "markbox" / "bookmarks.yaml"


def list_bookmarks(path: Path) -> list[dict]:
    """Read bookmarks without changing files; a missing database is an empty list."""
    path = Path(path)
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as stream:
        data = YAML(typ="safe").load(stream)
    if data is None:
        return []
    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        raise ValueError("Bookmark database must be a list of mappings")
    return data


def _write_bookmarks(path: Path, entries: list[dict]) -> None:
    """Write via an adjacent temporary file so readers never see a partial YAML file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    yaml = YAML()
    yaml.default_flow_style = False
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=".markbox-", suffix=".tmp", delete=False
        ) as stream:
            temporary = Path(stream.name)
            yaml.dump(entries, stream)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def add_bookmark(
    path: Path, url: str, *, title: str = "", tags: list[str] | None = None
) -> dict:
    """Validate, add and persist a bookmark. Preserve insertion order."""
    url = url.strip()
    try:
        parsed = urlsplit(url)
        valid = parsed.scheme in {"http", "https"} and bool(parsed.hostname)
    except ValueError:
        valid = False
    if not valid:
        raise ValueError("URL must use http or https and include a hostname")
    cleaned_tags = list(dict.fromkeys(tag.strip().casefold() for tag in (tags or []) if tag.strip()))
    entries = list_bookmarks(path)
    known_ids = {item["id"] for item in entries}
    identifier = uuid4().hex[:12]
    while identifier in known_ids:
        identifier = uuid4().hex[:12]
    item = {
        "id": identifier,
        "url": url,
        "title": title.strip() or parsed.hostname,
        "tags": cleaned_tags,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }
    entries.append(item)
    _write_bookmarks(path, entries)
    return item


def search_bookmarks(path: Path, query: str) -> list[dict]:
    """Case-insensitive search across titles, URLs, and tags."""
    needle = query.casefold()
    return [
        item
        for item in list_bookmarks(path)
        if any(needle in str(value).casefold() for value in (item["title"], item["url"], *item["tags"]))
    ]


def remove_bookmark(path: Path, identifier: str) -> bool:
    entries = list_bookmarks(path)
    remaining = [item for item in entries if item["id"] != identifier]
    if len(remaining) == len(entries):
        return False
    _write_bookmarks(path, remaining)
    return True


def stats(path: Path) -> dict:
    entries = list_bookmarks(path)
    counts = Counter(tag for item in entries for tag in item["tags"])
    return {"total": len(entries), "tags": dict(sorted(counts.items()))}
