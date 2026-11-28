#!/bin/bash
LOG="$1"
trap 'echo "TRAP: SIGTERM at $(date)" >> "$LOG"' TERM
trap 'echo "EXIT code $? at $(date)" >> "$LOG"; echo EXIT_MARKER_DONE >> "$LOG"' EXIT
cd "$(dirname "$0")"
# wait for audio extraction to finish
while ! grep -q EXIT_MARKER_DONE extract.log 2>/dev/null; do sleep 5; done
python3 -u transcribe.py >> "$LOG" 2>&1
