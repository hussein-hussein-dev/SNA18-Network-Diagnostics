#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$ROOT/logs"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
REPORT="$LOG_DIR/system_audit_$TIMESTAMP.log"
TARGET="${1:-$(whoami)}"

mkdir -p "$LOG_DIR"

if [[ ! "$TARGET" =~ ^[a-zA-Z_][a-zA-Z0-9_-]*$ ]]; then
    echo "Invalid username"
    exit 1
fi

if ! id "$TARGET" >/dev/null 2>&1; then
    echo "User does not exist"
    exit 2
fi

TEMP_FILE="$(mktemp)"

cleanup() {
    rm -f -- "$TEMP_FILE"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

log() {
    printf '[%s] %s\n' "$(date -Iseconds)" "$*"
}

section() {
    printf '\n========== %s ==========\n' "$1"
}

SERVICES=(apache2 named ssh)

{
    section "SYSTEM INFORMATION"
    hostname
    uname -a
    uptime

    section "USER AND GROUP INFORMATION"
    id "$TARGET"
    getent passwd "$TARGET"
    groups "$TARGET"

    section "FILE ACCESS CONTROL"
    stat -c '%A %U %G %n' "$ROOT"
    stat -c '%A %U %G %n' "$ROOT/config.json"

    section "MEMORY AND STORAGE"
    free -h
    df -h "$ROOT"

    section "TOP PROCESSES"
    ps -eo pid,user,comm,%cpu,%mem \
        --sort=-%cpu | sed -n '1,11p'

    section "SERVICE STATUS"

    for service in "${SERVICES[@]}"; do
        if systemctl is-active --quiet "$service"; then
            log "$service ACTIVE"
        else
            log "$service INACTIVE OR NOT INSTALLED"
        fi
    done

    section "NETWORK INTERFACES"
    ip -br address

    section "ROUTING TABLE"
    ip route

    section "LISTENING PORTS"
    ss -tuln

    section "NETWORK STATISTICS"
    ip -s link

    section "RECENT WARNINGS"
    journalctl -p warning -n 10 --no-pager \
        2>/dev/null || true

    section "PROCESS SUMMARY"
    ps -eo user= | sort | uniq -c \
        | sort -nr | awk '{print $2 ": " $1}'

    section "CONFIGURATION VALIDATION"
    "$ROOT/venv/bin/python" -m json.tool \
        "$ROOT/config.json" > "$TEMP_FILE"

    log "JSON configuration valid"

    section "AUDIT COMPLETE"
    log "System audit completed successfully"

} 2>&1 | tee "$REPORT"

echo "Report saved: $REPORT"
