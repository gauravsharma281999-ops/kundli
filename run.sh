#!/bin/sh
# Start the kundli site at http://127.0.0.1:8321 (access log off: nothing about requests is recorded)
cd "$(dirname "$0")" || exit 1
[ -d .venv ] || { python3 -m venv .venv && .venv/bin/pip install -r requirements.txt; }
exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port "${PORT:-8321}" --no-access-log
