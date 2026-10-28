"""Make a Homebrew Python formula with pinned resources from a local sdist."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tomllib
import urllib.request
from pathlib import Path


def dependency_resources(python_exe: Path) -> list[dict[str, str]]:
    """Resolve installed project dependencies to exact PyPI sdists and SHA-256."""
    script = (
        "import importlib.metadata as m, json;"
        "print(json.dumps({d.metadata['Name']:d.version for d in m.distributions()}))"
    )
    result = subprocess.run(
        [str(python_exe), "-c", script], check=True, capture_output=True, text=True, timeout=60
    )
    installed = json.loads(result.stdout)
    output = []
    for name, version in sorted(installed.items(), key=lambda item: item[0].lower()):
        if re.sub(r"[-_.]+", "-", name).lower() == "markbox-cli":
            continue
        safe_name = urllib.parse.quote(name, safe="")
        with urllib.request.urlopen(
            f"https://pypi.org/pypi/{safe_name}/{version}/json", timeout=30
        ) as response:
            releases = json.load(response)["urls"]
        candidates = [file for file in releases if file.get("packagetype") == "sdist"]
        if len(candidates) != 1:
            raise ValueError(f"Missing unique source resource for {name} {version}")
        file = candidates[0]
        output.append({
            "name": name.lower(),
            "url": file["url"],
            "sha256": file["digests"]["sha256"],
        })
    if not output:
        raise ValueError("Python dependency resolver produced no resources")
    return output


def create_source_formula(
    archive: Path,
    output_dir: Path,
    project_file: Path,
    resources: list[dict[str, str]],
    *,
    base_url: str = "https://github.com/RuchirChawdhry/test/releases/download",
) -> Path:
    archive = Path(archive)
    if not archive.is_file() or archive.stat().st_size == 0:
        raise ValueError("Missing or empty source distribution")
    project = tomllib.loads(Path(project_file).read_text(encoding="utf-8"))["project"]
    version = str(project["version"])
    expected = f"markbox_cli-{version}.tar.gz"
    if archive.name != expected:
        raise ValueError(f"Expected source distribution named {expected}")

    resources_ruby = []
    seen = set()
    for resource in resources:
        name = resource["name"].lower()
        if name in seen:
            raise ValueError(f"Found duplicate resource: {name}")
        seen.add(name)
        digest = str(resource["sha256"])
        if re.fullmatch(r"[a-fA-F0-9]{64}", digest) is None:
            raise ValueError(f"Invalid SHA-256 for resource {name}")
        url = str(resource["url"])
        if not url.startswith(("https://", "http://127.0.0.1:")):
            raise ValueError(f"Unexpected resource URL for {name}")
        resources_ruby.append(
            f'  resource "{name}" do\n'
            f'    url "{url}"\n'
            f'    sha256 "{digest}"\n'
            f'  end\n'
        )
    if not resources_ruby:
        raise ValueError("Python formula must include pinned dependency resources")

    source_sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    source_url = f"{base_url.rstrip('/')}/v{version}/{archive.name}"
    description = json.dumps(str(project["description"]), ensure_ascii=True)
    formula = f"""class Markbox < Formula
  include Language::Python::Virtualenv

  desc {description}
  homepage "https://github.com/RuchirChawdhry/test"
  url "{source_url}"
  sha256 "{source_sha}"
  version "{version}"
  license :cannot_represent

  depends_on "python@3.14"

{chr(10).join(resources_ruby)}
  def install
    virtualenv_install_with_resources
  end

  test do
    assert_match "markbox", shell_output("#{{bin}}/markbox --help").downcase
  end
end
"""
    output = Path(output_dir) / "Formula" / "markbox.rb"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(formula, encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdist", type=Path, required=True)
    parser.add_argument("--deps-python", type=Path, required=True)
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    parser.add_argument("--out", type=Path, default=Path("dist/homebrew-source"))
    parser.add_argument("--base-url", default="https://github.com/RuchirChawdhry/test/releases/download")
    args = parser.parse_args()
    resources = dependency_resources(args.deps_python)
    formula = create_source_formula(
        args.sdist, args.out, args.project, resources, base_url=args.base_url
    )
    print(json.dumps({"formula": str(formula), "resources": len(resources)}, indent=2))


if __name__ == "__main__":
    main()
