#!/bin/bash
set -euo pipefail

ROLE="${1:-}"

log() {
    echo "[$(date -Iseconds)] $*"
}

case "$ROLE" in
    web)
        PACKAGES=(apache2)
        SERVICE="apache2"
        ;;
    dns)
        PACKAGES=(bind9 dnsutils)
        SERVICE="named"
        ;;
    ssh)
        PACKAGES=(openssh-server)
        SERVICE="ssh"
        ;;
    *)
        echo "Usage: $0 {web|dns|ssh}"
        exit 1
        ;;
esac

log "Provisioning role: $ROLE"

sudo apt-get update
sudo apt-get install -y "${PACKAGES[@]}"

sudo systemctl enable --now "$SERVICE"

if systemctl is-active --quiet "$SERVICE"; then
    log "Service $SERVICE is operational"
else
    log "Service verification failed"
    exit 2
fi

log "Provisioning completed"
