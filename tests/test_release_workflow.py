"""Protect the release workflow's event and publishing permissions."""

from pathlib import Path

from ruamel.yaml import YAML

RELEASE = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"


def _workflow():
    return YAML(typ="safe").load(RELEASE.read_text(encoding="utf-8"))


def test_tags_only_publish_and_manual_dispatch_cannot_publish():
    workflow = _workflow()
    assert workflow["on"]["push"]["tags"] == ["v*"]
    assert "workflow_dispatch" in workflow["on"]
    publish = workflow["jobs"]["publish"]
    assert "github.event_name == 'push'" in publish["if"]
    assert "refs/tags/v" in publish["if"]


def test_credentials_are_only_available_to_publish_job():
    workflow = _workflow()
    build = workflow["jobs"]["build"]
    publish = workflow["jobs"]["publish"]
    assert build["runs-on"] == "ubuntu-slim"
    assert publish["runs-on"] == "ubuntu-slim"
    assert build["permissions"] == {"contents": "read"}
    assert publish["permissions"]["id-token"] == "write"
    assert publish["needs"] == "build"
    assert "environment" not in publish  # GitHub Free private repos have no environments


def test_build_checks_version_and_main_branch_before_upload():
    workflow = _workflow()
    steps = workflow["jobs"]["build"]["steps"]
    commands = "\n".join(step.get("run", "") for step in steps)
    assert "scripts/check_release_tag.py" in commands
    assert "git merge-base --is-ancestor" in commands
    assert "uv build" in commands
    assert "scripts/verify_dist.py" in commands
    assert "markbox --help" in commands
    assert any("actions/upload-artifact@" in s.get("uses", "") for s in steps)


def test_publish_uses_oidc_and_artifact_without_rebuilding():
    workflow = _workflow()
    steps = workflow["jobs"]["publish"]["steps"]
    assert any("actions/download-artifact@" in s.get("uses", "") for s in steps)
    assert not any("actions/checkout@" in s.get("uses", "") for s in steps)
    commands = "\n".join(step.get("run", "") for step in steps)
    assert "uv publish --trusted-publishing always" in commands
    assert "uv build" not in commands
