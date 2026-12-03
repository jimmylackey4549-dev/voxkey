#!/bin/bash
# Double-click to start VoxKey on macOS.
cd "$(dirname "$0")"

echo "============================================"
echo "   Starting VoxKey..."
echo "============================================"
echo

# --- Check for Python 3 ---------------------------------------------------
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 isn't installed yet."
  echo
  echo "VoxKey needs Python 3.10 or newer."
  echo "  Easiest: install Homebrew (brew.sh), then run:  brew install python"
  echo "  Or download it from https://www.python.org/downloads/"
  echo
  read -n 1 -s -r -p "Press any key to close."
  exit 1
fi

# --- Create a private virtual env on first run ----------------------------
if [ ! -d ".venv" ]; then
  echo "First run: setting up VoxKey. This takes a few minutes..."
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install --upgrade pip
  pip install -r requirements.txt
else
  source .venv/bin/activate
fi

echo
echo "If macOS asks, allow Input Monitoring, Accessibility, and Microphone."
echo "Hold your push-to-talk key (right Alt by default) and speak."
echo "Close this window to stop VoxKey."
echo
python voxkey.py
