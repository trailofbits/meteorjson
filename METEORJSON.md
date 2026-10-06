# meteorjson

meteorjson is a research derivative of
[ijl/orjson](https://github.com/ijl/orjson), based on upstream commit
`6737895a1a4e3e26df0569a40147893a786f9a58` (3.12.0).

The distribution, Rust package, Python package, and native extension are named
`meteorjson`. The public Python API is imported with `import meteorjson`; no
`orjson` compatibility package is included. This lets meteorjson and upstream
orjson coexist in the same Python environment, but migrating requires changing
both the dependency name and Python imports.

Upstream copyright notices and the LICENSE-APACHE, LICENSE-MIT, and
LICENSE-MPL-2.0 files are retained unchanged. Those licenses continue to govern
the source. The fork name does not certify security, and the rename itself does
not change serialization behavior.
