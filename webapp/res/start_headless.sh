#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONUTF8=1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

if command -v python3 >/dev/null 2>&1; then
    exec python3 headless_bridge.py "$@"
elif command -v python >/dev/null 2>&1; then
    exec python headless_bridge.py "$@"
else
    echo "[ERROR] Python 3 not found. Install Python 3 from https://www.python.org/" >&2
    exit 1
fi
