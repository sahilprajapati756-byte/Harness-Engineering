---
name: harness-memory
description: Layer 5 of a harness. Sets up the two kinds of memory - a record of work already done (so nothing is redone) and approved lessons learned from corrections (never without the owner's approval) - and wires them into the project's workflow. Use when building or redoing the memory layer.
---

# Layer 5 · Memory: data from past laps

Teams never arrive at a race with a clean slate: they bring what worked, what failed and what
they got wrong. Without memory, a harness starts from zero every morning. There are two very
different kinds of memory, and they must never be mixed:

| Kind | Question | Who writes it | Approval |
|---|---|---|---|
| **Work record** | What has already been done? | The workflow, automatically | Not needed |
| **Lessons** | What should change after a mistake? | Claude suggests one when the owner corrects it, or `/calibrate` | **Always** the owner's yes |

Recording work is bookkeeping. Changing what counts as good work is policy. If the model could turn
every disagreement into a rule on its own, small changes would pile up until results were judged by
rules nobody agreed to.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` and `harness/state.json`.
This layer asks no questions. It happens by itself; the person only sees one line at the end.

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
- `build`: appends real decisions to `decisions.md` at the end of a task;
- suggests a lesson when the person corrects a mistake, and saves it only after a yes.

Write the decisions already made in this setup (the technology you chose and why, the target, tools they said
no to) as the first entries in `decisions.md`.

Fix anything missing. The work log is keyed by a hash of each item's **content**, not its name:
two different files called `resume.pdf` are two items, and a revised file is new work. Failed items
stay eligible for the next run.

## 3. Protect it

- `.gitignore`: add `harness/work/`, `harness/runs/`, `harness/reports/`,
  `harness/memory/work-log.json`, `harness/memory/runs.jsonl` (append only missing lines).
  `lessons.md` and `decisions.md` **are** committed: they are policy and history.
- `.claude/settings.json`: `ask` before `Edit(./harness/context/**)`, `Edit(./harness/checks/**)` and
  `Edit(./harness/memory/lessons.md)`, so the rules never change without the person; for repeating work, deny
  `Edit` on `harness/memory/work-log.json` and `runs.jsonl` (only the kit writes them). Merge, never replace.
  This comes last on purpose: from now on, changing a rule needs their approval.

## 4. One line for the person

```
✅ 5 of 6 · Memory: I'll remember our decisions. When you correct me, I'll suggest a lesson and save it only if you say yes.
```

For repeating work, add that `/calibrate <date> <what was wrong>` also shows which past results a new lesson
would change.

Set `layers.memory = "done"`.
