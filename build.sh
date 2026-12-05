#!/usr/bin/env bash
# One-command Sigilbound prologue build.
# Requires the arm-none-eabi GCC toolchain, libpng, and Python 3.
# On Ubuntu: sudo apt install build-essential gcc-arm-none-eabi libnewlib-arm-none-eabi libpng-dev python3
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT/engine"
make -j"$(nproc)"
mkdir -p "$ROOT/release"
cp -f "$ROOT/engine/sigilbound.gba" "$ROOT/release/sigilbound-prologue.gba"
ls -lh "$ROOT/release/sigilbound-prologue.gba"
