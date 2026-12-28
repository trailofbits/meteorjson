"""Extreme, valid NumPy datetime counts must not abort the interpreter."""

import subprocess
import sys

import pytest


@pytest.mark.parametrize("shape", ("scalar", "array"))
@pytest.mark.parametrize(
    ("unit", "magnitude"),
    (("Y", 2**63 - 1), ("W", 2**57), ("D", 2**57), ("h", 2**60), ("m", 2**62)),
)
@pytest.mark.parametrize("case", ("positive", "negative", "control"))
def test_datetime_count_survives(shape, unit, magnitude, case):
    pytest.importorskip("numpy")
    count = 1 if case == "control" else magnitude * (1 if case == "positive" else -1)
    code = f"""
import meteorjson
import numpy as np

scalar = np.datetime64({count}, {unit!r})
assert int(scalar.view(np.int64)) == {count}
value = scalar if {shape!r} == "scalar" else np.array([scalar])
try:
    result = meteorjson.dumps(value, option=meteorjson.OPT_SERIALIZE_NUMPY)
except meteorjson.JSONEncodeError:
    print("ENCODE_ERROR")
else:
    assert result
    print("SERIALIZED")
"""
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.strip() == (
        "SERIALIZED" if case == "control" else "ENCODE_ERROR"
    )
