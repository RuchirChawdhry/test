"""Generate Scoop and WinGet manifests for a tested portable Windows executable.

The generated manifests target PUBLIC GitHub Releases. Keeping the experiment
in a private repository does not make its release URLs publicly installable.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import tomllib
from pathlib import Path

from ruamel.yaml import YAML

MANIFEST_VERSION = "1.10.0"
IDENTIFIER = "RuchirChawdhry.Markbox"
REPOSITORY = "RuchirChawdhry/test"
PUBLISHER = "RuchirChawdhry"


def generate_manifests(
    executable: Path,
    output_dir: Path,
    project_file: Path,
    *,
    release_base_url: str | None = None,
    arm64_executable: Path | None = None,
    primary_arch: str = "x64",
) -> dict[str, Path]:
    executable = Path(executable)
    if primary_arch not in ("x64", "arm64"):
        raise ValueError(f"Unexpected primary Windows architecture: {primary_arch}")
    expected_name = "markbox.exe" if primary_arch == "x64" else "markbox-arm64.exe"
    if executable.name != expected_name:
        raise ValueError(f"The portable Windows executable must be named {expected_name}")
    if not executable.is_file() or executable.stat().st_size == 0:
        raise ValueError("Windows executable is missing or empty")
    if arm64_executable is not None:
        arm64_executable = Path(arm64_executable)
        if primary_arch != "x64" or arm64_executable.name != "markbox-arm64.exe":
            raise ValueError("Only x64+markbox-arm64.exe dual architecture builds are supported")
        if not arm64_executable.is_file() or arm64_executable.stat().st_size == 0:
            raise ValueError("ARM64 Windows executable is missing or empty")

    metadata = tomllib.loads(Path(project_file).read_text(encoding="utf-8"))["project"]
    version = str(metadata["version"])
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:(?:a|b|rc)\d+)?", version):
        raise ValueError(f"Invalid package version: {version!r}")
    description = str(metadata["description"])
    sha = hashlib.sha256(executable.read_bytes()).hexdigest()
    base = release_base_url or f"https://github.com/{REPOSITORY}/releases/download"
    url = f"{base.rstrip('/')}/v{version}/{executable.name}"
    repo_url = f"https://github.com/{REPOSITORY}"

    def scoop_entry(arch: str, exe: Path) -> dict:
        digest = hashlib.sha256(exe.read_bytes()).hexdigest()
        entry = {"url": f"{base.rstrip('/')}/v{version}/{exe.name}", "hash": digest}
        if arch == "arm64":
            entry["bin"] = [[exe.name, "markbox"]]
        return entry

    architectures = {"64bit": scoop_entry("64bit", executable)} if primary_arch == "x64" else {}
    installers = [{
        "Architecture": "x64" if primary_arch == "x64" else "arm64",
        "InstallerUrl": url,
        "InstallerSha256": sha.upper(),
    }]
    if primary_arch == "arm64":
        architectures["arm64"] = scoop_entry("arm64", executable)
    elif arm64_executable is not None:
        architectures["arm64"] = scoop_entry("arm64", arm64_executable)
        installers.append({
            "Architecture": "arm64",
            "InstallerUrl": f"{base.rstrip('/')}/v{version}/{arm64_executable.name}",
            "InstallerSha256": hashlib.sha256(arm64_executable.read_bytes()).hexdigest().upper(),
        })

    output_dir = Path(output_dir)
    scoop_path = output_dir / "scoop" / "markbox.json"
    winget_dir = output_dir / "winget" / "manifests" / "r" / PUBLISHER / "Markbox" / version
    scoop_path.parent.mkdir(parents=True, exist_ok=True)
    winget_dir.mkdir(parents=True, exist_ok=True)

    scoop = {
        "version": version,
        "description": description,
        "homepage": repo_url,
        "license": "Proprietary",
        "architecture": architectures,
        **({"bin": "markbox.exe"} if primary_arch == "x64" else {}),
        "checkver": {"github": repo_url},
        "autoupdate": {
            "architecture": {
                arch: {"url": f"{base.rstrip('/')}/v$version/{'markbox-arm64.exe' if arch == 'arm64' else 'markbox.exe'}"}
                for arch in architectures
            }
        },
    }
    scoop_path.write_text(json.dumps(scoop, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    version_path = winget_dir / f"{IDENTIFIER}.yaml"
    installer_path = winget_dir / f"{IDENTIFIER}.installer.yaml"
    locale_path = winget_dir / f"{IDENTIFIER}.locale.en-US.yaml"
    documents = {
        "winget-version": (version_path, "version", {
            "PackageIdentifier": IDENTIFIER,
            "PackageVersion": version,
            "DefaultLocale": "en-US",
            "ManifestType": "version",
            "ManifestVersion": MANIFEST_VERSION,
        }),
        "winget-installer": (installer_path, "installer", {
            "PackageIdentifier": IDENTIFIER,
            "PackageVersion": version,
            "InstallerType": "portable",
            "Commands": ["markbox"],
            "Installers": installers,
            "ManifestType": "installer",
            "ManifestVersion": MANIFEST_VERSION,
        }),
        "winget-locale": (locale_path, "defaultLocale", {
            "PackageIdentifier": IDENTIFIER,
            "PackageVersion": version,
            "PackageLocale": "en-US",
            "Publisher": PUBLISHER,
            "PackageName": "Markbox",
            # No LICENSE file has been committed to Markbox yet.
            "License": "Proprietary",
            "ShortDescription": description,
            "PackageUrl": repo_url,
            "ManifestType": "defaultLocale",
            "ManifestVersion": MANIFEST_VERSION,
        }),
    }
    yaml = YAML()
    yaml.default_flow_style = False
    for path, kind, payload in documents.values():
        with path.open("w", encoding="utf-8") as file:
            file.write(
                f"# yaml-language-server: $schema=https://aka.ms/"
                f"winget-manifest.{kind}.{MANIFEST_VERSION}.schema.json\n"
            )
            yaml.dump(payload, file)
    return {"scoop": scoop_path, **{key: path for key, (path, _, _) in documents.items()}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=Path("dist/windows/markbox.exe"))
    parser.add_argument("--out", type=Path, default=Path("dist/manifests"))
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    parser.add_argument("--release-base-url", help="Override the release asset root for integration testing")
    parser.add_argument("--arm64-exe", type=Path, help="Optional second native Windows executable")
    parser.add_argument("--primary-arch", default="x64", choices=("x64", "arm64"))
    args = parser.parse_args()
    files = generate_manifests(
        args.exe, args.out, args.project,
        release_base_url=args.release_base_url,
        arm64_executable=args.arm64_exe,
        primary_arch=args.primary_arch,
    )
    print(json.dumps({name: str(path) for name, path in files.items()}, indent=2))


if __name__ == "__main__":
    main()
