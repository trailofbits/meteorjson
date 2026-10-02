# SPDX-License-Identifier: MPL-2.0
# Copyright ijl (2025)

import metorjson


def test_issue565():
    assert (
        metorjson.dumps("\n\r\u000b\f\u001c\u001d\u001e")
        == b'"\\n\\r\\u000b\\f\\u001c\\u001d\\u001e"'
    )


def test_0x00():
    assert metorjson.dumps("\u0000") == b'"\\u0000"'


def test_0x01():
    assert metorjson.dumps("\u0001") == b'"\\u0001"'


def test_0x02():
    assert metorjson.dumps("\u0002") == b'"\\u0002"'


def test_0x03():
    assert metorjson.dumps("\u0003") == b'"\\u0003"'


def test_0x04():
    assert metorjson.dumps("\u0004") == b'"\\u0004"'


def test_0x05():
    assert metorjson.dumps("\u0005") == b'"\\u0005"'


def test_0x06():
    assert metorjson.dumps("\u0006") == b'"\\u0006"'


def test_0x07():
    assert metorjson.dumps("\u0007") == b'"\\u0007"'


def test_0x08():
    assert metorjson.dumps("\u0008") == b'"\\b"'


def test_0x09():
    assert metorjson.dumps("\u0009") == b'"\\t"'


def test_0x0a():
    assert metorjson.dumps("\u000a") == b'"\\n"'


def test_0x0b():
    assert metorjson.dumps("\u000b") == b'"\\u000b"'


def test_0x0c():
    assert metorjson.dumps("\u000c") == b'"\\f"'


def test_0x0d():
    assert metorjson.dumps("\u000d") == b'"\\r"'


def test_0x0e():
    assert metorjson.dumps("\u000e") == b'"\\u000e"'


def test_0x0f():
    assert metorjson.dumps("\u000f") == b'"\\u000f"'


def test_0x10():
    assert metorjson.dumps("\u0010") == b'"\\u0010"'


def test_0x11():
    assert metorjson.dumps("\u0011") == b'"\\u0011"'


def test_0x12():
    assert metorjson.dumps("\u0012") == b'"\\u0012"'


def test_0x13():
    assert metorjson.dumps("\u0013") == b'"\\u0013"'


def test_0x14():
    assert metorjson.dumps("\u0014") == b'"\\u0014"'


def test_0x15():
    assert metorjson.dumps("\u0015") == b'"\\u0015"'


def test_0x16():
    assert metorjson.dumps("\u0016") == b'"\\u0016"'


def test_0x17():
    assert metorjson.dumps("\u0017") == b'"\\u0017"'


def test_0x18():
    assert metorjson.dumps("\u0018") == b'"\\u0018"'


def test_0x19():
    assert metorjson.dumps("\u0019") == b'"\\u0019"'


def test_0x1a():
    assert metorjson.dumps("\u001a") == b'"\\u001a"'


def test_backslash():
    assert metorjson.dumps("\\") == b'"\\\\"'


def test_quote():
    assert metorjson.dumps('"') == b'"\\""'
