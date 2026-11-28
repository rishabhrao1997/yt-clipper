#!/bin/bash
LOG="$1"
trap 'echo "TRAP: SIGTERM at $(date)" >> "$LOG"' TERM
trap 'echo "EXIT code $? at $(date)" >> "$LOG"; echo EXIT_MARKER_DONE >> "$LOG"' EXIT
cd "$(dirname "$0")"
ffmpeg -v error -y -i ../speed_gta6_stream.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le audio16k.wav >> "$LOG" 2>&1
