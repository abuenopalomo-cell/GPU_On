#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
command -v cmake >/dev/null || { echo "Falta cmake"; exit 1; }
command -v c++ >/dev/null || { echo "Falta compilador C++"; exit 1; }
cmake -S "$ROOT/backend/core" -B "$ROOT/backend/core/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$ROOT/backend/core/build" --config Release -j"$(nproc)"
echo "Motor compilado: $ROOT/backend/core/build/libgpu_on_engine.so"
