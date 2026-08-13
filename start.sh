#!/usr/bin/env bash
# stickto launcher
set -euo pipefail
cd "$(dirname "$0")"

# Ensure PyQt6 is available
if ! python3 -c "import PyQt6" 2>/dev/null; then
    echo "Installing PyQt6..."
    pip install PyQt6
fi

exec python3 stickto.py "$@"
