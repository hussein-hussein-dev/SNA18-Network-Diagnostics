#!/bin/bash
set -euo pipefail

TARGET="192.168.50.30"
INTERFACE="enp0s8"

sudo -v

sudo timeout 15 tcpdump \
    -i "$INTERFACE" -nn -c 4 \
    "icmp and host $TARGET" &

CAPTURE_PID=$!

sleep 2
ping -c 3 "$TARGET"

wait "$CAPTURE_PID"
