"""Regression checks for packaging identity and release guards (no publication)."""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
import tomllib
import yaml
from packaging.version import InvalidVersion

SPEC = importlib.util.spec_from_file_location(
    "release_metadata",
    Path(__file__).with_name("release_metadata.py"),
)
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)
ROOT = Path(__file__).resolve().parents[2]


def test_metadata_identity():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    cargo = tomllib.loads((ROOT / "Cargo.toml").read_text())
    lock = tomllib.loads((ROOT / "Cargo.lock").read_text())
    assert project["project"]["name"] == cargo["package"]["name"] == "metorjson"
    assert project["project"]["version"] == cargo["package"]["version"]
    assert project["tool"]["maturin"]["module-name"] == "metorjson.metorjson"
    assert cargo["lib"]["name"] == "metorjson"
    assert cargo["package"]["publish"] is False
    assert any(p["name"] == "metorjson" for p in lock["package"])
    assert not any(p["name"] == "orjson" for p in lock["package"])
    assert (ROOT / "pysrc" / "metorjson" / "__init__.py").is_file()
    assert not (ROOT / "pysrc" / "orjson" / "__init__.py").exists()


@pytest.mark.parametrize("tags", [[], ["v3.11.0"], ["not-a-version", "v3.11.9"]])
def test_new_release(tags):
    release.validate_version("3.12.0", "release/v3.12.0", tags)


@pytest.mark.parametrize(
    ("version", "branch", "tags"),
    [
        ("3.12.0", "release/3.12.0", []),
        ("3.12.0", "feature/release", []),
        ("3.12.0", "release/v3.12.0", ["v3.12.0"]),
        ("3.12.0", "release/v3.12.0", ["v3.12.1"]),
        ("3.12.0+local", "release/v3.12.0+local", []),
        ("v3.12.0", "release/vv3.12.0", []),
        ("not a version", "release/vnot a version", []),
    ],
)
def test_invalid_release(version, branch, tags):
    with pytest.raises((ValueError, InvalidVersion)):
        release.validate_version(version, branch, tags)


def test_same_commit_retry():
    release.validate_version("3.12.0", "release/v3.12.0", ["v3.12.0"], same_commit=True)


@pytest.mark.parametrize("heading", ["## 3.12.0", "## 3.12.0 - 2026-09-30"])
def test_changelog(heading):
    assert (
        release.release_notes(
            f"# Changelog\n\n{heading}\n\n### Added\n\n- Fork\n\n## 3.11.9\nOld\n",
            "3.12.0",
        )
        == "### Added\n\n- Fork\n"
    )


@pytest.mark.parametrize(
    "notes", ["", "## 3.12.01\nWrong version", "## 3.12.0\n\n## 3.11.9\nOld"]
)
def test_missing_changelog(notes):
    with pytest.raises(ValueError, match="no nonempty entry"):
        release.release_notes(notes, "3.12.0")


def workflow(name):
    # BaseLoader avoids interpreting the YAML 1.2 key 'on' as a YAML 1.1 boolean.
    return yaml.load(
        (ROOT / ".github/workflows" / name).read_text(), Loader=yaml.BaseLoader
    )


def test_release_permissions_and_gate():
    doc = workflow("release.yml")
    assert set(doc["on"]) == {"pull_request"}
    assert doc["on"]["pull_request"] == {"types": ["closed"], "branches": ["master"]}
    assert doc["permissions"] == {}
    gate = doc["jobs"]["validate"]["if"]
    assert "github.event.pull_request.merged == true" in gate
    assert "github.event.pull_request.head.repo.full_name == github.repository" in gate
    assert "github.event.pull_request.base.ref == 'master'" in gate
    assert "startsWith(github.event.pull_request.head.ref, 'release/')" in gate
    assert doc["jobs"]["publish"]["environment"]["name"] == "pypi"
    assert doc["jobs"]["publish"]["environment"]["url"].endswith("/metorjson")
    token_jobs = {
        name
        for name, job in doc["jobs"].items()
        if job.get("permissions", {}).get("id-token") == "write"
    }
    assert token_jobs == {"generate-provenance", "publish"}
    assert (
        doc["jobs"]["build"]["with"]["ref"]
        == "${{ github.event.pull_request.merge_commit_sha }}"
    )


def test_artifact_workflow_cannot_publish():
    doc = workflow("artifact.yaml")
    assert set(doc["on"]) == {"workflow_dispatch", "workflow_call"}
    assert doc["permissions"] == {"contents": "read"}
    for job in doc["jobs"].values():
        assert "environment" not in job
        assert "permissions" not in job
        for step in job["steps"]:
            assert "gh-action-pypi-publish" not in step.get("uses", "")
            if step.get("uses", "").startswith("actions/checkout@"):
                assert step["with"]["ref"] == "${{ inputs.ref || github.sha }}"
                assert step["with"]["persist-credentials"] == "false"


def test_expected_archive_set(tmp_path):
    def check():
        return subprocess.run(
            [sys.executable, str(ROOT / "script/check-pypi"), str(tmp_path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    empty = check()
    assert empty.returncode != 0
    expected = [
        Path(line).name
        for line in empty.stdout.splitlines()
        if line.endswith((".whl", ".tar.gz"))
    ]
    assert len(expected) > 50
    assert all(name.startswith("metorjson-") for name in expected)
    for name in expected:
        (tmp_path / name).touch()
    assert check().returncode == 0
    stray = tmp_path / "orjson-3.12.0.tar.gz"
    stray.touch()
    assert check().returncode != 0
    stray.unlink()
    (tmp_path / next(name for name in expected if name.endswith(".whl"))).unlink()
    assert check().returncode != 0
