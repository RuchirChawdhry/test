"""Packaging contract for portable Windows Scoop and WinGet releases."""

import hashlib
import json
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from scripts.windows_manifests import generate_manifests


def _project(tmp_path: Path) -> Path:
    file = tmp_path / "pyproject.toml"
    file.write_text(
        '[project]\nname = "markbox-cli"\nversion = "0.1.0"\n'
        'description = "A tiny YAML-backed bookmark manager"\n',
        encoding="utf-8",
    )
    return file


def test_scoop_and_winget_manifests_share_executable_hash(tmp_path):
    executable = tmp_path / "markbox.exe"
    executable.write_bytes(b"MZ" + b"test-windows-executable")
    paths = generate_manifests(executable, tmp_path / "manifests", _project(tmp_path))
    expected_hash = hashlib.sha256(executable.read_bytes()).hexdigest()
    scoop = json.loads(paths["scoop"].read_text(encoding="utf-8"))
    assert scoop["version"] == "0.1.0"
    assert scoop["bin"] == "markbox.exe"
    assert scoop["architecture"]["64bit"]["hash"] == expected_hash
    expected_url = "https://github.com/RuchirChawdhry/test/releases/download/v0.1.0/markbox.exe"
    assert scoop["architecture"]["64bit"]["url"] == expected_url
    assert "$version" in scoop["autoupdate"]["architecture"]["64bit"]["url"]

    loader = YAML(typ="safe")
    version = loader.load(paths["winget-version"].read_text(encoding="utf-8"))
    installer = loader.load(paths["winget-installer"].read_text(encoding="utf-8"))
    locale = loader.load(paths["winget-locale"].read_text(encoding="utf-8"))
    assert version["ManifestType"] == "version"
    assert version["DefaultLocale"] == "en-US"
    assert installer["ManifestType"] == "installer"
    assert installer["InstallerType"] == "portable"
    assert installer["Installers"][0]["Architecture"] == "x64"
    assert installer["Installers"][0]["InstallerUrl"] == expected_url
    assert installer["Installers"][0]["InstallerSha256"] == expected_hash.upper()
    assert "markbox" in installer["Commands"]
    assert locale["ManifestType"] == "defaultLocale"
    assert locale["PackageIdentifier"] == "RuchirChawdhry.Markbox"
    assert locale["License"] == "Proprietary"
    assert len(paths) == 4
    for path in paths.values():
        assert path.is_file()


def test_rejects_nonportable_filename_and_empty_file(tmp_path):
    project = _project(tmp_path)
    wrong = tmp_path / "bad.exe"
    wrong.write_bytes(b"MZexecutable")
    with pytest.raises(ValueError, match="markbox.exe"):
        generate_manifests(wrong, tmp_path / "manifests", project)
    correct = tmp_path / "markbox.exe"
    correct.touch()
    with pytest.raises(ValueError, match="empty"):
        generate_manifests(correct, tmp_path / "manifests", project)


def test_versions_come_from_pyproject_not_build_command(tmp_path):
    project = _project(tmp_path)
    executable = tmp_path / "markbox.exe"
    executable.write_bytes(b"MZsample")
    paths = generate_manifests(executable, tmp_path / "manifests", project)
    installer_path = paths["winget-installer"]
    assert "/0.1.0/" in str(installer_path)
    assert "v0.1.0/markbox.exe" in installer_path.read_text(encoding="utf-8")
