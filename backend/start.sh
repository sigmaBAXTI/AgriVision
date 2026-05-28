#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if [ ! -d "venv" ]; then
  echo "Error: backend/venv not found. Create it with: python3 -m venv backend/venv"
  exit 1
fi
source venv/bin/activate
python apple_main.py
