---
name: harness-automate
description: Layer 6 of a harness, only for repeating work. Checks the workflow already works by hand, then helps schedule it (Claude Desktop scheduled task, Windows Task Scheduler or cron) with the trust, sign-in and logging an unattended run needs. Skips itself for build projects. Use when building the automation layer or when asked to run the workflow on a schedule.
---

# Layer 6 · Automation: the start lights

When the lights go out, the team runs a sequence it has already rehearsed. Automation only starts a
procedure that works; it never fixes one that does not. Many projects do not need it at all.
**You suggest; the person decides and switches it on.** Never create a schedule yourself.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` and `harness/state.json`.

## 1. Decide whether to automate

- `kind` is `build`: set `layers.automation = "skipped"` with the note "build project: work starts
  from a person's request" and stop. Say it in one line: "✅ 6 of 6 · Automation: skipped. You're building
  something, so work starts when you ask."
- `repeating`, during the first setup: nothing has run yet, so do not schedule. Say in one line that this
  work could run by itself later and what you would suggest (for example weekday mornings), set
  `layers.automation = "skipped"` with the note "suggest after the first trusted manual runs", and finish the
  setup. The rest of this file is for later, when they run `/harness-automate` or say they trust the results.
- `repeating` but items arrive rarely or irregularly: recommend running `/<job_command>` by hand,
  and ask if they still want a schedule.
- Never automate before the workflow has run by hand successfully. Check
  `harness/memory/runs.jsonl`: there must be at least one `reported` run, and the person must have
  read that report. If not, say: "Run `/<job_command>` by hand on real items first. When you trust
  the result, run `/harness-automate` again." Leave the layer as it is and stop.

## 2. Choose how

Ask which fits, recommending the first that works for them:

| Option | Good for | Catch |
|---|---|---|
| Claude Desktop scheduled task | Simplest; no scripts | The computer must be on and the app open |
| Windows Task Scheduler + `harness/scripts/run-job.ps1` | Windows machines that are on | Needs a long-lived sign-in |
| cron / launchd + `harness/scripts/run-job.sh` | macOS, Linux, servers | Needs a long-lived sign-in |

And when: days and time (default: weekdays 09:00, local time).

## 3. Set it up

- **Claude Desktop:** give the exact steps: create a scheduled task, prompt `/<job_command>`, this
  project folder, the schedule. Mention it runs with the project's permission settings.
- **Scripts:** copy `${CLAUDE_PLUGIN_ROOT}/skills/harness-automate/templates/run-job.ps1` or
  `run-job.sh` to `harness/scripts/`, replace `{{job_command}}` and `{{python}}`, and give the exact
  scheduler command or steps for their system. Do not register the scheduled task yourself: the
  person creates it, so they know it exists and how to stop it.

Before the first unattended run, the person must:

1. **Trust the folder once**: open it in Claude Code interactively and accept the prompt. Until then
   the project's `allow` rules are ignored and an unattended run can do nothing.
2. **Use a long-lived sign-in** for the account the scheduler runs as: `claude setup-token` and the
   `CLAUDE_CODE_OAUTH_TOKEN` environment variable, or an API key. Interactive logins expire.
3. **Run the script once by hand** and check `KIT runlog show` shows `reported` or `no_new`.

## 4. How they will know it worked

Explain: every run ends with one line in `harness/memory/runs.jsonl` — `reported`, `no_new`,
`partial` or `failed` — and the scripts log `failed` themselves if Claude cannot start. A quiet inbox
and a broken connection never look the same. Suggest checking `runlog show` weekly.

Set `layers.automation = "done"` once the person confirms the schedule exists.
