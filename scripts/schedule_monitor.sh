#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ACTION="${1:-status}"
MARKER="# SNA18_MONITOR"
TEMP_FILE="$(mktemp)"

trap 'rm -f -- "$TEMP_FILE"' EXIT

case "$ACTION" in
    install|remove)
        command -v crontab >/dev/null || {
            echo "crontab is not installed"
            exit 1
        }

        crontab -l > "$TEMP_FILE" 2>/dev/null || true

        sed -i '/# SNA18_MONITOR$/d' "$TEMP_FILE"

        if [[ "$ACTION" == "install" ]]; then
            printf '*/15 * * * * "%s/scripts/health_monitor.sh" %s\n' \
                "$ROOT" "$MARKER" >> "$TEMP_FILE"
        fi

        crontab "$TEMP_FILE"
        echo "Schedule action completed: $ACTION"
        ;;

    status)
        crontab -l 2>/dev/null \
            | grep -F "$MARKER" \
            || echo "SNA18 monitor not scheduled"
        ;;

    *)
        echo "Usage: $0 {install|remove|status}"
        exit 1
        ;;
esac
