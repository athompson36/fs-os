#!/usr/bin/env bash
# Flyover Studio OS — Dashboard launcher
# Creates a venv, installs deps, and starts the server.
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/.venv"

if [ ! -d "$VENV" ]; then
  echo "Creating virtual environment..."
  python3 -m venv "$VENV"
fi

source "$VENV/bin/activate"
pip install -q -r "$DIR/requirements.txt"

echo ""
echo "  ╔═══════════════════════════════════════════════╗"
echo "  ║   FLYOVER STUDIO OS — Dashboard               ║"
echo "  ║   http://localhost:5050                        ║"
echo "  ╚═══════════════════════════════════════════════╝"
echo ""

# Open browser after a short delay
(sleep 1.5 && open "http://localhost:5050") &

python "$DIR/app.py"
