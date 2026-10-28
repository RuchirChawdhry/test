"""Distribution smoke checks: expected wheel and sdist structure and CLI entry point."""

from __future__ import annotations

import io
import tarfile
from pathlib import Path
from zipfile import ZipFile

import pytest

from scripts.verify_dist import verify_distribution


def _fake_dist(tmp_path: Path, *, entrypoint: str = "markbox = markbox.cli:main", version: str = "0.1.0"):
    (tmp_path / "pyproject.toml").write_text(
        f'[project]\nname = "markbox-cli"\nversion = "{version}"\n', encoding="utf-8"
    )
    dist = tmp_path / "dist"
    dist.mkdir()
    prefix = f"markbox_cli-{version}"
    wheel = dist / f"{prefix}-py3-none-any.whl"
    with ZipFile(wheel, "w") as z:
        z.writestr("markbox/__init__.py", "")
        z.writestr("markbox/cli.py", "def main(): pass")
        z.writestr("markbox/store.py", "")
        z.writestr(f"{prefix}.dist-info/METADATA", f"Name: markbox-cli\nVersion: {version}\n")
        z.writestr(f"{prefix}.dist-info/WHEEL", "Wheel-Version: 1.0\nTag: py3-none-any\n")
        z.writestr(f"{prefix}.dist-info/entry_points.txt", "[console_scripts]\n" + entrypoint + "\n")
    archive = dist / f"{prefix}.tar.gz"
    with tarfile.open(archive, "w:gz") as tf:
        for name in ("pyproject.toml", "src/markbox/cli.py", "src/markbox/store.py"):
            data = b"sample"
            info = tarfile.TarInfo(f"{prefix}/{name}")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    return dist, wheel


def test_valid_wheel_and_sdist(tmp_path):
    dist, _ = _fake_dist(tmp_path)
    result = verify_distribution(dist, tmp_path / "pyproject.toml")
    assert result["wheel"].endswith("-py3-none-any.whl")
    assert result["sdist"].endswith(".tar.gz")


def test_reject_missing_console_entry(tmp_path):
    dist, _ = _fake_dist(tmp_path, entrypoint="other = other:main")
    with pytest.raises(ValueError, match="console entry"):
        verify_distribution(dist, tmp_path / "pyproject.toml")


def test_reject_missing_source_archive(tmp_path):
    dist, _ = _fake_dist(tmp_path)
    for archive in dist.glob("*.tar.gz"):
        archive.unlink()
    with pytest.raises(ValueError, match="source distribution"):
        verify_distribution(dist, tmp_path / "pyproject.toml")


def test_reject_wrong_wheel_tag(tmp_path):
    dist, wheel = _fake_dist(tmp_path)
    wrong = wheel.with_name(wheel.name.replace("py3-none-any", "cp312-cp312-linux_x86_64"))
    wheel.rename(wrong)
    with pytest.raises(ValueError, match="wheel"):
        verify_distribution(dist, tmp_path / "pyproject.toml")
