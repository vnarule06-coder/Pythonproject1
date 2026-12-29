#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

[ "$EUID" -ne 0 ] || { echo "Run as a normal user, not with sudo."; exit 1; }
command -v ollama >/dev/null || { echo "Install Ollama first: https://ollama.com/download"; exit 1; }

ollama pull llama3.2
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

sed -e "s|__USER__|$(whoami)|g" -e "s|__DIR__|$(pwd)|g" ai-crud.service \
  | sudo tee /etc/systemd/system/ai-crud.service >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable ai-crud
sudo systemctl restart ai-crud
echo "Running at http://127.0.0.1:8000/docs"
