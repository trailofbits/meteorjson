#!/usr/bin/env bash

set -eou pipefail

export PIP_DISABLE_PIP_VERSION_CHECK=1

mkdir -p .cargo && cp ci/config.toml .cargo/config.toml

curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- --default-toolchain "${RUST_TOOLCHAIN}" --target "${TARGET}" --profile minimal --component rust-src -y

source $HOME/.cargo/env

curl --proto '=https' --tlsv1.2 -LsSf https://astral.sh/uv/0.12.23/install.sh | sh
export PATH="${HOME}/.local/bin:${PATH}"

cargo fetch --target "${TARGET}" &

uv pip install --python "${PYTHON}" maturin auditwheel -r test/requirements.txt

${PYTHON} -m maturin build \
  --release \
  --strip \
  --features="${METORJSON_FEATURES}" \
  --compatibility="${METORJSON_COMPATIBILITY}" \
  --interpreter="${PYTHON}" \
  --target="${TARGET}"

${PYTHON} -m auditwheel repair --plat "${METORJSON_TAG}" --only-plat target/wheels/metorjson-*
rm -r target/wheels/*
mv wheelhouse/* target/wheels

if [[ "${METORJSON_TAG}" != *"manylinux_2_39"* ]]; then
  uv pip install --python "${PYTHON}" target/wheels/metorjson-*
  PYTHONMALLOC="debug" ${PYTHON} -m pytest -vv test
fi
