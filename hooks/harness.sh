#!/bin/sh
# Harness hooks for macOS, Linux and Windows with Git Bash. harness.ps1 is the same thing for
# Windows without Git Bash: change both together (tests/test_hooks.py runs the same cases on each).
#
#   guard     before an edit: locks project files until setup is finished, then notes what changed
#   reviewed  after the verifier finishes: records that it really ran
#   stop      before Claude ends its turn: asks for a review if changed files have not had one
#   session   at the start of a chat: reminds Claude that setup is unfinished
#
# Does nothing at all in a project whose harness/state.json has no "setup" value.

# Starting a process is slow on Windows, so this uses as few as it can.
root=${CLAUDE_PROJECT_DIR:-$PWD}
state="$root/harness/state.json"
work="$root/harness/work"
input=$(cat)
[ -f "$state" ] || exit 0

setup=
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in *'"setup"'*) setup=${line#*'"setup"'*\"}; setup=${setup%%\"*}; break ;; esac
done < "$state"

missing() {
  for f in CLAUDE.md harness/context/brief.md harness/context/rules.md harness/tools.md \
           harness/output/spec.md harness/checks/checklist.md harness/memory/lessons.md; do
    [ -f "$root/$f" ] || printf '%s, ' "$f"
  done
  [ -f "$root/harness/checks/verifier-active.txt" ] || printf 'a first check by the verifier agent, '
}

decide() { # allow is silence; $1 = deny or ask, $2 = reason (plain text, no quotes or backslashes)
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"%s","permissionDecisionReason":"%s"}}\n' "$1" "$2"
  exit 0
}

case "$1" in
guard)
  case "$setup" in in_progress|complete) ;; *) exit 0 ;; esac
  file=$(printf '%s' "$input" | grep -oE '"(file|notebook)_path" *: *"[^"]*"' | head -n 1)
  file=${file#*:*\"}
  file=${file%\"}
  [ -n "$file" ] || exit 0
  # Three lines, all in one form: c:/like/this
  paths=$(printf '%s\n%s\n%s\n' "$file" "$root" "$(cd "$root" && pwd -P)" | sed 's|[\\/][\\/]*|/|g
y/ABCDEFGHIJKLMNOPQRSTUVWXYZ/abcdefghijklmnopqrstuvwxyz/
s|^/\([a-z]\)/|\1:/|
s|/$||')
  { IFS= read -r file; IFS= read -r root1; IFS= read -r root2; } <<EOF
$paths
EOF
  case "$file" in
    "$root1"/*) rel=${file#"$root1"/} ;;
    "$root2"/*) rel=${file#"$root2"/} ;;
    *) exit 0 ;; # outside this project
  esac

  if [ "$rel" = harness/state.json ]; then
    case "$input" in *'\"off\"'*|*'"new_string":"off"'*|*'"new_string": "off"'*)
      decide ask "This skips the harness setup and unlocks the project. Only approve it if you want to start without the harness." ;;
    esac
  fi
  case "$rel" in
    */../*|../*) ;;
    harness/work/unreviewed.txt|harness/work/review-asked|harness/checks/verifier-active.txt)
      decide deny "The plugin keeps this review record itself. Never write, change or clear it. Run the verifier agent; its verdict updates the record." ;;
    harness/*|.claude/*|claude.md|claude.local.md|.gitignore|.gitattributes|.mcp.json) exit 0 ;;
  esac
  if [ "$setup" = in_progress ]; then
    decide deny "The harness setup is not finished, so project files are locked. Do not build the goal yet, and do not get around this with shell commands. Keep the goal in harness/state.json and continue with the first pending layer using the harness skill. If the person clearly asked to skip setup, change setup to off in harness/state.json; they will be asked to confirm."
  fi
  need=$(missing)
  if [ -n "$need" ]; then
    decide deny "harness/state.json says setup is complete, but this is missing: ${need%, }. Project files stay locked until it exists. Set setup back to in_progress, finish the missing part, then mark it complete again."
  fi
  mkdir -p "$work" 2>/dev/null && rm -f "$work/review-asked" 2>/dev/null
  grep -qxF -- "$rel" "$work/unreviewed.txt" 2>/dev/null || printf '%s\n' "$rel" >> "$work/unreviewed.txt" 2>/dev/null
  ;;
reviewed)
  case "$setup" in in_progress|complete) ;; *) exit 0 ;; esac
  case "$input" in *verdict*) ;; *) exit 0 ;; esac # it stopped without giving a verdict
  active="$root/harness/checks/verifier-active.txt"
  if [ ! -f "$active" ]; then
    mkdir -p "$root/harness/checks" 2>/dev/null
    printf 'The verifier did its first check in this project on %s.\n' "$(date +%Y-%m-%d)" > "$active" 2>/dev/null
  fi
  rm -f "$work/unreviewed.txt" "$work/review-asked" 2>/dev/null
  ;;
stop)
  [ "$setup" = complete ] || exit 0
  case "$input" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0 ;; esac
  [ -s "$work/unreviewed.txt" ] && [ ! -f "$work/review-asked" ] || exit 0
  : > "$work/review-asked" 2>/dev/null || exit 0 # ask once per round of changes, never in a loop
  printf '{"decision":"block","reason":"Files changed since the last independent review; they are listed in harness/work/unreviewed.txt. If a task or stage is finished, run the verifier agent now (harness-engineering:verifier) with the request and that list, and act on its verdict before you finish. If the work is not finished, you are waiting for the person, or the verifier is already running, just end your turn and say in one short line that the review is still to come. Never say work was checked when it was not."}\n'
  ;;
session)
  [ "$setup" = in_progress ] || exit 0
  printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"The harness setup of this project is not finished (see harness/state.json), and project files are locked until it is. In your first reply, say so in one line, then continue with the first pending layer using the harness skill. If the person asks you to build something, add it to the saved goal and finish setup first, unless they clearly say to skip setup."}}\n'
  ;;
esac
exit 0
