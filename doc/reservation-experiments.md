# Reservation experiments: archived results

All three experiments independently include the guarded writer candidate and are
mutually exclusive alternatives. No alternative established a throughput win.
The guarded candidate remains the comparison baseline, with its strict
no-slowdown gate against upstream still unresolved on the noisy shared host.

| Variant | Earlier full-suite results | Time vs guarded, workload geometric mean |
| --- | --- | ---: |
| Guarded | 1,753 passed, 4 skipped | 1.000 |
| Bounded batches | 1,839 passed, 4 skipped, release/debug/inline release | 1.099 |
| Parent budgets | 1,817 passed, 4 skipped, release/debug | 1.016 |
| Size prepass | 2,025 passed, 4 skipped, release/debug; 5 Rust bound tests | 1.270 |

These are archived measurements, not fresh results for this publication.
The separate 230-case writer property suite was run against guarded only and is
not included in the experiment counts. Its combination with the three
experimental implementations has not been validated.

The measurements used Linux x86_64, CPython 3.12.14, Rust 1.98.1, matched release
settings, three fresh pinned processes, and nine randomized paired rounds per
workload. Builds automatically enabled inline_int, inline_str, and avx512 on
that host. There were 22 ordinary workloads, 60 common output/error/callback
checks, and 110 separately profiled outputs matching the guarded output hashes.
An identical guarded binary loaded twice provided an A/A control; its per-case
median ratios ranged from 0.94 to 1.23. Small differences are not established
effects. Geometric means are descriptive, not an application forecast.

Batching encoded integer lists/tuples in about 1.52–1.73 times guarded time;
prepass pure-data cases commonly took about 1.3–1.7 times guarded time.
Parent budgets was near parity without a repeatable speed advantage.

For 100,000 integers (588,891 output bytes), peak writer capacity was about
15.84 MiB guarded, 0.99 MiB batches, 15.84 MiB parent budgets, and 2.00 MiB
prepass. Growth counts were 1, 8, 1, and 0 respectively. Capacity is not resident
memory; allocator/resize API call counts do not establish actual heap moves.

These results do not prove memory safety. Allocation failure, unsupported or
concurrent mutations, inherited tuple-recursion behavior, and NumPy child-error
behavior remain outside scope. Dedicated-host confirmation is needed before a
strict performance decision.
