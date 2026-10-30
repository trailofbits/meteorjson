# SPDX-License-Identifier: MPL-2.0
# Copyright ijl (2020-2025)

import os
import subprocess
import sys

import meteorjson

from .util import needs_data, read_fixture_obj


def test_sorted_dict_callback_deletes_value():
    script = """\
import meteorjson
items = {'a': object(), 'b': int('12345678901234567890')}
def default(_):
    items.pop('b')
    return None
assert meteorjson.dumps(
    items, default=default, option=meteorjson.OPT_SORT_KEYS
) == b'{"a":null,"b":12345678901234567890}'
"""
    result = subprocess.run(
        [sys.executable, "-c", script],
        env={**os.environ, "PYTHONMALLOC": "debug"},
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


@needs_data
class TestDictSortKeys:
    # citm_catalog is already sorted
    def test_twitter_sorted(self):
        """
        twitter.json sorted
        """
        obj = read_fixture_obj("twitter.json.xz")
        assert list(obj.keys()) != sorted(list(obj.keys()))
        serialized = meteorjson.dumps(obj, option=meteorjson.OPT_SORT_KEYS)
        val = meteorjson.loads(serialized)
        assert list(val.keys()) == sorted(list(val.keys()))

    def test_canada_sorted(self):
        """
        canada.json sorted
        """
        obj = read_fixture_obj("canada.json.xz")
        assert list(obj.keys()) != sorted(list(obj.keys()))
        serialized = meteorjson.dumps(obj, option=meteorjson.OPT_SORT_KEYS)
        val = meteorjson.loads(serialized)
        assert list(val.keys()) == sorted(list(val.keys()))

    def test_github_sorted(self):
        """
        github.json sorted
        """
        obj = read_fixture_obj("github.json.xz")
        for each in obj:
            assert list(each.keys()) != sorted(list(each.keys()))
        serialized = meteorjson.dumps(obj, option=meteorjson.OPT_SORT_KEYS)
        val = meteorjson.loads(serialized)
        for each in val:
            assert list(each.keys()) == sorted(list(each.keys()))

    def test_utf8_sorted(self):
        """
        UTF-8 sorted
        """
        obj = {"a": 1, "ä": 2, "A": 3}
        assert list(obj.keys()) != sorted(list(obj.keys()))
        serialized = meteorjson.dumps(obj, option=meteorjson.OPT_SORT_KEYS)
        val = meteorjson.loads(serialized)
        assert list(val.keys()) == sorted(list(val.keys()))
