---
name: harness-status
description: Show the state of this project's harness - which of the six layers are built, whether each one actually works, and what to do next. Use when asked about harness status, what is missing, or whether the harness is set up correctly.
---

# Harness status

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` and `harness/state.json`.
If there is no `state.json`, say no harness exists yet and suggest `/harness`.

Check each layer for real, not only by its recorded status. Read-only: change nothing.

| Layer | Check |
|---|---|
| 1 Context | `CLAUDE.md` has the harness markers; `harness/context/brief.md`, `rules.md`, `good-example.md` exist and contain no leftover `{{` placeholders or `(draft — confirm)` marks |
| 2 Tools | `harness/tools.md` exists; `.claude/settings.json` has `deny` rules protecting source items and memory files; each tool listed as connected is actually available in this session |
| 3 Output | `harness/output/spec.md` and a template exist; `.claude/skills/<job_command>/SKILL.md` exists with no `{{` placeholders |
| 4 Verification | `.claude/agents/verifier.md` exists and its tools contain no Edit/Write; `repeating`: `harness/checks/harness_kit.py` exists and `<python> harness/checks/harness_kit.py doctor` passes; `build`: the definition-of-done commands are listed |
| 5 Memory | `harness/memory/lessons.md` exists (`decisions.md` for build); `.gitignore` excludes work, runs, reports and logs; `repeating`: last 5 lines of `runlog show` |
| 6 Automation | `done`, `skipped` with a reason, or `pending`; for scheduled projects, when the last `reported`/`no_new` run was and whether there are recent `failed` runs |

Show one table: layer, status (✅ works / ⚠️ problem / ⏳ not built / ➖ skipped), one-line detail.
Then list at most three next steps, most important first, each with the command to run
(e.g. `/harness-tools` to redo tool limits). If everything works, say so in one line.
