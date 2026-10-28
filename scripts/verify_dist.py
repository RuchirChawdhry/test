"""Validate the actual installable Markbox wheel and source distribution."""

from __future__ import annotations

import argparse
import json
import re
import tarfile
import tomllib
from email.parser import Parser
from pathlib import Path
from zipfile import ZipFile


def verify_distribution(dist_dir: Path, project_file: Path) -> dict[str, str | int]:
    """Check filenames, package contents, wheel metadata and console entry point."""
    project = tomllib.loads(Path(project_file).read_text(encoding="utf-8"))["project"]
    name = project["name"]
    version = project["version"]
    stem = f"{re.sub(r'[-_.]+', '_', name).lower()}-{version}"
    dist_dir = Path(dist_dir)
    wheel_files = sorted(dist_dir.glob("*.whl"))
    if len(wheel_files) != 1 or wheel_files[0].name != f"{stem}-py3-none-any.whl":
        raise ValueError(f"Expected exactly one pure-Python wheel: {stem}-py3-none-any.whl")
    sdist_files = sorted(dist_dir.glob("*.tar.gz"))
    if len(sdist_files) != 1 or sdist_files[0].name != f"{stem}.tar.gz":
        raise ValueError(f"Expected exactly one source distribution: {stem}.tar.gz")
    wheel, sdist = wheel_files[0], sdist_files[0]
    with ZipFile(wheel) as archive:
        members = set(archive.namelist())
        needed = {
            "markbox/__init__.py",
            "markbox/cli.py",
            "markbox/store.py",
            f"{stem}.dist-info/METADATA",
            f"{stem}.dist-info/WHEEL",
            f"{stem}.dist-info/entry_points.txt",
        }
        if missing := needed - members:
            raise ValueError(f"Missing files inside wheel: {sorted(missing)}")
        metadata = Parser().parsestr(archive.read(f"{stem}.dist-info/METADATA").decode("utf-8"))
        if metadata.get("Name", "").casefold() != name.casefold() or metadata.get("Version") != version:
            raise ValueError("Wheel distribution metadata does not match pyproject.toml")
        wheel_meta = archive.read(f"{stem}.dist-info/WHEEL").decode("utf-8")
        if "Tag: py3-none-any" not in wheel_meta:
            raise ValueError("Wheel compatibility tag is not py3-none-any")
        entrypoints = archive.read(f"{stem}.dist-info/entry_points.txt").decode("utf-8")
        if "markbox = markbox.cli:main" not in entrypoints:
            raise ValueError("Missing expected markbox console entry point")
    with tarfile.open(sdist, mode="r:gz") as archive:
        members = set(archive.getnames())
        needed = {
            f"{stem}/pyproject.toml",
            f"{stem}/src/markbox/cli.py",
            f"{stem}/src/markbox/store.py",
        }
        if missing := needed - members:
            raise ValueError(f"Missing files inside source distribution: {sorted(missing)}")
    return {"wheel": wheel.name, "sdist": sdist.name, "wheel_bytes": wheel.stat().st_size}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    args = parser.parse_args()
    print(json.dumps(verify_distribution(args.dist, args.project), indent=2))


if __name__ == "__main__":
    main()
