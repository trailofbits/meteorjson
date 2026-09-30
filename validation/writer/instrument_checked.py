"""Copy an existing guarded tree; add measurement-only capacity assertions.

Never changes production source or fabricates a lost defensive patch.
"""

import shutil
import sys
from pathlib import Path

source, destination = map(Path, sys.argv[1:])
if destination.exists():
    raise SystemExit("Refusing to replace an existing validation copy")
s = (source / "src/serialize/writer/byteswriter.rs").read_text()
assert "reserve_boundary: usize" in s
assert "self.reserve(2);" in s
assert "cap.checked_mul(2)" in s
shutil.copytree(
    source,
    destination,
    ignore=shutil.ignore_patterns(
        ".git", "target*", "dist*", "wheel*", "__pycache__", ".*cache"
    ),
)
# Existing store-width assertions become hard checks even in optimized builds.
s = s.replace("debug_assert!", "assert!")
old = "unsafe fn advance_mut(&mut self, cnt: usize) {\n        self.len += cnt;"
new = """unsafe fn advance_mut(&mut self, cnt: usize) {
        assert!(self.len <= self.cap, "logical writer length exceeds capacity");
        assert!(cnt <= self.cap - self.len, "advance exceeds capacity");
        self.len += cnt;"""
assert s.count(old) == 1
s = s.replace(old, new)
old = "const fn buffer_ptr(&self) -> *mut u8 {"
assert s.count(old) == 2
s = s.replace(
    old,
    old + '\n        assert!(self.len <= self.cap, "pointer cursor exceeds capacity");',
)
old = "fn reserve(&mut self, len: usize) {"
assert s.count(old) == 1
s = s.replace(
    old,
    old
    + "\n        assert!(self.len <= self.cap);\n        assert_eq!(self.reserve_boundary, self.cap.saturating_sub(MINIMUM_RESERVE));",
)
old = "            self.grow(end_length);\n        }\n    }"
assert s.count(old) == 1
s = s.replace(
    old,
    '            self.grow(end_length);\n        }\n        assert!(self.cap - self.len > len, "reservation contract failed");\n    }',
)
old = "            self.reserve(MINIMUM_RESERVE);\n        }\n    }"
assert s.count(old) == 1
s = s.replace(
    old,
    '            self.reserve(MINIMUM_RESERVE);\n        }\n        assert!(self.cap - self.len > MINIMUM_RESERVE, "minimum reservation contract failed");\n    }',
)
(destination / "src/serialize/writer/byteswriter.rs").write_text(s)
print(destination)
