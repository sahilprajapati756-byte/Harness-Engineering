# Harness hooks for Windows without Git Bash. Same behaviour as harness.sh, which explains each
# part: change both together (tests/test_hooks.py runs the same cases on each).
# Written for Windows PowerShell 5.1. Kept to plain ASCII, because 5.1 misreads anything else.
param([string]$mode)
$ErrorActionPreference = 'SilentlyContinue'

$reader = New-Object IO.StreamReader([Console]::OpenStandardInput(), (New-Object Text.UTF8Encoding($false)))
$in = $reader.ReadToEnd()
$root = $env:CLAUDE_PROJECT_DIR
if (-not $root) { $root = (Get-Location).Path }
$state = "$root/harness/state.json"
if (-not [IO.File]::Exists($state)) { return }
$setup = ''
if ([IO.File]::ReadAllText($state) -cmatch '"setup"\s*:\s*"([a-z_]*)"') { $setup = $Matches[1] }
$work = "$root/harness/work"

function Get-Norm([string]$p) {
  $p = ($p -replace '[\\/]+', '/').ToLowerInvariant() -replace '^/([a-z])/', '$1:/'
  $p.TrimEnd('/')
}
function Get-Missing {
  foreach ($f in 'CLAUDE.md', 'harness/context/brief.md', 'harness/context/rules.md', 'harness/tools.md',
    'harness/output/spec.md', 'harness/checks/checklist.md', 'harness/memory/lessons.md') {
    if (-not [IO.File]::Exists("$root/$f")) { $f }
  }
  if (-not [IO.File]::Exists("$root/harness/checks/verifier-active.txt")) { 'a first check by the verifier agent' }
}
function Write-Decision([string]$what, [string]$why) {
  '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"' + $what + '","permissionDecisionReason":"' + $why + '"}}'
}

switch ($mode) {
  'guard' {
    if ($setup -notin 'in_progress', 'complete') { return }
    if ($in -cnotmatch '"(?:file|notebook)_path" *: *"([^"]*)"') { return }
    $file = Get-Norm $Matches[1]
    $r = Get-Norm $root
    if (-not $file.StartsWith("$r/", [StringComparison]::Ordinal)) { return } # outside this project
    $rel = $file.Substring($r.Length + 1)

    if ($rel -ceq 'harness/state.json' -and $in -cmatch '\\"off\\"|"new_string" *: *"off"') {
      Write-Decision 'ask' 'This skips the harness setup and unlocks the project. Only approve it if you want to start without the harness.'
      return
    }
    $climbs = $rel -match '(^|/)\.\./'
    if ($rel -in 'harness/work/unreviewed.txt', 'harness/work/review-asked', 'harness/checks/verifier-active.txt') {
      Write-Decision 'deny' 'The plugin keeps this review record itself. Never write, change or clear it. Run the verifier agent; its verdict updates the record.'
      return
    }
    if (-not $climbs -and $rel -match '^(harness/|\.claude/|(claude\.md|claude\.local\.md|\.gitignore|\.gitattributes|\.mcp\.json)$)') { return }
    if ($setup -eq 'in_progress') {
      Write-Decision 'deny' 'The harness setup is not finished, so project files are locked. Do not build the goal yet, and do not get around this with shell commands. Keep the goal in harness/state.json and continue with the first pending layer using the harness skill. If the person clearly asked to skip setup, change setup to off in harness/state.json; they will be asked to confirm.'
      return
    }
    $need = @(Get-Missing) -join ', '
    if ($need) {
      Write-Decision 'deny' "harness/state.json says setup is complete, but this is missing: $need. Project files stay locked until it exists. Set setup back to in_progress, finish the missing part, then mark it complete again."
      return
    }
    [void][IO.Directory]::CreateDirectory($work)
    [IO.File]::Delete("$work/review-asked")
    $list = "$work/unreviewed.txt"
    $seen = if ([IO.File]::Exists($list)) { [IO.File]::ReadAllLines($list) } else { @() }
    if ($seen -cnotcontains $rel) { [IO.File]::AppendAllText($list, "$rel`n") }
  }
  'reviewed' {
    if ($setup -notin 'in_progress', 'complete') { return }
    if ($in -cnotmatch 'verdict') { return } # it stopped without giving a verdict
    $active = "$root/harness/checks/verifier-active.txt"
    if (-not [IO.File]::Exists($active)) {
      [void][IO.Directory]::CreateDirectory("$root/harness/checks")
      [IO.File]::WriteAllText($active, "The verifier did its first check in this project on $(Get-Date -Format 'yyyy-MM-dd').`n")
    }
    [IO.File]::Delete("$work/unreviewed.txt")
    [IO.File]::Delete("$work/review-asked")
  }
  'stop' {
    if ($setup -ne 'complete' -or $in -match '"stop_hook_active" *: *true') { return }
    $list = New-Object IO.FileInfo "$work/unreviewed.txt"
    if (-not $list.Exists -or $list.Length -eq 0 -or [IO.File]::Exists("$work/review-asked")) { return }
    [IO.File]::WriteAllText("$work/review-asked", '') # ask once per round of changes, never in a loop
    if (-not [IO.File]::Exists("$work/review-asked")) { return }
    '{"decision":"block","reason":"Files changed since the last independent review; they are listed in harness/work/unreviewed.txt. If a task or stage is finished, run the verifier agent now (harness-engineering:verifier) with the request and that list, and act on its verdict before you finish. If the work is not finished, you are waiting for the person, or the verifier is already running, just end your turn and say in one short line that the review is still to come. Never say work was checked when it was not."}'
  }
  'session' {
    if ($setup -ne 'in_progress') { return }
    '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"The harness setup of this project is not finished (see harness/state.json), and project files are locked until it is. In your first reply, say so in one line, then continue with the first pending layer using the harness skill. If the person asks you to build something, add it to the saved goal and finish setup first, unless they clearly say to skip setup."}}'
  }
}
