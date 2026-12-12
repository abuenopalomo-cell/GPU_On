#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update
sudo apt-get install -y build-essential cmake python3 python3-venv python3-pip git
echo "Dependencias instaladas. Ejecuta ./scripts/start.sh desde el proyecto."
