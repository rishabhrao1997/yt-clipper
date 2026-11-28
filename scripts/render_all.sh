#!/bin/bash
LOG="$1"
trap 'echo "TRAP: SIGTERM at $(date)" >> "$LOG"' TERM
trap 'echo "EXIT code $? at $(date)" >> "$LOG"; echo EXIT_MARKER_DONE >> "$LOG"' EXIT
cd "$(dirname "$0")"
python3 -u render.py clips.json >> "$LOG" 2>&1
