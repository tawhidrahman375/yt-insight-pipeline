#!/usr/bin/env bash
# Cron/systemd entry point: runs the pipeline once. Uses flock so an
# overlapping invocation (previous run still going when the next tick fires)
# skips instead of running concurrently against the same Supabase rows.
set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

LOCK_FILE="/tmp/yt-insight-pipeline.lock"
mkdir -p logs
LOG_FILE="logs/pipeline.log"

exec 200>"$LOCK_FILE"
if ! flock -n 200; then
    echo "$(date -Is) skipped -- previous run still in progress" >> "$LOG_FILE"
    exit 0
fi

echo "$(date -Is) starting run" >> "$LOG_FILE"
source .venv/bin/activate
python main.py >> "$LOG_FILE" 2>&1
status=$?
echo "$(date -Is) finished run (exit $status)" >> "$LOG_FILE"
exit "$status"
