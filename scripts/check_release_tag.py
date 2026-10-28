"""Reject malformed release tags and version mismatches before packaging."""

from __future__ import annotations

import argparse
import re
import tomllib
from pathlib import Path

RELEASE_TAG = re.compile(r"v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:(?:a|b|rc)\d+)?\Z")


def validate_release_tag(tag: str, version: str) -> str:
    """Return version if the release tag is well-formed and matches metadata."""
    if RELEASE_TAG.fullmatch(tag) is None or tag != f"v{version}":
        raise ValueError(f"Invalid release tag {tag!r}; expected v{version} matching pyproject.toml")
    return version


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", help="Git tag, e.g. v0.1.0")
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    args = parser.parse_args()
    metadata = tomllib.loads(args.project.read_text(encoding="utf-8"))
    version = str(metadata["project"]["version"])
    print(f"Release version validated: {validate_release_tag(args.tag, version)}")


if __name__ == "__main__":
    main()
