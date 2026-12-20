#!/usr/bin/env sh
# Run the screening once, headless. Schedule with cron, e.g. weekdays at 09:00:
#   0 9 * * 1-5  /path/to/project/scripts/run-daily.sh
set -u
cd "$(dirname "$0")/.." || exit 1
mkdir -p work/logs
log="work/logs/$(date +%Y-%m-%d_%H%M).log"

# Permissions come from .claude/settings.json: anything not allowed there is refused,
# because nobody is at the keyboard to approve it.
claude -p "/screen-resumes" >"$log" 2>&1
code=$?
cat "$log"
if [ "$code" -ne 0 ]; then
  harness-eng runlog add failed --detail "claude exited with code $code, see $log"
  exit "$code"
fi
