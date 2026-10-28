"""Guard against duplicate GitHub Actions runs for PR branches."""

from pathlib import Path


WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci.yml"


def _config() -> dict:
    from ruamel.yaml import YAML

    return YAML(typ="safe").load(WORKFLOW.read_text(encoding="utf-8"))


def test_feature_branch_push_does_not_run_ci_twice():
    """Only main pushes should trigger a push event; feature PRs use pull_request."""
    config = _config()
    assert config["on"]["push"] == {"branches": ["main"]}
    assert "pull_request" in config["on"]


def test_ci_allows_manual_dispatch():
    assert "workflow_dispatch" in _config()["on"]


def test_superseded_runs_are_cancelled():
    concurrency = _config()["concurrency"]
    assert concurrency["cancel-in-progress"] is True
    assert "github.event.pull_request.number || github.ref" in concurrency["group"]
