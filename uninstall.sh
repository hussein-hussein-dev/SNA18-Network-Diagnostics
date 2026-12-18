#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

echo "Stop the SNA18 application before continuing."
read -rp "Remove Python environment? [y/N]: " answer

if [[ "$answer" == "y" || "$answer" == "Y" ]]; then
    rm -rf -- venv
    echo "Python environment removed."
    echo "Project files, database and logs preserved."
else
    echo "Uninstallation cancelled."
fi
