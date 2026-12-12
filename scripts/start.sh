#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ ! -f backend/core/build/libgpu_on_engine.so ]]; then bash "$ROOT/scripts/build.sh"; fi
if [[ ! -d .venv ]]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
export PYTHONPATH="$ROOT"
export GPU_ON_DATA_DIR="${GPU_ON_DATA_DIR:-$ROOT/data}"
export GPU_ON_API_TOKEN="${GPU_ON_API_TOKEN:-$(python -c 'import secrets; print(secrets.token_urlsafe(32))')}"
echo "Token de esta ejecución: $GPU_ON_API_TOKEN"
echo "API: http://127.0.0.1:8000/docs"
exec uvicorn backend.main:app --host "${GPU_ON_HOST:-127.0.0.1}" --port "${GPU_ON_PORT:-8000}"
