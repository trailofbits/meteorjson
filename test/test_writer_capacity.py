# SPDX-License-Identifier: MPL-2.0
# Copyright ijl (2026)

import dataclasses
import json

import pytest

import metorjson


@pytest.mark.parametrize("depth", [1, 2, 4, 8])
@pytest.mark.parametrize("length", [0, 1, 16, 255, 1024, 4096])
@pytest.mark.parametrize(
    "option",
    [
        0,
        metorjson.OPT_INDENT_2,
        metorjson.OPT_APPEND_NEWLINE,
        metorjson.OPT_INDENT_2 | metorjson.OPT_APPEND_NEWLINE,
    ],
)
def test_nested_container_completion(depth, length, option):
    value: object = {"text": "é" * length, "flags": [True, None, False]}
    for level in range(depth):
        value = [value] if level % 2 else {"value": value}
    indent = 2 if option & metorjson.OPT_INDENT_2 else None
    expected = json.dumps(
        value,
        ensure_ascii=False,
        indent=indent,
        separators=(",", ":") if indent is None else None,
    ).encode()
    if option & metorjson.OPT_APPEND_NEWLINE:
        expected += b"\n"
    assert metorjson.dumps(value, option=option) == expected


@pytest.mark.parametrize("prefix", range(16))
def test_inline_values_at_byte_offsets(prefix):
    value = ["x" * prefix, True, None, False, '\n\t"\\']
    expected = json.dumps(value, separators=(",", ":")).encode()
    assert metorjson.dumps(value) == expected


@dataclasses.dataclass
class Record:
    name: str
    values: list


@pytest.mark.parametrize("option", [0, metorjson.OPT_INDENT_2, metorjson.OPT_SORT_KEYS])
def test_nested_dataclass_completion(option):
    value = Record("record", [Record("child", [1, 2, 3])])
    expected = metorjson.dumps(dataclasses.asdict(value), option=option)
    assert metorjson.dumps(value, option=option) == expected


@pytest.mark.parametrize("option", [0, metorjson.OPT_INDENT_2])
def test_variable_children_followed_by_scalar_siblings(option):
    value = [{"text": "a" * 4096}, *range(100), 1.25, False, None]
    encoded = metorjson.dumps(value, option=option)
    assert json.loads(encoded) == value


def test_default_callback_container_completion():
    class Custom:
        pass

    expected = [{"items": [[1, 2, 3], {"text": "hello"}]}, 42]
    assert metorjson.dumps(
        [Custom(), 42], default=lambda _: expected[0]
    ) == metorjson.dumps(expected)


@pytest.mark.parametrize("option", [0, metorjson.OPT_INDENT_2])
def test_numpy_float64_output(option):
    numpy = pytest.importorskip("numpy")
    values = [[1.25, -2.5, 0.0], [float("inf"), float("nan"), 3.75]]
    array = numpy.array(values, dtype=numpy.float64)
    assert metorjson.dumps(
        array, option=option | metorjson.OPT_SERIALIZE_NUMPY
    ) == metorjson.dumps(values, option=option)
