---
name: harness-status
description: Show the state of this project's harness - which of the six layers are built, whether each one actually works, and what to do next. Use when asked about harness status, what is missing, or whether the harness is set up correctly.
---

# Harness status

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` and `harness/state.json`.
If there is no `state.json`, say no harness exists yet and suggest `/harness`.

Check each layer for real, not only by its recorded status. Read-only: change nothing.
Things in `waiting_for` are open points for a person, not faults.

| Layer | Check |
|---|---|
| 1 Context | `CLAUDE.md` has the harness markers; `harness/context/brief.md`, `rules.md`, `good-example.md`, `answers.md` exist and contain no leftover `{{` placeholders; every `(draft — confirm)` mark is listed in `waiting_for` or `answers.md` |
| 2 Tools | `harness/tools.md` exists; the person's OK is in `answers.md`; `.claude/settings.json` has the limits it describes; each tool listed as connected is actually available in this session |
| 3 Output | `harness/output/spec.md` and a template exist and name what the person chose (`build`: demo, pilot or full app, the look, the stages); `.claude/skills/<job_command>/SKILL.md` exists with no `{{` placeholders |
| 4 Verification | `harness/checks/checklist.md` exists with no `{{` placeholders; `harness/checks/verifier-active.txt` exists, so the verifier has really run; the agent `harness-engineering:verifier` is available; `repeating`: `harness/checks/harness_kit.py` exists and `<python> harness/checks/harness_kit.py doctor` passes; `build`: the check commands are listed, or marked "from stage 1" |
| 5 Memory | `harness/memory/lessons.md` exists (`decisions.md` for build); `.gitignore` excludes work, runs, reports and logs; `repeating`: last 5 lines of `runlog show` |
| 6 Automation | `done` or `skipped` with a reason; for scheduled projects, when the last `reported`/`no_new` run was and whether there are recent `failed` runs |

Also say what `setup` is, and if `harness/work/unreviewed.txt` lists files, that they have not been reviewed yet.

Show one table: layer, status (✅ works / ⚠️ problem / ⏳ not built / ➖ skipped), one-line detail.
Then list at most three next steps, most important first, each with the command to run
(e.g. `/harness-tools` to redo tool limits). If everything works, say so in one line.
