"""Acceptance tests committed before the implementation (TDD)."""

import json
import os
import subprocess
import sys

import pytest

from markbox.store import (
    add_bookmark,
    database_path,
    list_bookmarks,
    remove_bookmark,
    search_bookmarks,
    stats,
)


def test_add_persists_and_normalizes_tags(tmp_path):
    db = tmp_path / "nested" / "bookmarks.yaml"
    item = add_bookmark(db, "https://example.com/docs", title="Documentation", tags=["Dev", "cli", "dev", ""])
    assert len(item["id"]) == 12
    assert item["tags"] == ["dev", "cli"]
    assert item["created_at"].endswith("Z")
    assert list_bookmarks(db) == [item]
    assert db.is_file()


@pytest.mark.parametrize("url", ["ftp://example.com", "javascript:alert(1)", "not-a-url", "https://"])
def test_rejects_invalid_urls_without_writing(tmp_path, url):
    db = tmp_path / "bookmarks.yaml"
    with pytest.raises(ValueError, match="http"):
        add_bookmark(db, url)
    assert not db.exists()


def test_search_matches_title_url_and_tags(tmp_path):
    db = tmp_path / "bookmarks.yaml"
    item = add_bookmark(db, "https://python.org", title="Python", tags=["language"])
    add_bookmark(db, "https://example.org", title="Other", tags=["misc"])
    for query in ("PYTHON", "python.org", "LANGUAGE"):
        assert [x["id"] for x in search_bookmarks(db, query)] == [item["id"]]


def test_remove_and_stats(tmp_path):
    db = tmp_path / "bookmarks.yaml"
    first = add_bookmark(db, "https://example.com", tags=["dev", "read"])
    add_bookmark(db, "https://python.org", tags=["dev"])
    assert stats(db) == {"total": 2, "tags": {"dev": 2, "read": 1}}
    assert remove_bookmark(db, first["id"]) is True
    assert remove_bookmark(db, first["id"]) is False
    assert stats(db) == {"total": 1, "tags": {"dev": 1}}


def test_empty_database_and_custom_path(tmp_path, monkeypatch):
    db = tmp_path / "custom.yaml"
    monkeypatch.setenv("MARKBOX_DB", str(db))
    assert database_path() == db
    assert list_bookmarks(db) == []
    monkeypatch.delenv("MARKBOX_DB")
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert database_path() == tmp_path / "markbox" / "bookmarks.yaml"


def test_malformed_database_is_not_silently_overwritten(tmp_path):
    db = tmp_path / "bad.yaml"
    db.write_text("unexpected: mapping\n", encoding="utf-8")
    with pytest.raises(ValueError, match="list"):
        list_bookmarks(db)


def _cli(db, *arguments):
    env = {**os.environ, "MARKBOX_DB": str(db), "NO_COLOR": "1"}
    return subprocess.run(
        [sys.executable, "-m", "markbox", *arguments],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_json_roundtrip(tmp_path):
    db = tmp_path / "cli.yaml"
    created = _cli(db, "add", "https://example.com", "--title", "Example", "--tags", "cli,tools", "--json")
    assert created.returncode == 0, created.stderr
    item = json.loads(created.stdout)
    assert item["title"] == "Example"
    listed = _cli(db, "list", "--json")
    assert listed.returncode == 0, listed.stderr
    assert json.loads(listed.stdout) == [item]
    found = _cli(db, "search", "tools", "--json")
    assert json.loads(found.stdout) == [item]
    deleted = _cli(db, "remove", item["id"], "--json")
    assert json.loads(deleted.stdout) == {"removed": True}
    assert json.loads(_cli(db, "stats", "--json").stdout)["total"] == 0
