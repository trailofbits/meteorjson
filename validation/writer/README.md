# Bounded normal-input writer validation

This harness validates the guarded writer with ordinary functional inputs.
It uses the single suite at `../../test/test_writer_properties.py`; no adjacent
test copy is included, so recursive pytest discovery cannot double-collect it.

Archived runs passed 230 cases each on unchanged guarded release, checked
optimized release, and checked development builds (Linux x86_64, CPython
3.12.14, Rust 1.98.1). Each run includes 3,000 deterministic document checks:
600 distinct seeded documents repeated across five option combinations,
165 NumPy dtype/shape/option cases, and 45 other functional cases. The three
sanitized `result-*.json` files retain those results and extension hashes.
Machine-local extension paths have been replaced with build labels.

`instrument_checked.py` creates a separate source copy, rejects an existing
destination, and adds unconditional capacity assertions to that copy. It checks
existing byte/slice/bool/null store preconditions, cursor/advance bounds, cached
cutoff consistency, and reserve postconditions. The raw-pointer API does not
carry physical store widths, so not every numeric/SIMD write is independently
instrumented. These are regression checks, not a proof of memory safety, and
are not ASan/MSan/Miri runs.

`run_bounded.py` requires Linux/POSIX resource limits, pytest, NumPy, and an
explicitly selected extracted patched wheel. Each run disables core files,
sets PYTHONMALLOC=debug, limits address space to 2 GiB, CPU time to 90 seconds,
and wall time to 120 seconds, and stops pytest on the first failure.
Random seeds are 1729, 20260930, 8675309, and 314159. Random generation caps
depth at 4, children at 5, and string length at 12,000 characters.

From the guarded repository, with Python/build dependencies already installed:

```sh
python validation/writer/instrument_checked.py . ../guarded-checked
RUSTFLAGS='-C debug-assertions=yes -C overflow-checks=yes' \
  maturin build --release --locked --manifest-path ../guarded-checked/Cargo.toml \
  --out ../checked-wheels
python -m zipfile -e /path/to/exact-checked-wheel.whl ../checked-module
python validation/writer/run_bounded.py ../checked-module checked-result.json
```

Use the exact generated wheel filename. For checked development validation,
build without `--release` and use a separate target/output directory. The
repository development profile is optimized with debug information and checks.
After checked validation succeeds, build the unchanged guarded release and run
the same bounded runner against its extracted wheel. The full repository suite
can be run using `pytest -q test` after installing the selected build and test
dependencies, as described in the upstream README.

The first historical run identified a test-oracle error: dataclass output keeps
field order while SORT_KEYS sorts dictionary keys. The oracle was corrected to
compare decoded dataclass semantics; no production writer edit was required.
All three final results use the corrected suite. The added test-only patch is
preserved exactly. The runner's sole adaptation is the suite path above.

The harness has not been validated with the experimental batch, parent-budget,
or prepass implementations. Allocation failures, arithmetic near machine
limits, unsupported/concurrent mutation, recursion limits, other ABIs/Python
versions, free-threaded builds, and other platforms remain outside coverage.
