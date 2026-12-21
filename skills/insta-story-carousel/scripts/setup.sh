#!/usr/bin/env bash
# One-time setup: a Python virtual environment with everything the scripts need.
# Usage: bash setup.sh [VENV_DIR]      (default: ./.carousel-venv in the current folder)
# Prints the python to use afterwards.
set -e
VENV="${1:-$PWD/.carousel-venv}"
PY=""
for c in python3.14 python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Python 3.10+ is needed (yt-dlp no longer supports older versions)." >&2
  echo "macOS: brew install python   Windows/Linux: https://www.python.org/downloads/" >&2
  exit 1
fi
if [ ! -x "$VENV/bin/python" ] && [ ! -x "$VENV/Scripts/python.exe" ]; then
  "$PY" -m venv "$VENV"
fi
VPY="$VENV/bin/python"; [ -x "$VPY" ] || VPY="$VENV/Scripts/python.exe"
"$VPY" -m pip install --quiet --upgrade pip
"$VPY" -m pip install --quiet --upgrade pillow numpy opencv-python-headless yt-dlp
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "No system ffmpeg: installing a bundled copy (imageio-ffmpeg)." >&2
  "$VPY" -m pip install --quiet imageio-ffmpeg
fi
echo "$VPY"
