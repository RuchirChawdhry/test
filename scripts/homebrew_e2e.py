"""Exercise real Homebrew install, upgrade and uninstall against an isolated tap.

Requires a macOS ARM64 GitHub runner with Homebrew installed. Every Git repository,
archive and HTTP server in this experiment is temporary; no public release is made.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from scripts.homebrew_tap import ASSET, make_formula

TAP = "rch/e2e"
FORMULA = f"{TAP}/markbox"


def run(*args: str, env: dict[str, str] | None = None) -> str:
    print("+", " ".join(args), flush=True)
    completed = subprocess.run(
        args, check=True, env=env, timeout=120, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    print(completed.stdout, flush=True)
    return completed.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    args = parser.parse_args()
    executable = args.exe.resolve()
    if not executable.is_file() or executable.stat().st_size == 0:
        raise ValueError(f"Missing/empty executable: {executable}")

    env = os.environ.copy()
    env.update({
        "HOMEBREW_NO_AUTO_UPDATE": "1",
        "HOMEBREW_NO_INSTALL_CLEANUP": "1",
        "HOMEBREW_NO_ANALYTICS": "1",
        "HOMEBREW_NO_ENV_HINTS": "1",
    })
    with tempfile.TemporaryDirectory(prefix="markbox-homebrew-") as directory:
        root = Path(directory).resolve()
        served = root / "assets"
        served.mkdir()
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            partial(SimpleHTTPRequestHandler, directory=str(served)),
        )
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        tapped = False
        try:
            remote = root / "homebrew-e2e.git"
            publisher = root / "tap-publisher"
            run("git", "init", "--bare", str(remote))
            run("git", "-C", str(remote), "symbolic-ref", "HEAD", "refs/heads/main")
            run("git", "init", "-b", "main", str(publisher))
            run("git", "-C", str(publisher), "config", "user.name", "Homebrew Test")
            run("git", "-C", str(publisher), "config", "user.email", "homebrew@example.invalid")
            run("git", "-C", str(publisher), "remote", "add", "origin", str(remote))

            original = args.project.read_text(encoding="utf-8")

            def publish_fixture(version: str) -> None:
                metadata = root / "pyproject.toml"
                if 'version = "0.1.0"' not in original:
                    raise AssertionError("This release fixture expects version 0.1.0")
                metadata.write_text(
                    original.replace('version = "0.1.0"', f'version = "{version}"', 1),
                    encoding="utf-8",
                )
                output = root / f"v{version}"
                archive, formula = make_formula(
                    executable, output, metadata, release_root=origin
                )
                destination = served / f"v{version}" / ASSET
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(archive, destination)
                tap_formula = publisher / "Formula" / "markbox.rb"
                tap_formula.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(formula, tap_formula)
                run("git", "-C", str(publisher), "add", "Formula/markbox.rb")
                run("git", "-C", str(publisher), "commit", "-m", f"Markbox {version}")
                run("git", "-C", str(publisher), "push", "origin", "main")

            publish_fixture("0.1.0")
            run("brew", "tap", TAP, remote.as_uri(), env=env)
            tapped = True
            run("brew", "install", "--formula", FORMULA, env=env)
            run("brew", "test", FORMULA, env=env)
            assert "0.1.0" in run("brew", "list", "--versions", FORMULA, env=env)
            run("markbox", "--help", env=env)

            publish_fixture("0.1.1")
            tap_checkout = run("brew", "--repository", TAP, env=env).strip()
            run("git", "-C", tap_checkout, "pull", "--ff-only")
            run("brew", "upgrade", FORMULA, env=env)
            run("brew", "test", FORMULA, env=env)
            assert "0.1.1" in run("brew", "list", "--versions", FORMULA, env=env)
            run("markbox", "--help", env=env)

            run("brew", "uninstall", "--force", FORMULA, env=env)
            if run("brew", "list", "--formula", env=env).splitlines().count("markbox"):
                raise AssertionError("Uninstall left markbox installed")
            print(
                "HOMEBREW E2E PASS: separate Git tap -> install 0.1.0 -> "
                "commit 0.1.1 -> brew upgrade -> brew uninstall",
                flush=True,
            )
        finally:
            if tapped:
                try:
                    run("brew", "untap", TAP, env=env)
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                    pass
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    main()
