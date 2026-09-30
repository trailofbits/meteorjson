# SPDX-License-Identifier: MPL-2.0
# Copyright ijl (2026)

import dataclasses
import json

import pytest

import orjson


@pytest.mark.parametrize("depth", [1, 2, 4, 8])
@pytest.mark.parametrize("length", [0, 1, 16, 255, 1024, 4096])
@pytest.mark.parametrize(
    "option",
    [
        0,
        orjson.OPT_INDENT_2,
        orjson.OPT_APPEND_NEWLINE,
        orjson.OPT_INDENT_2 | orjson.OPT_APPEND_NEWLINE,
    ],
)
def test_nested_container_completion(depth, length, option):
    value: object = {"text": "é" * length, "flags": [True, None, False]}
    for level in range(depth):
        value = [value] if level % 2 else {"value": value}
    indent = 2 if option & orjson.OPT_INDENT_2 else None
    expected = json.dumps(
        value,
        ensure_ascii=False,
        indent=indent,
        separators=(",", ":") if indent is None else None,
    ).encode()
    if option & orjson.OPT_APPEND_NEWLINE:
        expected += b"\n"
    assert orjson.dumps(value, option=option) == expected


@pytest.mark.parametrize("prefix", range(16))
def test_inline_values_at_byte_offsets(prefix):
    value = ["x" * prefix, True, None, False, '\n\t"\\']
    expected = json.dumps(value, separators=(",", ":")).encode()
    assert orjson.dumps(value) == expected


@dataclasses.dataclass
class Record:
    name: str
    values: list


@pytest.mark.parametrize("option", [0, orjson.OPT_INDENT_2, orjson.OPT_SORT_KEYS])
def test_nested_dataclass_completion(option):
    value = Record("record", [Record("child", [1, 2, 3])])
    expected = orjson.dumps(dataclasses.asdict(value), option=option)
    assert orjson.dumps(value, option=option) == expected


@pytest.mark.parametrize("option", [0, orjson.OPT_INDENT_2])
def test_variable_children_followed_by_scalar_siblings(option):
    value = [{"text": "a" * 4096}, *range(100), 1.25, False, None]
    encoded = orjson.dumps(value, option=option)
    assert json.loads(encoded) == value


def test_default_callback_container_completion():
    class Custom:
        pass

    expected = [{"items": [[1, 2, 3], {"text": "hello"}]}, 42]
    assert orjson.dumps([Custom(), 42], default=lambda _: expected[0]) == orjson.dumps(
        expected
    )


@pytest.mark.parametrize("option", [0, orjson.OPT_INDENT_2])
def test_numpy_float64_output(option):
    numpy = pytest.importorskip("numpy")
    values = [[1.25, -2.5, 0.0], [float("inf"), float("nan"), 3.75]]
    array = numpy.array(values, dtype=numpy.float64)
    assert orjson.dumps(
        array, option=option | orjson.OPT_SERIALIZE_NUMPY
    ) == orjson.dumps(values, option=option)
