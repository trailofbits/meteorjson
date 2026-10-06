#!/usr/bin/env bash

set -eou pipefail

export PIP_DISABLE_PIP_VERSION_CHECK=1

mkdir -p .cargo && cp ci/config.toml .cargo/config.toml

curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- --default-toolchain "${RUST_TOOLCHAIN}" --target "${TARGET}" --profile minimal --component rust-src -y

source $HOME/.cargo/env

cargo fetch --target "${TARGET}" &

uv pip install --python "${PYTHON}" maturin -r test/requirements.txt

${PYTHON} -m maturin build \
  --release \
  --strip \
  --features="${METEORJSON_FEATURES}" \
  --interpreter="${PYTHON}" \
  --target="${TARGET}"

uv pip install --python "${PYTHON}" target/wheels/meteorjson-*

PYTHONMALLOC="debug" ${PYTHON} -m pytest -vv test

PYTHONMALLOC="debug" ./integration/run thread
PYTHONMALLOC="debug" ./integration/run init
