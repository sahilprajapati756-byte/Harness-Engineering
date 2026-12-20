# Run the screening once, headless. Schedule this with Windows Task Scheduler
# (see the project README), or run it by hand to test.
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
Set-Location $project

$logDir = Join-Path $project "work\logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir ("{0:yyyy-MM-dd_HHmm}.log" -f (Get-Date))

# Permissions come from .claude/settings.json: anything not allowed there is refused,
# because nobody is at the keyboard to approve it.
claude -p "/screen-resumes" 2>&1 | Tee-Object -FilePath $log
if ($LASTEXITCODE -ne 0) {
    harness-eng runlog add failed --detail "claude exited with code $LASTEXITCODE, see $log"
    exit $LASTEXITCODE
}
