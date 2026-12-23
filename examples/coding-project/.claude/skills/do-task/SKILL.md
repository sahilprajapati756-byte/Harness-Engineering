---
name: do-task
description: Do one task in this project the standard way - plan, change, prove it works, get an independent review, and report in the fixed format. Use for EVERY feature, fix or change request in tasks-api, even when the person does not type a command.
argument-hint: "<what to do>"
---

# Do a task in tasks-api

The request: `$ARGUMENTS`, or what the person just said.

## 1. Load the rules

Read `CLAUDE.md`, `harness/context/rules.md` (definition of done, conventions, never-touch list),
`harness/checks/checklist.md`, `harness/memory/decisions.md` and `harness/memory/lessons.md` (apply every `active` lesson).

## 2. Understand and plan

- Restate the task in one sentence. If it is ambiguous in a way that changes what you would
  build, ask one short question before changing anything.
- Find the relevant code. List the files you expect to change and how you will prove the result
  (which test, command or demonstration).
- If the plan touches anything on the never-touch list, stop and ask.

## 3. Change

Make the smallest change that does the task, following the conventions. No unrelated edits,
no drive-by refactors. Add or update tests that would fail without the change.

## 4. Prove it

Run every check in the definition of done:
- `npm test`
- `npm run lint`
- `npm run typecheck`
Fix failures you caused. Record each command and its result for the summary. Never claim a check
passed without running it.

## 5. Independent review

Start the **verifier** agent (`harness-engineering:verifier`) and wait for it. Give it only: the request in
the person's words, the list of changed files, and the path `harness/checks/checklist.md`. Do not pass your
reasoning. If that agent is not available, give the same to another read-only agent and tell it to follow
the checklist.

- `confirm`: continue.
- `correct`: make the requested fixes, re-run step 4, and note them in the summary.
- `escalate`: stop and tell Priya what the verifier found.

## 6. Report

Write the task summary exactly as `harness/output/spec.md` describes
(write it to `harness/reports/<date>-<slug>.md` and repeat it as your reply).

## 7. Remember

If you made a decision a future session should know (chose a library, a pattern, a trade-off),
append it to `harness/memory/decisions.md`: date, decision, reason, files. Do not record routine work.

If the person corrected a mistake that could happen again, suggest one general lesson and ask "Shall I
remember this?" Save it to `harness/memory/lessons.md` only after a yes.
