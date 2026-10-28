"""End-to-end Scoop bucket contract (test first)."""

import json
from pathlib import Path

import pytest

from scripts.scoop_bucket import publish_manifest
from scripts.windows_manifests import generate_manifests


def _project(tmp_path: Path, version="0.1.0"):
    path = tmp_path / "pyproject.toml"
    path.write_text(
        f'[project]\nname = "markbox-cli"\nversion = "{version}"\n'
        'description = "Markbox bookmark manager"\n',
        encoding="utf-8",
    )
    return path


def test_custom_asset_origin_is_reflected_in_manifest(tmp_path):
    exe = tmp_path / "markbox.exe"
    exe.write_bytes(b"MZ" + b"portable-test-binary")
    origin = "http://127.0.0.1:10007"
    generated = generate_manifests(
        exe, tmp_path / "generated", _project(tmp_path), release_base_url=origin
    )
    scoop = json.loads(generated["scoop"].read_text(encoding="utf-8"))
    assert scoop["architecture"]["64bit"]["url"] == f"{origin}/v0.1.0/markbox.exe"
    assert scoop["autoupdate"]["architecture"]["64bit"]["url"] == (
        f"{origin}/v$version/markbox.exe"
    )


def test_bucket_promotion_is_idempotent_and_updates_version(tmp_path):
    exe = tmp_path / "markbox.exe"
    exe.write_bytes(b"MZ" + b"payload")
    origin = "http://127.0.0.1:10007"
    bucket = tmp_path / "my-scoop-bucket"
    first = generate_manifests(
        exe, tmp_path / "gen1", _project(tmp_path), release_base_url=origin
    )["scoop"]
    target = publish_manifest(first, bucket)
    assert target == bucket / "bucket" / "markbox.json"
    assert target.read_bytes() == first.read_bytes()
    assert publish_manifest(first, bucket).read_bytes() == first.read_bytes()
    second = generate_manifests(
        exe, tmp_path / "gen2", _project(tmp_path, "0.1.1"), release_base_url=origin
    )["scoop"]
    publish_manifest(second, bucket)
    assert json.loads(target.read_text(encoding="utf-8"))["version"] == "0.1.1"


def test_bucket_rejects_missing_checksum_or_wrong_application(tmp_path):
    source = tmp_path / "markbox.json"
    bucket = tmp_path / "bucket-repo"
    source.write_text('{"version":"0.1.0","bin":"wrong.exe"}', encoding="utf-8")
    with pytest.raises(ValueError, match="markbox.exe"):
        publish_manifest(source, bucket)
    source.write_text(
        '{"version":"0.1.0","bin":"markbox.exe",'
        '"architecture":{"64bit":{"url":"http://x","hash":"bad"}}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="SHA-256"):
        publish_manifest(source, bucket)


def test_windows_workflow_exercises_real_scoop_on_pull_requests():
    from ruamel.yaml import YAML

    wf = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "release-windows.yml"
    )
    config = YAML(typ="safe").load(wf.read_text(encoding="utf-8"))
    assert "pull_request" in config["on"]
    steps = config["jobs"]["build_windows"]["steps"]
    names = [s.get("name", "") for s in steps]
    assert "End-to-end Scoop bucket install and upgrade" in names
    idx = names.index("End-to-end Scoop bucket install and upgrade")
    assert idx < names.index("Upload portable Windows package and manifests")
    assert "scripts/scoop_e2e.py" in steps[idx]["run"]
