# meteorjson

> [!CAUTION]
> This is a temporary fork to help during the migration.
> Trail of Bits commits to a six-months maintance window, stopping May 31st 2027.

`meteorjson` is a drop-in fork of [orjson](https://github.com/ijl/orjson) and keeps an `orjson` 3.13.0 API stability guarantee.

This is a fast and correct JSON library for Python.

`meteorjson` supports CPython from 3.10 and up to 3.15.

Releases follow semantic versioning and serializing a new object type without an opt-in flag is considered a breaking change.

`meteorjson` contains source code licensed under the Mozilla Public License 2.0, Apache 2.0, and MIT licenses.

There is a [CHANGELOG](https://github.com/trailofbits/meteorjson/blob/main/CHANGELOG.md) available in the repository.

1. [Usage](https://github.com/trailofbits/meteorjson?tab=readme-ov-file#usage)
    1. [Install](https://github.com/trailofbits/meteorjson?tab=readme-ov-file#install)
    2. [Migrating from `orjson`](https://github.com/trailofbits/meteorjson?tab=readme-ov-file#migrating)
    3. [Quickstart](https://github.com/trailofbits/meteorjson?tab=readme-ov-file#quickstart)
2. [License](https://github.com/trailofbits/meteorjson?tab=readme-ov-file#license)

## Usage

### Install

The package name for this fork is `meteorjson`.

```sh
uv add meteorjson
```

With pip, run `python -m pip install meteorjson`.

In `requirements.in` or `requirements.txt` format, specify:

```txt
meteorjson >= 3.12,<4
```

In `pyproject.toml` format, specify:

```toml
[project]
dependencies = ["meteorjson>=3.12,<4"]
```

### Migrating from `orjson`

`meteorjson` is a drop-in replacement of `orjson`, so the migration should be easy.

1. Remove the dependency from `orjson` to `meteorjson` in your dependency file.
2. Replace all imports of `orjson` to `meteorjson`.

Install the compatibility extra to make existing `orjson` imports use
`meteorjson`, including imports inside your dependencies.

```sh
uv add 'meteorjson[orjson]'
```

With pip, run `python -m pip install "meteorjson[orjson]"`.

To keep uv from installing upstream `orjson` through dependencies, add this to
your application's root `pyproject.toml` and run `uv sync`.

```toml
[tool.uv]
exclude-dependencies = ["orjson"]
```

### Quickstart

This is an example of serializing, with options specified, and deserializing:

```python
>>> import meteorjson, datetime, numpy
>>> data = {
    "type": "job",
    "created_at": datetime.datetime(1970, 1, 1),
    "status": "🆗",
    "payload": numpy.array([[1, 2], [3, 4]]),
}
>>> meteorjson.dumps(data, option=meteorjson.OPT_NAIVE_UTC | meteorjson.OPT_SERIALIZE_NUMPY)
b'{"type":"job","created_at":"1970-01-01T00:00:00+00:00","status":"\xf0\x9f\x86\x97","payload":[[1,2],[3,4]]}'
>>> meteorjson.loads(_)
{'type': 'job', 'created_at': '1970-01-01T00:00:00+00:00', 'status': '🆗', 'payload': [[1, 2], [3, 4]]}
```

## License

Upstream orjson was written by ijl <<ijl@mailbox.org>>, copyright 2018 - 2026, with
some source files available under the Mozilla Public License 2.0 and some
available under your choice of the Apache 2 license or MIT license.

Later changes are made by Alexis Challande from Trail of Bits <opensource@trailofbits.com>
