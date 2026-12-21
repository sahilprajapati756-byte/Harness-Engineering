---
name: {{job-command}}
description: Do one task in this project the standard way - plan, change, prove it works, get an independent review, and report in the fixed format. Use for any feature, fix or change request in {{project}}.
argument-hint: "<what to do>"
---

# {{Job title}}

Task: `$ARGUMENTS`

## 1. Load the rules

Read `CLAUDE.md`, `harness/context/rules.md` (definition of done, conventions, never-touch list),
`harness/memory/decisions.md` and `harness/memory/lessons.md` (apply every `active` lesson).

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
{{list the exact commands, e.g.}}
- `{{test command}}`
- `{{lint / type check command}}`
- `{{build command}}`
Fix failures you caused. Record each command and its result for the summary. Never claim a check
passed without running it.

## 5. Independent review

Use the **verifier** agent with: the task text, the list of changed files (or `git diff`), and the
paths `harness/context/rules.md` and `harness/memory/lessons.md`. Do not pass your reasoning.

- `confirm`: continue.
- `correct`: make the requested fixes, re-run step 4, and note them in the summary.
- `escalate`: stop and tell {{decider}} what the verifier found.

## 6. Report

Write the task summary exactly as `harness/output/spec.md` describes
({{in the reply / in harness/reports/<date>-<slug>.md / as the pull request description}}).

## 7. Remember

If you made a decision a future session should know (chose a library, a pattern, a trade-off),
append it to `harness/memory/decisions.md`: date, decision, reason, files. Do not record routine work.
