"""Run one specified patched build with bounded CPU, memory, and wall time."""

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("module_directory", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parent
module_dir = args.module_directory.resolve()
extensions = list((module_dir / "metorjson").glob("*.so"))
if len(extensions) != 1:
    raise SystemExit("Expected one explicitly selected patched extension")


def limits():
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


env = dict(
    os.environ,
    PYTHONPATH=str(module_dir),
    PYTHONMALLOC="debug",
    OPENBLAS_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
)
command = [
    sys.executable,
    "-m",
    "pytest",
    "-q",
    "-x",
    "--tb=no",
    str(root.parents[1] / "test" / "test_writer_properties.py"),
]
started = time.monotonic()
try:
    result = subprocess.run(
        command,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        preexec_fn=limits,
        check=False,
    )
    report = {
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "elapsed_seconds": time.monotonic() - started,
    }
except subprocess.TimeoutExpired:
    report = {"returncode": "timeout", "elapsed_seconds": time.monotonic() - started}
report.update(
    extension_sha256=hashlib.sha256(extensions[0].read_bytes()).hexdigest(),
    extension=str(extensions[0]),
    seeds=[1729, 20260930, 8675309, 314159],
    randomized_documents=3000,
    max_depth=4,
    max_children=5,
    max_string_characters=12000,
    memory_limit_bytes=2 * 1024**3,
    cpu_limit_seconds=90,
    wall_limit_seconds=120,
)
args.output.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
raise SystemExit(0 if report["returncode"] == 0 else 1)
