#!/usr/bin/env bash

set -euo pipefail

: "${ARCH:?ARCH must be set}"
: "${COMPATIBILITY:?COMPATIBILITY must be set}"
: "${FEATURES:?FEATURES must be set}"
: "${INTERPRETER:?INTERPRETER must be set}"
: "${RUST_TOOLCHAIN:?RUST_TOOLCHAIN must be set}"

export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-/tmp/metorjson}"
export TARGET="${ARCH}-unknown-linux-gnu"
export VENV="${VENV:-.venv}"

if [[ "${INTERPRETER}" == *t ]]; then
  python_package="${INTERPRETER%t}-freethreading"
else
  python_package="${INTERPRETER}"
fi

rm -f /etc/yum.repos.d/fedora-cisco-openh264.repo || true
echo 'max_parallel_downloads=10' >> /etc/dnf/dnf.conf
echo 'timeout=1' >> /etc/dnf/dnf.conf

dnf install --setopt=install_weak_deps=false -y rustup clang lld "${python_package}"

rustup-init \
  --default-toolchain "${RUST_TOOLCHAIN}-${TARGET}" \
  --profile minimal \
  --component rust-src \
  -y
source "${HOME}/.cargo/env"

mkdir -p .cargo dist
cp ci/config.toml .cargo/config.toml

cargo fetch --target="${TARGET}" &
cargo_fetch_pid=$!

rm -rf "${VENV}"
uv venv --python "${INTERPRETER}" "${VENV}"
source "${VENV}/bin/activate"
uv pip install --upgrade "maturin>=1.10,<2" -r test/requirements.txt -r integration/requirements.txt

wait "${cargo_fetch_pid}"

maturin build \
  --release \
  --strip \
  --features="${FEATURES}" \
  --compatibility="${COMPATIBILITY}" \
  --interpreter="${INTERPRETER}" \
  --target="${TARGET}"

uv pip install "${CARGO_TARGET_DIR}"/wheels/metorjson*.whl
cp "${CARGO_TARGET_DIR}"/wheels/metorjson*.whl dist/
