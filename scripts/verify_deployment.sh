#!/usr/bin/env bash

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

PASSED=0
FAILED=0

check() {
    local label="$1"
    shift

    if "$@" >/dev/null 2>&1; then
        printf '[PASS] %s\n' "$label"
        PASSED=$((PASSED + 1))
    else
        printf '[FAIL] %s\n' "$label"
        FAILED=$((FAILED + 1))
    fi
}

echo "===== SNA18 DEPLOYMENT VERIFICATION ====="
echo "Date: $(date -Iseconds)"
echo "Host: $(hostname)"

echo
echo "===== SYSTEM DEPENDENCIES ====="

TOOLS=(
    ip ss ping traceroute tracepath
    dig nslookup tcpdump ethtool arp
    nmap curl mtr lsof
    python3 crontab systemctl
)

for tool in "${TOOLS[@]}"; do
    check "Command: $tool" command -v "$tool"
done

echo
echo "===== PROJECT FILES ====="

FILES=(
    app.py
    auth.py
    cli.py
    diagnostics.py
    advanced_diagnostics.py
    extended_diagnostics.py
    diagnostic_engine.py
    test_selector.py
    config.json
    requirements.txt
    templates/index.html
    install.sh
    uninstall.sh
    provision.sh
    capture_packets.sh
    scripts/system_audit.sh
    scripts/health_monitor.sh
    scripts/schedule_monitor.sh
)

for file in "${FILES[@]}"; do
    check "File: $file" test -s "$file"
done

echo
echo "===== PYTHON ENVIRONMENT ====="

check "Virtual environment" test -x venv/bin/python

check "Python dependency consistency" \
    venv/bin/python -m pip check

check "Python imports" \
    venv/bin/python -c \
    "import flask, requests, dns.resolver, sqlite3"

check "JSON configuration" \
    venv/bin/python -m json.tool config.json

echo
echo "===== SHELL SCRIPT VALIDATION ====="

for script in install.sh uninstall.sh provision.sh \
    capture_packets.sh scripts/*.sh; do

    check "Syntax: $script" bash -n "$script"
    check "Executable: $script" test -x "$script"

done

echo
echo "===== DATABASE VALIDATION ====="

check "SQLite database exists" test -s sna18.db

check "SQLite integrity" venv/bin/python -c \
'import sqlite3; db=sqlite3.connect("file:sna18.db?mode=ro", uri=True); assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"'

echo
echo "===== INFRASTRUCTURE VALIDATION ====="

check "Apache service" systemctl is-active --quiet apache2

check "WEB connectivity" \
    ping -c 1 -W 2 192.168.50.10

check "DNS connectivity" \
    ping -c 1 -W 2 192.168.50.20

check "SSH connectivity" \
    ping -c 1 -W 2 192.168.50.30

check "HTTP service" \
    curl -fsS --max-time 5 http://192.168.50.10

check "DNS resolution" bash -c \
    'dig @192.168.50.20 web.sna.test +short +time=2 +tries=1 | grep -Fxq 192.168.50.10'

check "SSH port" \
    nc -z -w 3 192.168.50.30 22

echo
echo "===== FINAL SUMMARY ====="
echo "PASSED: $PASSED"
echo "FAILED: $FAILED"
echo "TOTAL: $((PASSED + FAILED))"

if [[ "$FAILED" -eq 0 ]]; then
    echo "DEPLOYMENT VERIFICATION: PASSED"
    exit 0
else
    echo "DEPLOYMENT VERIFICATION: FAILED"
    exit 1
fi
