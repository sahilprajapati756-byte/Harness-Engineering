---
name: {{job-command}}
description: The standard way to work in {{project}} - plan, build one small stage, prove it works, get an independent review, and show the result. Use for EVERY request that adds, changes, fixes or builds something here, even when the person does not type a command, for example "add a login page", "start building" or "it looks wrong".
argument-hint: "[what to do]"
---

# {{Job title}}

The request: `$ARGUMENTS`, or what the person just said. If they said "start" or "yes, build it", it is the
goal in `harness/state.json` and the next stage in `harness/output/spec.md`.

## 1. Load the rules

Read `CLAUDE.md`, `harness/context/rules.md`, `harness/output/spec.md`, `harness/checks/checklist.md`,
`harness/memory/decisions.md` and `harness/memory/lessons.md` (apply every `active` lesson).
Look around with Glob, Grep and Read, not shell commands: they need no approval from the person.

## 2. Plan small

- Say in one line what you will do. If it could mean two different things, ask one short question with
  suggested answers first.
- **One stage at a time.** If the request is bigger than one stage, do only the next stage from `spec.md`.
  Something new that is not in the stages: add it to the list and say where it fits.
- **Changed goal?** If the request contradicts `brief.md` or `spec.md`, say so, get a yes, and update only
  the harness files it touches before you build.
- If the plan touches the never list, stop and ask.

## 3. Build

The smallest thing that does the stage well, in the look they chose. Nothing extra. Mark sample data as sample
data. Anything still waiting for confirmation (`waiting_for` in `state.json`) stays visibly marked as a draft.
Add or update a test for logic that must be right.

## 4. Prove it

Run every check in `harness/checks/checklist.md` that applies to this stage:
{{list the exact commands; write "from stage 1" where nothing exists yet}}

Then **use it the way the person will**: open the page, click through the main action, run the command. Fix
what you broke. Keep each check and its real result for the summary. Never claim a check you did not run.

## 5. Independent review

Start the **verifier** agent (`harness-engineering:verifier`) and wait for it. Give it only: the request in the
person's words, the stage, the list of changed files (also in `harness/work/unreviewed.txt`), and the path
`harness/checks/checklist.md`. Do not pass your reasoning. If that agent is not available, give the same to
another read-only agent and tell it to follow the checklist.

- `confirm`: go on.
- `correct`: fix every `must`, run step 4 again, and have it checked once more. After two rounds, stop and
  show the person what is still open.
- `escalate`: stop and ask {{decider}}, in plain words.

The plugin keeps `harness/work/unreviewed.txt` and clears it after a verdict. Only read it; never write or clear
it, by any means.

If you add commands or folders the checklist does not know yet, suggest the new checklist line to the person.

## 6. Show it

Use `harness/output/template.md`. Keep it short and in their words: **asked → built → proof**, how to open or
try it, what is not done yet, and the verifier's verdict. After the last stage of the {{demo / pilot / full app}},
show the same for the whole goal.

End with one question: what to do next ("Shall I go on with stage 2: …?"). **Wait for the yes** before the next
stage, unless they told you to continue without asking.

## 7. Remember

- Update `updated` and, in `spec.md`, which stage is finished.
- A choice a future session must know (a library, a pattern, a trade-off): add it to
  `harness/memory/decisions.md`. Not routine work.
- If the person corrected a mistake that could happen again, suggest one general lesson and ask "Shall I
  remember this?" Save it to `harness/memory/lessons.md` only after a yes.
