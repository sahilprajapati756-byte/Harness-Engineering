# Runs /{{job_command}} once, unattended. Schedule with Windows Task Scheduler:
#   Program: powershell.exe
#   Arguments: -NoProfile -ExecutionPolicy Bypass -File "<project>\harness\scripts\run-job.ps1"
# Needs: the folder trusted once in Claude Code, and CLAUDE_CODE_OAUTH_TOKEN (claude setup-token)
# or an API key available to the account the task runs as.
$ErrorActionPreference = "Continue"
$project = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $project

$logDir = Join-Path $project "harness\work\logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir ("{0:yyyy-MM-dd_HHmm}.log" -f (Get-Date))

# Permissions come from .claude/settings.json. Anything not allowed there is refused,
# because nobody is at the keyboard to approve it.
claude -p "/{{job_command}}" *>&1 | Tee-Object -FilePath $log
$code = $LASTEXITCODE
if ($code -ne 0) {
    {{python}} harness/checks/harness_kit.py runlog add failed --detail "claude exited with code $code, see $log"
    exit $code
}
