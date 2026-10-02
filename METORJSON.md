# metorjson: guarded writer candidate

This is a research derivative of [ijl/orjson](https://github.com/ijl/orjson),
based on upstream commit `6737895a1a4e3e26df0569a40147893a786f9a58` (3.12.0).
The distribution, Rust package, Python package, and native extension are named
`metorjson`; this intentionally replaces upstream's `orjson` import. The README
identifies this fork, and upstream
copyright notices and LICENSE-APACHE, LICENSE-MIT, and LICENSE-MPL-2.0 files are
retained unchanged. Those licenses continue to govern the source; the repository
name does not certify security. See [RELEASING.md](RELEASING.md) for publishing.

## Guarded changes

The source preserves direct Python bytes output, SIMD string encoding, and the
existing numeric routines. It reserves capacity before compact container
closers and final newline/NUL writes, restores bounded-scalar headroom, keeps a
cached capacity cutoff synchronized with growth, budgets NumPy float64 text
width, uses unaligned stores at byte cursors, and checks reservation addition and
capacity doubling. Production changes are the recovered guarded patch without
further tuning.

## Validation status

Earlier full-suite runs passed 1,753 tests with 4 skipped in default release,
debug, and explicit inline-feature release builds. The independent normal-input
property suite separately passed 230 cases each on unchanged guarded release,
checked optimized release, and checked development builds. Each property run
covered 3,000 seeded document checks, 165 NumPy cases, and 45 other cases.
These counts describe separate historical runs; they are not a claim that the
combined full suite was rerun during publication.

The property suite is stored once at `test/test_writer_properties.py`.
[Validation instructions](validation/writer/README.md) describe its bounded
runner and checked-copy instrumentation. The 230-case suite was not validated
with the three experimental alternatives.

The strict no-slowdown gate remains unresolved on the noisy shared host.
No experiment established a speed win. See the
[archived comparison](doc/reservation-experiments.md) and the
[guarded design note](doc/writer-capacity-fix.md).

This remains a candidate repair, not a claim of complete memory safety.
Successful allocations and valid upstream object/FFI contracts are assumed.
Caller-side size arithmetic, allocation-failure handling, unsupported/concurrent
mutations, other platforms, and other Python configurations need separate work.
The checked runs did not use ASan, MSan, or Miri and do not instrument every raw
numeric or SIMD store independently.
