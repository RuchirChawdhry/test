"""Test a Python-source Homebrew formula using a separate local tap.

Runs on macOS and Linux GitHub Actions runners with brew and uv available.
The same Markbox sdist and pinned resources install via Homebrew's Python helper.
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

from scripts.homebrew_source import create_source_formula, dependency_resources


def run(*args: str, env: dict[str, str] | None = None, cwd: Path | None = None) -> str:
    print("+", " ".join(args), flush=True)
    result = subprocess.run(
        args, cwd=cwd, check=True, env=env, timeout=240,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    print(result.stdout, flush=True)
    return result.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdist", required=True, type=Path)
    parser.add_argument("--project", type=Path, default=Path("pyproject.toml"))
    args = parser.parse_args()
    source = args.sdist.resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    project = args.project.resolve()

    env = os.environ.copy()
    env.update({
        "HOMEBREW_NO_AUTO_UPDATE": "1",
        "HOMEBREW_NO_INSTALL_CLEANUP": "1",
        "HOMEBREW_NO_ANALYTICS": "1",
        "HOMEBREW_NO_ENV_HINTS": "1",
    })
    if shutil.which("brew") is None:
        raise RuntimeError("Homebrew must be installed before the integration test")
    with tempfile.TemporaryDirectory(prefix="markbox-python-brew-") as directory:
        root = Path(directory).resolve()
        deps = root / "deps-venv"
        run("uv", "venv", "--python", "3.14", str(deps))
        interpreter = deps / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        run("uv", "pip", "install", "--python", str(interpreter), str(project.parent))
        resources = dependency_resources(interpreter)
        print(f"Locked {len(resources)} transitive dependency resources", flush=True)

        served = root / "assets"
        sdist_dir = served / "v0.1.0"
        sdist_dir.mkdir(parents=True)
        shutil.copy2(source, sdist_dir / source.name)
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            partial(SimpleHTTPRequestHandler, directory=str(served)),
        )
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        tapped = False
        try:
            remote = root / "homebrew-source.git"
            publisher = root / "tap-publisher"
            run("git", "init", "--bare", str(remote))
            run("git", "-C", str(remote), "symbolic-ref", "HEAD", "refs/heads/main")
            run("git", "init", "-b", "main", str(publisher))
            run("git", "-C", str(publisher), "config", "user.name", "Homebrew Source E2E")
            run("git", "-C", str(publisher), "config", "user.email", "homebrew-source@example.invalid")
            run("git", "-C", str(publisher), "remote", "add", "origin", str(remote))

            formula = create_source_formula(
                source, publisher, project, resources, base_url=origin
            )
            run("git", "-C", str(publisher), "add", "Formula/markbox.rb")
            run("git", "-C", str(publisher), "commit", "-m", "Markbox Python 0.1.0")
            run("git", "-C", str(publisher), "push", "origin", "main")

            tap = "rch/python-e2e"
            name = f"{tap}/markbox"
            run("brew", "tap", tap, remote.as_uri(), env=env)
            tapped = True
            run("brew", "install", "--formula", name, env=env)
            run("brew", "test", name, env=env)
            assert "0.1.0" in run("brew", "list", "--versions", name, env=env)
            cli = run("brew", "--prefix", name, env=env).strip()
            run(str(Path(cli) / "bin" / "markbox"), "--help", env=env)
            print("HOMEBREW PYTHON SOURCE E2E PASS: " + os.uname().sysname, flush=True)
            run("brew", "uninstall", "--force", name, env=env)
        finally:
            if tapped:
                try:
                    run("brew", "untap", "rch/python-e2e", env=env)
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                    pass
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    main()
