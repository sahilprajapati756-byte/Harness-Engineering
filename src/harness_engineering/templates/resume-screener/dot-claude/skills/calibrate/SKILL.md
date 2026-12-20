---
name: calibrate
description: Turn a person's disagreement with a past screening result into a proposed general rule, get explicit approval, record it, and replay past scorecards to show every recommendation it changes.
disable-model-invocation: true
argument-hint: <report-date YYYY-MM-DD> <feedback about one applicant>
---

# Calibrate

A person disagrees with a result in a past report. Your job is to find out **why** the
system disagreed with them, propose a **general** rule, and show its full effect before it
becomes policy. This changes what future runs read. It does not retrain any model.

Arguments: `$ARGUMENTS` (a report date, then the feedback).

## 1. Understand the disagreement

Read `reports/<date>.md`, the relevant scorecard in `work/scorecards/<date>/`, its text in
`work/text/`, `context/rubric.md` and `memory/calibration.md`.

Work out which of these caused the disagreement:

- a criterion was scored against the rubric correctly, but the **rubric** is wrong or silent;
- the rubric is fine, but it was **applied** wrongly (then no new rule is needed: say so,
  and suggest re-running the screening for that applicant instead);
- a **decision rule** in `harness.json` produces the wrong band (thresholds are policy:
  propose the change, but a person must edit `harness.json` themselves);
- an existing lesson conflicts with this feedback.

## 2. Propose one general rule

Write the rule so it would apply to **any** applicant, with no names or personal details.
Bad: "Score this applicant's C2 as 5." Good: "A verified ranking within a sales team (e.g. '3rd of 25')
counts as a reference point for C2 even without a target percentage."

Show the person: the diagnosis, the proposed rule, and which criteria it can affect.

## 3. Stop and ask

Ask plainly: "Approve this lesson? (yes / no / edit)". **Do not write anything until the
person says yes.** If they edit it, show the edited version and ask again.

## 4. Record it

Append to `memory/calibration.md`, using the next number:

```
## L-00N · <short title>
- status: active
- approved: <today> by <the person, as they want to be named>
- origin: report <date>, <what was disagreed with, no personal details>
- rule: <the rule>
- replay: pending
```

## 5. Replay

Re-score every scorecard in `work/scorecards/` from the last 30 days (or the folders the
person names) under the new lesson. For each one, read its text file and write the
re-scored card to `work/replay/<today>-L-00N/<id>.json`, following the scoring rules in
`CLAUDE.md`. Re-score only criteria the lesson can affect; copy the rest unchanged.
Run `harness-eng check <file> --write` on each.

Then compare, for each original date folder:

```
harness-eng diff work/scorecards/<date> work/replay/<today>-L-00N
```

## 6. Show the effect

List **every** changed recommendation, not only the one that prompted the lesson. Mark
changes the person did not ask for as **unexpected**. Update the lesson's `replay:` line
with the counts.

If the person does not like the effect, set the lesson to `status: withdrawn` with a
one-line reason. Never delete a lesson.
