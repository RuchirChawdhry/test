"""Contracts for Python-source Homebrew formulae and multi-platform installation."""

import hashlib
import tarfile
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from scripts.homebrew_source import create_source_formula


def test_source_formula_uses_pinned_dependency_resources(tmp_path):
    archive = tmp_path / "markbox_cli-0.1.0.tar.gz"
    with tarfile.open(archive, "w:gz"):
        pass
    p = tmp_path / "pyproject.toml"
    p.write_text('[project]\nname = "markbox-cli"\nversion = "0.1.0"\n'
                 'description = "A bookmark manager"\n', encoding="utf-8")
    resources = [
        {"name": "rich", "url": "https://files.pythonhosted.org/packages/rich.tar.gz", "sha256": "a" * 64},
        {"name": "cyclopts", "url": "https://files.pythonhosted.org/packages/cyclopts.tar.gz", "sha256": "b" * 64},
    ]
    formula = create_source_formula(archive, tmp_path / "tap", p, resources,
                                    base_url="http://127.0.0.1:8009")
    content = formula.read_text(encoding="utf-8")
    assert 'include Language::Python::Virtualenv' in content
    assert 'virtualenv_install_with_resources' in content
    assert 'depends_on "python@3.14"' in content
    assert 'url "http://127.0.0.1:8009/v0.1.0/markbox_cli-0.1.0.tar.gz"' in content
    assert f'sha256 "{hashlib.sha256(archive.read_bytes()).hexdigest()}"' in content
    assert 'resource "rich" do' in content
    assert 'resource "cyclopts" do' in content
    assert 'bin}/markbox --help' in content


def test_unpinned_or_duplicate_resources_rejected(tmp_path):
    archive = tmp_path / "markbox_cli-0.1.0.tar.gz"
    archive.write_bytes(b"sample")
    p = tmp_path / "pyproject.toml"
    p.write_text('[project]\nname = "markbox-cli"\nversion = "0.1.0"\n'
                 'description = "A bookmark manager"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="SHA-256"):
        create_source_formula(archive, tmp_path / "tap", p,
                              [{"name": "rich", "url": "https://pypi.org/rich", "sha256": "bad"}])
    with pytest.raises(ValueError, match="duplicate"):
        create_source_formula(archive, tmp_path / "tap", p,
                              [{"name": "rich", "url": "https://x/rich", "sha256": "a" * 64}] * 2)


def test_workflow_targets_mac_intel_arm_and_linux_intel_arm():
    path = Path(__file__).resolve().parents[1] / ".github/workflows/homebrew-python-source.yml"
    workflow = YAML(typ="safe").load(path.read_text(encoding="utf-8"))
    runners = {row["runner"] for row in workflow["jobs"]["source"]["strategy"]["matrix"]["include"]}
    assert runners == {"macos-15", "macos-15-intel", "ubuntu-24.04", "ubuntu-24.04-arm"}
    steps = workflow["jobs"]["source"]["steps"]
    commands = "\n".join(step.get("run", "") for step in steps)
    assert "scripts.homebrew_source_e2e" in commands
    assert "virtualenv_install_with_resources" in (
        Path(__file__).resolve().parents[1] / "scripts/homebrew_source.py"
    ).read_text()
    assert "push" not in workflow["on"]
    assert "release" not in workflow["jobs"]
