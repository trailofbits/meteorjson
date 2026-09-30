# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Trail of Bits
# Modified for orjson-secure; see LICENSE-APACHE.
"""Validate a release PR and prepare its changelog entry before building."""

import os
import subprocess
import sys
from pathlib import Path

import tomllib
from packaging.version import InvalidVersion, Version


def validate_version(version, head_ref, tags, same_commit=False):
    release = Version(version)
    if str(release) != version or release.local is not None:
        raise ValueError("Release version must be canonical and have no local suffix")
    if head_ref != f"release/v{version}":
        raise ValueError(f"{head_ref} does not match release/v{version}")
    if same_commit:
        return
    versions = []
    for tag in tags:
        try:
            versions.append(Version(tag))
        except InvalidVersion:
            continue
    if versions and release <= max(versions):
        raise ValueError(f"v{version} must be newer than every existing version tag")


def release_notes(changelog, version):
    lines = changelog.splitlines()
    for index, line in enumerate(lines):
        if line == f"## {version}" or line.startswith(f"## {version} - "):
            body = []
            for following in lines[index + 1 :]:
                if following.startswith("## "):
                    break
                body.append(following)
            notes = "\n".join(body).strip()
            if notes:
                return notes + "\n"
            break
    raise ValueError(f"CHANGELOG.md has no nonempty entry for {version}")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
    version = project["version"]
    if project["name"] != "orjson-secure":
        raise ValueError("Refusing to release a different distribution")
    # Validate before constructing a Git ref or writing any workflow outputs.
    validate_version(version, os.environ["HEAD_REF"], [])
    commit = git("rev-parse", "HEAD")
    tag = f"v{version}"
    tag_ref = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    tag_commit = tag_ref.stdout.strip() if tag_ref.returncode == 0 else ""
    if tag_commit and tag_commit != commit:
        raise ValueError(f"{tag} already points at a different commit")
    validate_version(
        version,
        os.environ["HEAD_REF"],
        git("tag", "--list", "v*").splitlines(),
        same_commit=tag_commit == commit,
    )
    Path("release-notes.md").write_text(
        release_notes(Path("CHANGELOG.md").read_text(), version),
        encoding="utf-8",
    )
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        output.write(f"release-version={version}\n")
    print(f"Validated {project['name']} {version} at {commit}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError) as exc:
        sys.exit(str(exc))
