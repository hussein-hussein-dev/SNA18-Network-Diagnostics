#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"

sudo -v

if ! systemctl is-active --quiet apache2; then
    echo "Apache must be healthy before the experiment."
    exit 1
fi

restore() {
    sudo systemctl start apache2
}

trap restore EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "===== CONTROLLED HTTP FAILURE ====="

sudo systemctl stop apache2

START=$(date +%s%N)

echo "===== MANUAL DIAGNOSTIC COMMANDS ====="

ping -c 3 -W 2 192.168.50.10 || true

curl -I --max-time 5 \
    http://192.168.50.10 || true

ss -tuln | grep ':80 ' || true

systemctl is-active apache2 || true

END=$(date +%s%N)

echo "===== AUTOMATED DIAGNOSTICS ====="

set +e

venv/bin/python cli.py --mode full \
    > manual_comparison_automated.json

AUTO_EXIT=$?

set -e

restore

trap - EXIT INT TERM

echo "===== RESTORATION CHECK ====="

systemctl is-active apache2

curl -I --max-time 5 http://192.168.50.10

venv/bin/python - "$START" "$END" "$AUTO_EXIT" <<'PY'
import json
import sys
from pathlib import Path

start, end, exit_code = map(int, sys.argv[1:])

auto = json.loads(
    Path("manual_comparison_automated.json").read_text()
)

result = {
    "scenario": "Controlled Apache service interruption",
    "manual_baseline": {
        "command_count": 4,
        "execution_seconds": round(
            (end-start)/1_000_000_000, 3
        ),
        "method": "Predefined administrator commands"
    },
    "automated_method": {
        "duration_seconds": auto.get("duration"),
        "status": auto.get("status"),
        "exit_code": exit_code,
        "issues": auto.get("issues", [])
    },
    "limitations": [
        "Single controlled trial",
        "Manual commands selected in advance",
        "Not a blinded human administrator study",
        "Human reasoning time is not measured",
        "Manual and automated diagnostic scopes differ"
    ]
}

Path(
    "documentation/manual_fault_comparison.json"
).write_text(json.dumps(result, indent=4))

print(json.dumps(result, indent=2))
PY

echo "===== COMPARISON COMPLETE ====="
