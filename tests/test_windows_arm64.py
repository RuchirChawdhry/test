"""Tests specify ARM64 PE detection and dual-architecture Scoop/WinGet catalogs."""

import hashlib
import json
import struct
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from scripts.check_pe_machine import read_machine
from scripts.windows_manifests import generate_manifests


def _pe(path: Path, machine: int) -> Path:
    data = bytearray(128)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3C, 0x40)
    data[0x40:0x44] = b"PE\0\0"
    struct.pack_into("<H", data, 0x44, machine)
    path.write_bytes(data)
    return path


def _project(tmp_path: Path) -> Path:
    path = tmp_path / "pyproject.toml"
    path.write_text(
        '[project]\nname = "markbox-cli"\nversion = "0.1.0"\n'
        'description = "A YAML bookmark manager"\n',
        encoding="utf-8",
    )
    return path


def test_machine_detects_native_arm64_vs_x64(tmp_path):
    assert read_machine(_pe(tmp_path / "arm.exe", 0xAA64)) == "arm64"
    assert read_machine(_pe(tmp_path / "x64.exe", 0x8664)) == "x64"
    with pytest.raises(ValueError, match="PE"):
        read_machine(tmp_path / "missing.exe")


def test_dual_architecture_manifests_have_correct_asset_hashes_and_shims(tmp_path):
    x64 = _pe(tmp_path / "markbox.exe", 0x8664)
    arm64 = _pe(tmp_path / "markbox-arm64.exe", 0xAA64)
    files = generate_manifests(
        x64, tmp_path / "out", _project(tmp_path), arm64_executable=arm64
    )
    scoop = json.loads(files["scoop"].read_text(encoding="utf-8"))
    assert scoop["architecture"]["64bit"]["hash"] == hashlib.sha256(x64.read_bytes()).hexdigest()
    assert scoop["architecture"]["arm64"]["hash"] == hashlib.sha256(arm64.read_bytes()).hexdigest()
    assert scoop["architecture"]["arm64"]["url"].endswith("/markbox-arm64.exe")
    assert scoop["architecture"]["arm64"]["bin"] == [["markbox-arm64.exe", "markbox"]]
    assert scoop["autoupdate"]["architecture"]["arm64"]["url"].endswith("/markbox-arm64.exe")
    installer = YAML(typ="safe").load(files["winget-installer"].read_text(encoding="utf-8"))
    installers = {i["Architecture"]: i for i in installer["Installers"]}
    assert set(installers) == {"x64", "arm64"}
    assert installers["arm64"]["InstallerSha256"] == hashlib.sha256(arm64.read_bytes()).hexdigest().upper()


def test_native_arm_only_manifest_does_not_claim_x64_compatibility(tmp_path):
    arm64 = _pe(tmp_path / "markbox-arm64.exe", 0xAA64)
    files = generate_manifests(
        arm64, tmp_path / "out", _project(tmp_path), primary_arch="arm64"
    )
    scoop = json.loads(files["scoop"].read_text(encoding="utf-8"))
    assert set(scoop["architecture"]) == {"arm64"}
    installer = YAML(typ="safe").load(files["winget-installer"].read_text())
    assert [i["Architecture"] for i in installer["Installers"]] == ["arm64"]


def test_arm_workflow_builds_and_checks_native_arm_binary():
    wf = Path(__file__).resolve().parents[1] / ".github/workflows/release-windows-arm64.yml"
    cfg = YAML(typ="safe").load(wf.read_text())
    job = cfg["jobs"]["windows_arm64"]
    assert job["runs-on"] == "windows-11-arm"
    commands = "\n".join(s.get("run", "") for s in job["steps"])
    assert "check_pe_machine.py" in commands
    assert "markbox-arm64.exe --help" in commands
    assert "--primary-arch arm64" in commands
    assert any("upload-artifact@" in s.get("uses", "") for s in job["steps"])
    assert "release" not in cfg["jobs"]
