# Distribution rename validation

This change renames the distribution and Rust package to `orjson-secure` while
retaining the `orjson` import and native module. No production Rust/C/Python API
source is changed relative to the guarded baseline. Version remains `3.12.0`.

## Local checks (2026-09-30)

Environment: Linux x86_64, CPython 3.12.14, Rust 1.98.0, maturin 1.15.0,
pytest 9.1.1. The native extension was built in release mode with the lockfile.
The declared minimum Rust 1.95.0 was also tested: wheel build and the same
1,981-test suite passed with 6 skips.

Passed:

- Wheel build: `orjson_secure-3.12.0-cp312-cp312-manylinux_2_34_x86_64.whl`
- Installed distribution metadata reports `Name: orjson-secure`, version 3.12.0;
  `import orjson`, typed package files, native extension and round-trip work
- Wheel retains LICENSE-APACHE, LICENSE-MIT and LICENSE-MPL-2.0
- Vendored source archive: `orjson_secure-3.12.0.tar.gz`
- Strict `twine check` for the wheel and source archive
- Offline, no-build-isolation source-archive build/install with
  `CARGO_NET_OFFLINE=true`, followed by metadata/import checks
- Python regression/property suite: 1,981 passed, 6 skipped, with
  `PYTHONMALLOC=debug` and the repository test requirements installed
- 20 packaging/release tests, including version ordering, exact release branch
  names, dated changelog extraction, metadata identity, minimum token permissions,
  no publishing from the native artifact workflow, and expected archive names
- Ruff lint/format for changed Python release/packaging scripts, version checks,
  shell syntax checks for changed Unix build scripts, and `git diff --check`
- actionlint 1.7.12 (without optional ShellCheck integration) for the release,
  packaging and native artifact workflows,
  excluding only its outdated-schema diagnostics for `concurrency.queue` and
  the `ubuntu-26.04`/`xcode-27` runner labels. Those are supported in current
  [GitHub concurrency documentation](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
  and [runner-image documentation](https://github.com/actions/runner-images)

The full cross-platform wheel matrix and actual release/publishing path have not
been executed. The local wheel's manylinux_2_34 tag reflects this build host;
it is not a substitute for the dedicated release matrix. PyPI project ownership,
trusted-publisher registration, GitHub environment protection and the private
repository's artifact-attestation entitlement remain setup prerequisites.

No tags, GitHub releases, PyPI packages, credentials or publisher grants were
created during these checks. See [RELEASING.md](../RELEASING.md) for the workflow.
