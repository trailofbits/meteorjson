# Speed-first writer capacity repair

Base: `ijl/orjson` revision `6737895a1a4e3e26df0569a40147893a786f9a58`
(3.12.0).

This note records the guarded starting candidate and its earlier validation.
See `../ORJSON_SECURE.md` for the status of the current branch.

The patch retains the direct Python bytes output,
SIMD string paths, existing numeric routines, allocator and dependencies.

## Repair

Deleting `debug_assert!` alone would not protect optimized builds: those checks
are already disabled in release. The repair establishes capacity before writes:

- Compact array/map closers reserve their own space after child serialization
- The final newline/NUL operation reserves before obtaining its output pointer
- Bounded scalar dispatch reestablishes a 128-byte budget; variable-length
  strings and containers use their existing reservations without duplicate checks
- Map opening writes follow map reservation, including sorted/non-string keys
- A synchronized cached capacity cutoff makes scalar and compact-close guards
  one comparison and a normally-not-taken branch; growth remains the cold path
- NumPy f64 arrays budget maximum formatted text width rather than source width
- Inline integer/escape stores use `write_unaligned` at byte-oriented cursors
- Seven pre-reservation/debug-only formatter assertions were removed/replaced;
  useful diagnostic assertions remain elsewhere
- Reservation addition and capacity doubling have checked cold-path arithmetic

The changed production code is confined to four Rust files. Tests use ordinary
valid data and invariant review, not an exploit or a crash reproduction.

## Scope limits

The capacity argument assumes successful allocations and non-overflowing
caller-side size estimates. Upstream allocation-null handling, string-size
multiplication and aggregate reservation arithmetic still need separate work.
The added checked operations fail-stop on overflow (`panic = "abort"` in release);
they do not turn such failures into Python exceptions. This is not a claim of
complete memory safety or removal of every debug assertion.

The NumPy budget and larger close headroom can increase peak reserved capacity.
Performance must be assessed with the accompanying measurements; adding real
release checks is not automatically free.

## Validation

Linux x86_64, CPython 3.12.14, Rust 1.98.1. Added 120 functional cases for nested
completion, compact/indent/newline options, inline scalar positions, dataclasses,
default callbacks, scalar siblings and NumPy float64 output.

The original baseline collected 1,637 tests: 1,631 passed, six skipped. Installing
pandas enabled two existing tests. With the new cases, collection is 1,757.

An independent read-only review checked reservation ordering, physical store
widths, cached-cutoff synchronization, guard narrowing and NumPy budgets. It
found no new issue within the successful-allocation/non-overflowing scope and
explicitly retained the limitations above.

## Reproduce

```sh
# Run from the selected patched checkout.
python3 -m venv .venv
. .venv/bin/activate
pip install maturin -r test/requirements.txt -r integration/requirements.txt pandas
maturin develop --release --locked
PYTHONMALLOC=debug python -m pytest -q test
```

Rust >=1.95 is required. For debug validation omit `--release`. For the tested
optimized feature combination add `--features 'inline_int inline_str avx512'`.
Other Python versions, free-threaded Python, non-x86 platforms and nightly-only
feature combinations remain unverified.

## Final results

- Default release: 1,753 passed, four skipped
- Debug: 1,753 passed, four skipped
- Release with `inline_int inline_str avx512`: 1,753 passed, four skipped
- New focused regression file: 120 passed
- Thread and parallel-import integration checks passed
- Rust formatting, focused Ruff and Python-3.12-targeted mypy passed
- Clippy completed with two pre-existing compatibility-cast warnings

## Performance evidence and decision

The SIMD/zero-copy paths are retained.
**These measurements do not establish zero regression.**
The shared host remained noisy even with CPU affinity and alternating versions;
a dedicated-machine benchmark is still required for a strict no-slowdown gate.

The final experiment loads the two distinct release extension binaries into
separate module objects in one isolated Python process, pins that process to
CPU 0 and alternates baseline/modified order across nine paired samples per
case. Each sample uses at least a 50 ms calibrated batch. All 14 cases have
byte-identical encoded outputs. Reported time ratios are modified / baseline;
less than 1 means faster. IQR is the middle 50% of paired ratios, not a confidence
interval. Every IQR includes 1, illustrating the uncertainty rather than proving
equivalence.

| Case | Median paired time ratio | Paired IQR |
| --- | ---: | ---: |
| small_dict | 1.046× | 0.784–1.202× |
| long_ascii | 1.118× | 0.911–1.278× |
| escaped_string | 1.007× | 0.947–1.107× |
| integers | 0.996× | 0.959–1.391× |
| floats | 1.068× | 0.928–1.248× |
| datetimes | 0.983× | 0.901–1.074× |
| uuids | 0.893× | 0.753–1.151× |
| small_objects | 1.069× | 0.922–1.160× |
| nested_arrays | 1.117× | 0.817–1.295× |
| canada | 1.076× | 0.898–1.150× |
| citm_catalog | 1.001× | 0.915–1.224× |
| twitter | 0.969× | 0.716–1.081× |
| github | 0.966× | 0.890–1.206× |
| numpy_f64 | 0.902× | 0.854–1.002× |

Integer arrays and small-object paths no longer show the original large
scalar-guard cost. Nevertheless, the long-ASCII and nested-array median ratios
are about 1.12×, and several other medians are 1.05–1.08×. Do not present this as
performance-neutral or accept those differences silently under a speed-first
requirement. Retain this as a candidate patch pending dedicated-host validation
and an explicit performance decision.

Full samples are in `writer-capacity-benchmarks.json`. Reproduce with
`script/benchmark-writer-capacity BASELINE_EXTRACTED_WHEEL MODIFIED_EXTRACTED_WHEEL
REPOSITORY OUTPUT_JSON`, optionally invoking Python through `taskset -c` with an
available Linux CPU. It requires NumPy. The benchmark loads distinct extension
paths and checks their functions and output equality before timing.
