#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$ROOT/logs"
LOG_FILE="$LOG_DIR/health_monitor.log"

mkdir -p "$LOG_DIR"

cd "$ROOT"

if "$ROOT/venv/bin/python" cli.py --mode basic \
    >> "$LOG_FILE" 2>&1; then

    echo "$(date -Iseconds) HEALTHY" >> "$LOG_FILE"
    exit 0

else

    STATUS=$?
    echo "$(date -Iseconds) EXIT_STATUS=$STATUS" \
        >> "$LOG_FILE"
    exit "$STATUS"

fi
