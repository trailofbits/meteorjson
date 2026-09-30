# Releasing orjson-secure

The distribution is **orjson-secure**, and archives use **orjson_secure**.
The Python package, extension, public API and import remain **orjson**.
This is a research fork, not a security certification. Preserve upstream
copyright and license notices. The Rust package is not published to crates.io.

## One-time setup, separately authorized

The repository contains workflow configuration only. No PyPI publisher,
GitHub environment protection rule, credential, release or package is created
by adding these files. Before the first real release, a maintainer must:

1. Confirm that the PyPI project name `orjson-secure` is available or controlled
   by the intended owner. Configure a pending or existing GitHub trusted publisher:
   - PyPI project: `orjson-secure`
   - GitHub owner: `DarkaMaul`
   - Repository: `orjson-secure`
   - Workflow filename: `release.yml`
   - Environment name: `pypi` (case-sensitive)
2. Create and protect the GitHub `pypi` environment with required reviewers and
   an appropriate deployment branch policy. Only approved releases should reach
   the publishing job. Restrict changes to the release workflow through normal
   repository review rules. These settings are not enforced by the YAML alone.
3. Confirm the repository's plan supports artifact attestations. GitHub requires
   an eligible Enterprise plan for attestations in private repositories. If that
   feature is unavailable, the provenance job fails closed and no PyPI upload
   occurs; resolve that deliberately before releasing.
4. Confirm availability of the native runners inherited from upstream,
   including `ubuntu-26.04`, `ubuntu-26.04-arm`, `xcode-27`,
   `windows-2025-vs2026`, and `windows-11-vs2026-arm`.

Publisher registration and persistent-access or protection changes require
separate approval. Do not add a long-lived PyPI API token as a workaround.
See the official [PyPI trusted-publishing guide](https://docs.pypi.org/trusted-publishers/)
and [GitHub artifact-attestation prerequisites](https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds).

## Validate before release

- Normal PRs run `packaging.yml`: metadata/release-guard tests, a Linux wheel and
  sdist, metadata checks, an installed-import check and the Python regression suite.
- The complete native matrix is in `artifact.yaml`. Run it manually on the
  candidate revision for a publish-free cross-platform rehearsal. Its token is
  read-only and it has no PyPI environment or publishing step.
- Version metadata is intentionally still `3.12.0`, matching the imported source.
  Decide the first fork release version explicitly and add its own changelog
  entry; inherited upstream entries describe upstream releases.

## Release PR

1. Update `pyproject.toml`, `Cargo.toml` and the root package entry in `Cargo.lock`
   to the same new version. Add a nonempty `## <version> - YYYY-MM-DD` (or
   `## <version>`) section in `CHANGELOG.md` describing the fork's changes.
2. Open a same-repository PR named `release/v<version>` targeting `master`.
   The branch name must match the canonical package version exactly, without a
   local version suffix. New versions must exceed all existing version tags.
3. Review all changes and passing checks. Merging that release PR is the release
   trigger. Ordinary PR merges, branch pushes, tag pushes, closed unmerged PRs
   and PRs from forks do not trigger publication.
4. The workflow validates version and changelog, builds and tests the exact merge
   commit through the native matrix, and verifies the expected wheel/sdist set.
   It then creates a non-overwriting version tag, attests the distributions,
   creates a GitHub release, and waits for the `pypi` environment approval (if
   configured) before publishing via OIDC trusted publishing.

Build jobs have read-only repository access. Only tag/release jobs receive
`contents: write`; only provenance and PyPI jobs receive `id-token: write`.
No workflow caches or stored PyPI credentials are used for publishing.
The release workflow is adapted from
[Trail of Bits idac](https://github.com/trailofbits/idac/blob/main/.github/workflows/release.yml)
with a native wheel matrix instead of a pure-Python build and dated changelog
support. Its FIFO concurrency setting (`queue: max`) requires current GitHub
Actions support; older actionlint versions may not recognize that key.

## Retry a failed release

Rerun the same release workflow run. An existing version tag is accepted only
when it resolves to the exact same merge commit, and a conflicting tag fails.
Do not move tags or replace published assets. Once a GitHub release exists,
its assets and SHA256SUMS manifest remain the source for PyPI retries so partial
uploads reuse identical bytes; the workflow checks the complete expected release
asset set and verifies checksums before allowing publication; the publisher skips already-uploaded files. A missing or incomplete
GitHub asset set needs deliberate maintainer investigation, not an automatic
replacement. PyPI release files cannot be replaced by rerunning the workflow.

Do not merge a release PR simply to test publisher setup. Merging this packaging
PR does not release anything because its branch is outside `release/`.
