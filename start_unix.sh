#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
if [ ! -x ".venv/bin/python" ]; then
  echo "Virtual environment not found. Run the Quick Start installation commands first." >&2
  exit 1
fi
.venv/bin/python scripts/diagnose_paths.py
exec .venv/bin/python app.py
