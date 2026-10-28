"""CI contract for portable Windows CLI and safely gated release assets."""

from pathlib import Path

from ruamel.yaml import YAML

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release-windows.yml"


def _config() -> dict:
    return YAML(typ="safe").load(WORKFLOW.read_text(encoding="utf-8"))


def test_prs_and_manual_runs_build_but_do_not_publish():
    cfg = _config()
    assert cfg["on"]["push"]["tags"] == ["v*"]
    assert "pull_request" in cfg["on"]
    assert "workflow_dispatch" in cfg["on"]
    release = cfg["jobs"]["release"]
    assert release["if"].find("github.event_name == 'push'") != -1
    assert "refs/tags/v" in release["if"]


def test_windows_build_and_manifest_generation_and_smoke_test():
    cfg = _config()
    build = cfg["jobs"]["build_windows"]
    assert build["runs-on"] == "windows-latest"
    assert build["permissions"] == {"contents": "read"}
    steps = build["steps"]
    commands = "\n".join(s.get("run", "") for s in steps)
    assert "pyinstaller" in commands.lower()
    assert "scripts/windows_manifests.py" in commands
    assert "markbox.exe --help" in commands
    assert "scripts/check_release_tag.py" in commands
    assert "git merge-base --is-ancestor" in commands
    assert any("actions/upload-artifact@" in s.get("uses", "") for s in steps)


def test_only_release_job_can_create_github_release():
    cfg = _config()
    release = cfg["jobs"]["release"]
    assert release["needs"] == "build_windows"
    assert release["permissions"] == {"contents": "write"}
    steps = release["steps"]
    assert not any("actions/checkout@" in s.get("uses", "") for s in steps)
    assert any("actions/download-artifact@" in s.get("uses", "") for s in steps)
    commands = "\n".join(s.get("run", "") for s in steps)
    assert "gh release create" in commands
    assert "gh release upload" in commands
