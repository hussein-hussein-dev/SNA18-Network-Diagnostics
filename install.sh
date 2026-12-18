#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

echo "Installing SNA18 system dependencies..."
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip iputils-ping iproute2 traceroute iputils-tracepath dnsutils tcpdump ethtool net-tools nmap curl mtr-tiny lsof netcat-openbsd

echo "Creating Python environment..."
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt

echo "SNA18 installation successful."
