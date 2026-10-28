"""Guard against duplicate GitHub Actions runs for PR branches."""

from pathlib import Path

from ruamel.yaml import YAML

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci.yml"


def _config() -> dict:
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


def test_python_checks_share_one_ubuntu_slim_runner():
    config = _config()
    assert list(config["jobs"]) == ["quality"]
    quality = config["jobs"]["quality"]
    assert quality["runs-on"] == "ubuntu-slim"
    assert "strategy" not in quality


def test_all_supported_pythons_are_tested_sequentially():
    steps = _config()["jobs"]["quality"]["steps"]
    runs = [step.get("run", "") for step in steps]
    assert any("uv python install 3.11 3.12 3.13 3.14" in command for command in runs)
    assert any("uv run --python \"$version\" pytest -q" in command for command in runs)
    assert any("for version in 3.11 3.12 3.13 3.14; do" in command for command in runs)


def test_each_python_runs_even_if_previous_version_fails():
    steps = _config()["jobs"]["quality"]["steps"]
    checks = next(step["run"] for step in steps if step.get("name") == "Test supported Python versions")
    assert "if uv run --python \"$version\" pytest -q; then" in checks
    assert 'failed=1' in checks
    assert 'exit "$failed"' in checks
