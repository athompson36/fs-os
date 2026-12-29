#!/usr/bin/env bash
# Flyover Studio OS — Cross-platform Dashboard Launcher (macOS / Linux)
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/.venv"
PORT="${FS_OS_PORT:-5050}"

if [ ! -d "$VENV" ]; then
  echo "Creating virtual environment..."
  python3 -m venv "$VENV"
fi

source "$VENV/bin/activate"
pip install -q -r "$DIR/requirements.txt"

echo ""
echo "  ╔══════════════════════════════════════════════════════╗"
echo "  ║   FLYOVER STUDIO OS — Dashboard v2                   ║"
echo "  ║   http://127.0.0.1:${PORT}                              ║"
echo "  ╚══════════════════════════════════════════════════════╝"
echo ""

# Open browser cross-platform after a short delay
(
  sleep 1.5
  URL="http://127.0.0.1:${PORT}"
  if command -v open >/dev/null 2>&1; then
    open "$URL"
  elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$URL" >/dev/null 2>&1
  else
    python3 -m webbrowser "$URL" >/dev/null 2>&1 || true
  fi
) &

python "$DIR/app.py"
