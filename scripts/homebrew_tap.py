"""Package a macOS CLI and generate a Homebrew formula from its exact hash."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import tarfile
import tomllib
from pathlib import Path

REPOSITORY = "RuchirChawdhry/test"
ASSET = "markbox-macos-arm64.tar.gz"


def make_formula(
    executable: Path,
    output_dir: Path,
    project_file: Path,
    *,
    release_root: str | None = None,
) -> tuple[Path, Path]:
    """Write versioned .tar.gz and Formula/markbox.rb; return both paths."""
    executable = Path(executable)
    if executable.name != "markbox":
        raise ValueError("Expected executable named markbox")
    if not executable.is_file() or executable.stat().st_size == 0:
        raise ValueError("Missing or empty macOS executable")

    metadata = tomllib.loads(Path(project_file).read_text(encoding="utf-8"))["project"]
    version = str(metadata["version"])
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:(?:a|b|rc)\d+)?", version):
        raise ValueError(f"Invalid release version: {version}")
    root = release_root or f"https://github.com/{REPOSITORY}/releases/download"
    url = f"{root.rstrip('/')}/v{version}/{ASSET}"

    output_dir = Path(output_dir)
    asset_path = output_dir / ASSET
    formula_path = output_dir / "Formula" / "markbox.rb"
    asset_path.parent.mkdir(parents=True, exist_ok=True)
    formula_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(asset_path, "w:gz") as archive:
        info = tarfile.TarInfo("markbox")
        info.size = executable.stat().st_size
        info.mode = 0o755
        info.mtime = 0
        with executable.open("rb") as binary:
            archive.addfile(info, binary)
    sha = hashlib.sha256(asset_path.read_bytes()).hexdigest()
    desc = json.dumps(str(metadata["description"]), ensure_ascii=True)
    formula = f"""class Markbox < Formula
  desc {desc}
  homepage "https://github.com/{REPOSITORY}"
  url "{url}"
  version "{version}"
  sha256 "{sha}"
  license :cannot_represent

  depends_on :macos
  depends_on arch: :arm64

  def install
    bin.install "markbox"
  end

  test do
    assert_match "markbox", shell_output("#{{bin}}/markbox --help").downcase
  end
end
"""
    formula_path.write_text(formula, encoding="utf-8")
    return asset_path, formula_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=Path("dist/macos/markbox"))
    parser.add_argument("--out", type=Path, default=Path("dist/homebrew"))
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    parser.add_argument("--release-root", help="Override release asset URL for local integration tests")
    args = parser.parse_args()
    asset, formula = make_formula(
        args.exe, args.out, args.project, release_root=args.release_root
    )
    print(json.dumps({"archive": str(asset), "formula": str(formula)}, indent=2))


if __name__ == "__main__":
    main()
