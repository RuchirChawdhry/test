"""Promote a verified Scoop manifest into a standalone Scoop bucket repository."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def publish_manifest(source: Path, bucket_repo: Path) -> Path:
    """Copy a generated Scoop manifest into the bucket, validating its identity."""
    source = Path(source)
    manifest = json.loads(source.read_text(encoding="utf-8"))
    if manifest.get("bin") != "markbox.exe":
        raise ValueError("Only the markbox.exe Scoop manifest is allowed")
    info = manifest.get("architecture", {}).get("64bit", {})
    digest = str(info.get("hash", ""))
    if not re.fullmatch(r"[a-fA-F0-9]{64}", digest):
        raise ValueError("Missing/invalid SHA-256 hash")
    if not info.get("url", "").endswith("/markbox.exe"):
        raise ValueError("Unexpected executable download URL")
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?", str(manifest.get("version", ""))):
        raise ValueError("Invalid Scoop package version")
    output = Path(bucket_repo) / "bucket" / "markbox.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    if not output.exists() or output.read_text(encoding="utf-8") != data:
        output.write_text(data, encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--bucket-repo", type=Path, required=True)
    args = parser.parse_args()
    print(publish_manifest(args.manifest, args.bucket_repo))


if __name__ == "__main__":
    main()
