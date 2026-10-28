"""CI contract for building, smoke-testing, and retaining Python distributions."""

from pathlib import Path

from ruamel.yaml import YAML

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci.yml"


def test_distribution_build_is_validated_before_upload():
    config = YAML(typ="safe").load(WORKFLOW.read_text(encoding="utf-8"))
    job = config["jobs"]["quality"]
    assert job["runs-on"] == "ubuntu-slim"

    steps = job["steps"]
    names = [step.get("name", "") for step in steps]
    required = [
        "Build distributions",
        "Verify distribution metadata",
        "Smoke-test installed wheel",
        "Upload Python distributions",
    ]
    assert all(name in names for name in required)
    assert [names.index(name) for name in required] == sorted(names.index(name) for name in required)

    by_name = {step.get("name"): step for step in steps}
    assert "uv build" in by_name["Build distributions"]["run"]
    assert "scripts/verify_dist.py" in by_name["Verify distribution metadata"]["run"]
    smoke = by_name["Smoke-test installed wheel"]["run"]
    assert "uv pip install" in smoke
    assert "dist/" in smoke
    assert "markbox --help" in smoke

    upload = by_name["Upload Python distributions"]
    assert "actions/upload-artifact@" in upload["uses"]
    assert upload["with"]["path"] == "dist/"
    assert upload["with"]["name"] == "markbox-distributions"
