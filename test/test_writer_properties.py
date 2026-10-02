"""Bounded, seeded tests of the guarded writer using ordinary valid inputs."""

import dataclasses
import datetime
import json
import random
import uuid

import pytest

import metorjson

SEEDS = (1729, 20260930, 8675309, 314159)
OPTIONS = (
    0,
    metorjson.OPT_INDENT_2,
    metorjson.OPT_SORT_KEYS,
    metorjson.OPT_APPEND_NEWLINE,
    metorjson.OPT_INDENT_2 | metorjson.OPT_SORT_KEYS | metorjson.OPT_APPEND_NEWLINE,
)
ALPHABET = ("a", "Z", " ", "é", "中", "🙂", "\n", "\r", "\t", '"', "\\", "\x00")


def scalar(rng):
    kind = rng.randrange(5)
    if kind == 0:
        return rng.choice((None, True, False))
    if kind == 1:
        return rng.randint(-(2**52), 2**52)
    if kind == 2:
        return rng.uniform(-1e12, 1e12)
    length = rng.choice((0, 1, 7, 41, 137, 911, 3500, 12000))
    return "".join(rng.choices(ALPHABET, k=length))


def value(rng, depth=0):
    if depth == 4 or rng.random() < 0.55:
        return scalar(rng)
    size = rng.randrange(6)
    if rng.random() < 0.5:
        return [value(rng, depth + 1) for _ in range(size)]
    return {f"{idx}é": value(rng, depth + 1) for idx in range(size)}


def check(document, option):
    encoded = metorjson.dumps(document, option=option)
    # CPython json is an independent semantic oracle, not a float-text oracle.
    expected = json.loads(json.dumps(document, ensure_ascii=False))
    assert json.loads(encoded) == expected
    assert metorjson.loads(encoded) == expected
    assert encoded.endswith(b"\n") == bool(option & metorjson.OPT_APPEND_NEWLINE)
    assert metorjson.dumps(metorjson.loads(encoded), option=option) == encoded


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("option", OPTIONS)
def test_seeded_mixed_documents(seed, option):
    rng = random.Random(seed)
    for _ in range(150):
        check(value(rng), option)


@pytest.mark.parametrize("option", OPTIONS)
@pytest.mark.parametrize("size", (0, 1, 19, 350, 2400))
def test_ordinary_container_growth(size, option):
    check(
        {
            "records": [
                {
                    "id": i,
                    "name": "é🙂\\\n",
                    "active": bool(i % 2),
                    "optional": None,
                    "score": i / 4,
                }
                for i in range(size)
            ]
        },
        option,
    )


@pytest.mark.parametrize("option", OPTIONS)
def test_tuple_and_shared_children(option):
    shared = {"text": "ordinary unicode 中🙂" * 350, "flags": [True, False, None]}
    check((shared, (shared, 123, 4.25), []), option)


@dataclasses.dataclass
class Record:
    label: str
    children: list


@pytest.mark.parametrize("option", OPTIONS)
def test_supported_scalar_and_dataclass_paths(option):
    record = Record("é🙂", [Record("child", [1, None, True]), 4.25])
    assert json.loads(metorjson.dumps(record, option=option)) == dataclasses.asdict(
        record
    )
    document = [
        datetime.date(2026, 9, 30),
        datetime.time(12, 34, 56),
        datetime.datetime(2026, 9, 30, 12, 34, 56),
        uuid.UUID("12345678-1234-5678-1234-567812345678"),
    ]
    expected = [
        item.isoformat() if hasattr(item, "isoformat") else str(item)
        for item in document
    ]
    assert metorjson.dumps(document, option=option) == metorjson.dumps(
        expected, option=option
    )


@pytest.mark.parametrize("option", OPTIONS)
def test_default_callback_order_and_nested_results(option):
    events = []

    class Custom:
        def __init__(self, number):
            self.number = number

    def default(item):
        events.append(item.number)
        return {"number": item.number, "text": "é🙂\\\n" * 1200}

    document = [Custom(1), {"inside": [Custom(2), Custom(3)]}, 42]
    result = json.loads(metorjson.dumps(document, option=option, default=default))
    assert events == [1, 2, 3]
    assert result[0]["number"] == 1
    assert [item["number"] for item in result[1]["inside"]] == [2, 3]
    assert result[2] == 42


@pytest.mark.parametrize("option", OPTIONS)
def test_default_error_then_success(option):
    events = []

    class Custom:
        pass

    def default(_):
        events.append("called")
        raise ValueError("ordinary callback error")

    with pytest.raises(metorjson.JSONEncodeError) as error:
        metorjson.dumps(
            ["normal text" * 1100, Custom()], default=default, option=option
        )
    assert isinstance(error.value.__cause__, ValueError)
    assert events == ["called"]
    check({"next": [True, None, "é🙂"]}, option)


@pytest.mark.parametrize("option", OPTIONS)
@pytest.mark.parametrize(
    "dtype",
    (
        "int8",
        "int16",
        "int32",
        "int64",
        "uint8",
        "uint16",
        "uint32",
        "uint64",
        "float32",
        "float64",
        "bool",
    ),
)
@pytest.mark.parametrize("shape", ((19,), (12, 17), (3, 7, 13)))
def test_numpy_supported_contiguous_arrays(dtype, shape, option):
    numpy = pytest.importorskip("numpy")
    count = 1
    for dimension in shape:
        count *= dimension
    data = numpy.arange(count, dtype=numpy.int64) % 97
    if dtype.startswith("float"):
        data = data / 4
    array = data.astype(dtype).reshape(shape)
    assert metorjson.dumps(
        array, option=option | metorjson.OPT_SERIALIZE_NUMPY
    ) == metorjson.dumps(array.tolist(), option=option)
    assert metorjson.dumps(
        array.flat[0], option=option | metorjson.OPT_SERIALIZE_NUMPY
    ) == metorjson.dumps(array.flat[0].item(), option=option)
