#!/usr/bin/env bash
set -euo pipefail
if [[ "$(id -u)" -eq 0 ]]; then
  APT=(apt-get)
elif command -v sudo >/dev/null 2>&1; then
  APT=(sudo apt-get)
else
  echo "Ejecuta como root o instala sudo para continuar." >&2
  exit 1
fi
"${APT[@]}" update
"${APT[@]}" install -y build-essential cmake python3 python3-venv python3-pip git
echo "Dependencias instaladas. Ejecuta bash scripts/build.sh y bash scripts/start.sh desde el proyecto."
