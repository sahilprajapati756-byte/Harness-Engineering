---
name: harness-memory
description: Layer 5 of a harness. Sets up the two kinds of memory - a record of work already done (so nothing is redone) and approved lessons learned from corrections (via /calibrate, never without the owner's approval) - and wires them into the project's workflow. Use when building or redoing the memory layer.
---

# Layer 5 · Memory — every race is data for the next

Teams never arrive at a race with a clean slate: they bring what worked, what failed and what
they got wrong. Without memory, a harness starts from zero every morning. There are two very
different kinds of memory, and they must never be mixed:

| Kind | Question | Who writes it | Approval |
|---|---|---|---|
| **Work record** | What has already been done? | The workflow, automatically | Not needed |
| **Lessons** | What should change after a mistake? | `/calibrate`, from the owner's feedback | **Always** the owner's yes |

Recording work is bookkeeping. Changing what counts as good work is policy. If the model could turn
every disagreement into a rule on its own, small changes would pile up until results were judged by
rules nobody agreed to.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` and `harness/state.json`.
This layer asks no questions.

## 1. Create the memory files

From `${CLAUDE_PLUGIN_ROOT}/skills/harness-memory/templates/`:

| Project kind | Files |
|---|---|
| `repeating` | `harness/memory/lessons.md`. The kit creates `work-log.json` and `runs.jsonl` on first use |
| `build` | `harness/memory/lessons.md`, `harness/memory/decisions.md` |

Do not overwrite existing memory files; they hold history.

## 2. Wire it into the workflow

Open `.claude/skills/<job_command>/SKILL.md` and make sure it:

- reads `harness/memory/lessons.md` (and `decisions.md` for build projects) in its first step;
- `repeating`: gets work from `pending` (which skips anything in the work log), records each item
  with `record`, and logs every run outcome with `runlog`: `reported`, `no_new`, `partial` or
  `failed`, so a quiet day never looks like a broken one;
- `build`: appends real decisions to `decisions.md` at the end of a task.

Fix anything missing. The work log is keyed by a hash of each item's **content**, not its name:
two different files called `resume.pdf` are two items, and a revised file is new work. Failed items
stay eligible for the next run.

## 3. Protect it

- `.gitignore`: add `harness/work/`, `harness/runs/`, `harness/reports/`,
  `harness/memory/work-log.json`, `harness/memory/runs.jsonl` (append only missing lines).
  `lessons.md` and `decisions.md` **are** committed: they are policy and history.
- `.claude/settings.json`: deny `Edit` on `work-log.json` and `runs.jsonl` (only the kit writes them);
  `ask` on `lessons.md`. Merge, never replace.

## 4. Explain /calibrate in one paragraph

Tell the person: when they disagree with a result, run
`/calibrate <date> <what was wrong>`. Claude works out why, proposes a general rule, waits for
their approval, saves it to `lessons.md`, then re-checks past results and shows every outcome that
would change, including unexpected ones. It only ever runs when they start it.

Set `layers.memory = "done"`.
