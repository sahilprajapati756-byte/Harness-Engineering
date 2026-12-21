---
name: calibrate
description: Turn the owner's disagreement with a past result into a proposed general rule, get their explicit approval, record it in harness/memory/lessons.md, and replay past results to show every outcome it changes. Only the owner starts this.
disable-model-invocation: true
argument-hint: "<report date or task> <what was wrong>"
---

# /calibrate — learn from a mistake, safely

The owner disagrees with a result. Find out **why** the harness disagreed with them, propose a
**general** rule, and show its full effect before it becomes policy. This changes what future runs
read. It does not retrain any model, and nothing is saved without the owner's yes.

Input: `$ARGUMENTS` (a report date or task, then the feedback). If either is missing, ask for it.

Read `harness/state.json`, `harness/context/rules.md`, `harness/memory/lessons.md` and the
result in question (`harness/runs/<date>/` and `harness/reports/<date>.*` for repeating projects;
the task summary, diff and `harness/memory/decisions.md` for build projects).

## 1. Diagnose

Decide which one caused the disagreement and say it plainly:

- **The rules are wrong or silent** → a new lesson is needed.
- **The rules are fine but were applied wrongly** → no new rule. Suggest re-running that item or
  task, and stop.
- **A threshold or weight is wrong** (`harness/checks/scoring.json`) → that is policy: propose the
  exact change, but the owner edits the file or explicitly asks you to.
- **An existing lesson conflicts** → propose updating or withdrawing it.

## 2. Propose one general rule

It must apply to **any** item or task, with no names or personal details.

- Bad: "Score this applicant's performance as 5."
- Good: "A verified ranking within a team (e.g. '3rd of 25') counts as a reference point for
  performance, even without a target percentage."

Show: the diagnosis, the rule, which criteria or standards it can affect.

## 3. Stop and ask

Ask exactly: **"Approve this lesson? (yes / no / edit)"**. Write nothing until the owner says yes.
If they edit it, show the new version and ask again.

## 4. Record

Append to `harness/memory/lessons.md` with the next number:

```
## L-00N · <short title>
- status: active
- approved: <today> by <the owner, as they want to be named>
- origin: <report date or task, what was disagreed with, no personal details>
- rule: <the rule>
- replay: pending
```

## 5. Replay

**Repeating projects:** re-judge every result from the last 30 days (or the dates the owner names)
under the new lesson. For each, read its text file and write the re-judged result to
`harness/runs/replay-<today>-L-00N/<original-date>/<id>.json`. Re-judge only what the lesson can
affect; copy the rest unchanged. Run `KIT check <file> --write` on each, then for each date:
`KIT diff harness/runs/<date> harness/runs/replay-<today>-L-00N/<date>`
(`KIT` = `<python> harness/checks/harness_kit.py`, python from `state.json`).

**Build projects:** search the codebase and recent decisions for places the lesson applies to
(Grep for the pattern it is about) and list them as "existing code that does not follow L-00N".
Change nothing; offer to fix them as separate tasks.

## 6. Show the effect

List **every** changed outcome, not only the one that prompted the lesson. Mark the ones the
owner did not ask for as **unexpected**. Update the lesson's `replay:` line with the counts.

If the owner does not like the effect, set the lesson to `status: withdrawn` with a one-line reason.
Never delete a lesson.
