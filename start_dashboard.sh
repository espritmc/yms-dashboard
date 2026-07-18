#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STREAMLIT_BIN="$SCRIPT_DIR/.venv/bin/streamlit"

if [[ ! -x "$STREAMLIT_BIN" ]]; then
    echo "YMS virtual environment not found. Run: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt" >&2
    exit 1
fi

cd "$SCRIPT_DIR"
exec "$STREAMLIT_BIN" run app/main.py \
    --server.address 127.0.0.1 \
    --server.port 8501 \
    --browser.gatherUsageStats false
