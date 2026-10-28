"""Exercise a real Scoop install and upgrade using a private local bucket.

Runs only on a disposable Windows CI runner. Creates a temporary Git bucket
remote and an HTTP server which serves the built markbox.exe. Does not publish.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from scripts.scoop_bucket import publish_manifest
from scripts.windows_manifests import generate_manifests


def command(*args: str, env: dict[str, str] | None = None) -> None:
    print("+", " ".join(args), flush=True)
    subprocess.run(args, check=True, env=env, timeout=120)


def scoop_command(env: dict[str, str], *args: str) -> None:
    # The shim directory is explicitly on PATH; installer changes to
    # Windows user PATH aren't visible to a previously started Python process.
    arguments = ", ".join(args)
    print(f"Scoop: {arguments}", flush=True)
    command(
        "pwsh",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        "$ErrorActionPreference = 'Stop'; "
        + "& scoop "
        + " ".join("'" + arg.replace("'", "''") + "'" for arg in args)
        + "; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }",
        env=env,
    )


def verify_installed(scoop_dir: Path, version: str) -> None:
    executable = scoop_dir / "apps" / "markbox" / version / "markbox.exe"
    if not executable.is_file():
        raise AssertionError(f"Scoop failed to install {version}: {executable}")
    command(str(executable), "--help")
    shim = scoop_dir / "shims" / "markbox.exe"
    if not shim.is_file():
        raise AssertionError(f"Scoop command shim missing: {shim}")
    command(str(shim), "--help")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    args = parser.parse_args()
    executable = args.exe.resolve()
    if not executable.is_file() or executable.stat().st_size == 0:
        raise FileNotFoundError(executable)

    with tempfile.TemporaryDirectory(prefix="markbox-scoop-e2e-") as folder:
        root = Path(folder).resolve()
        assets = root / "assets"
        assets.mkdir()
        handler = partial(SimpleHTTPRequestHandler, directory=str(assets))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        print(f"Testing Scoop against temporary local asset server {origin}", flush=True)

        try:
            bucket_remote = root / "scoop-origin.git"
            bucket_work = root / "bucket-publisher"
            command("git", "init", "--bare", str(bucket_remote))
            command("git", "-C", str(bucket_remote), "symbolic-ref", "HEAD", "refs/heads/main")
            command("git", "init", "-b", "main", str(bucket_work))
            command("git", "-C", str(bucket_work), "config", "user.name", "Scoop CI Test")
            command("git", "-C", str(bucket_work), "config", "user.email", "scoop-ci@example.invalid")
            command("git", "-C", str(bucket_work), "remote", "add", "origin", str(bucket_remote))

            def prepare_version(version: str) -> None:
                asset_path = assets / f"v{version}" / "markbox.exe"
                asset_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(executable, asset_path)
                # Only the local fixture project metadata changes.
                project_file = root / "pyproject.toml"
                source = args.project.read_text(encoding="utf-8")
                original = 'version = "0.1.0"'
                if original not in source:
                    raise AssertionError("This fixture expects Markbox version 0.1.0")
                project_file.write_text(source.replace(original, f'version = "{version}"', 1), encoding="utf-8")
                manifests = generate_manifests(
                    executable,
                    root / f"generated-{version}",
                    project_file,
                    release_base_url=origin,
                )
                path = publish_manifest(manifests["scoop"], bucket_work)
                data = json.loads(path.read_text(encoding="utf-8"))
                assert data["architecture"]["64bit"]["url"] == f"{origin}/v{version}/markbox.exe"
                command("git", "-C", str(bucket_work), "add", "bucket/markbox.json")
                command("git", "-C", str(bucket_work), "commit", "-m", f"Markbox {version}")
                command("git", "-C", str(bucket_work), "push", "origin", "main")

            prepare_version("0.1.0")
            scoop_dir = root / "scoop"
            env = os.environ.copy()
            env["SCOOP"] = str(scoop_dir)
            env["PATH"] = str(scoop_dir / "shims") + os.pathsep + env.get("PATH", "")
            env["CI"] = "true"
            env["NO_PROXY"] = "localhost,127.0.0.1"
            env["no_proxy"] = "localhost,127.0.0.1"

            print("Installing Scoop in isolated runner directory", flush=True)
            command(
                "pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                "$ErrorActionPreference = 'Stop'; "
                "$path = Join-Path $env:TEMP 'markbox-scoop-install.ps1'; "
                "Invoke-WebRequest https://get.scoop.sh -OutFile $path; "
                "& $path -RunAsAdmin -ScoopDir $env:SCOOP; "
                "if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }",
                env=env,
            )
            scoop_command(env, "bucket", "add", "e2e", bucket_remote.as_uri())
            scoop_command(env, "install", "e2e/markbox")
            verify_installed(scoop_dir, "0.1.0")

            prepare_version("0.1.1")
            # Scoop refreshes bucket Git remotes during its normal global
            # update. Pull our isolated fixture directly to avoid also fetching
            # Scoop's unrelated GitHub upstream, which can fail on CI network.
            command("git", "-C", str(scoop_dir / "buckets" / "e2e"), "pull", "--ff-only")
            scoop_command(env, "update", "markbox")
            verify_installed(scoop_dir, "0.1.1")

            scoop_command(env, "uninstall", "markbox")
            if (scoop_dir / "apps" / "markbox" / "current").exists():
                raise AssertionError("Scoop uninstall left an active installation")

            print("SCOOP E2E PASS: local Git bucket -> install v0.1.0 -> "
                  "push manifest v0.1.1 -> upgrade -> uninstall", flush=True)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    main()
