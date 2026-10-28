"""Test Homebrew tap formula, archive hashes and update behavior."""

import hashlib
import tarfile
from pathlib import Path

from scripts.homebrew_tap import make_formula


def _metadata(tmp_path, version="0.1.0"):
    p = tmp_path / "pyproject.toml"
    p.write_text(
        f'[project]\nname = "markbox-cli"\nversion = "{version}"\n'
        'description = "A tiny bookmark manager"\n',
        encoding="utf-8",
    )
    return p


def test_formula_installs_portable_binary(tmp_path):
    exe = tmp_path / "markbox"
    exe.write_bytes(b"macOS test binary")
    asset, formula = make_formula(
        exe, tmp_path / "out", _metadata(tmp_path),
        release_root="http://127.0.0.1:8888",
    )
    with tarfile.open(asset, "r:gz") as f:
        assert f.getnames() == ["markbox"]
    text = formula.read_text(encoding="utf-8")
    sha = hashlib.sha256(asset.read_bytes()).hexdigest()
    assert f'sha256 "{sha}"' in text
    assert 'version "0.1.0"' in text
    assert 'url "http://127.0.0.1:8888/v0.1.0/markbox-macos-arm64.tar.gz"' in text
    assert 'bin.install "markbox"' in text
    assert "test do" in text
    assert "license :cannot_represent" in text


def test_formula_is_regenerated_for_new_version(tmp_path):
    exe = tmp_path / "markbox"
    exe.write_bytes(b"macOS binary")
    _, first = make_formula(exe, tmp_path / "v1", _metadata(tmp_path))
    _, second = make_formula(exe, tmp_path / "v2", _metadata(tmp_path, "0.1.1"))
    assert 'version "0.1.0"' in first.read_text()
    assert 'version "0.1.1"' in second.read_text()


def test_invalid_executable_is_rejected(tmp_path):
    import pytest

    exe = tmp_path / "markbox"
    exe.touch()
    with pytest.raises(ValueError, match="empty"):
        make_formula(exe, tmp_path / "out", _metadata(tmp_path))


def test_homebrew_workflow_uses_real_macos_runner():
    from ruamel.yaml import YAML

    workflow = Path(__file__).resolve().parents[1] / ".github/workflows/release-macos.yml"
    config = YAML(typ="safe").load(workflow.read_text(encoding="utf-8"))
    assert "pull_request" in config["on"]
    assert "workflow_dispatch" in config["on"]
    assert config["on"]["push"]["tags"] == ["v*"]
    job = config["jobs"]["macos"]
    assert job["runs-on"] == "macos-15"
    steps = job["steps"]
    commands = "\n".join(s.get("run", "") for s in steps)
    assert "pyinstaller" in commands
    assert "scripts.homebrew_e2e" in commands
    assert "scripts.homebrew_tap" in commands
    assert any("actions/upload-artifact@" in s.get("uses", "") for s in steps)
    publish = config["jobs"]["release"]
    assert "github.event_name == 'push'" in publish["if"]
    assert publish["permissions"] == {"contents": "write"}
