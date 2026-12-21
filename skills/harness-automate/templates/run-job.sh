#!/usr/bin/env sh
# Runs /{{job_command}} once, unattended. Schedule with cron, e.g. weekdays at 09:00:
#   0 9 * * 1-5  /path/to/project/harness/scripts/run-job.sh
# Needs: the folder trusted once in Claude Code, and CLAUDE_CODE_OAUTH_TOKEN (claude setup-token)
# or an API key in the environment cron uses.
set -u
cd "$(dirname "$0")/../.." || exit 1
mkdir -p harness/work/logs
log="harness/work/logs/$(date +%Y-%m-%d_%H%M).log"

# Permissions come from .claude/settings.json. Anything not allowed there is refused,
# because nobody is at the keyboard to approve it.
claude -p "/{{job_command}}" >"$log" 2>&1
code=$?
cat "$log"
if [ "$code" -ne 0 ]; then
  {{python}} harness/checks/harness_kit.py runlog add failed --detail "claude exited with code $code, see $log"
  exit "$code"
fi
