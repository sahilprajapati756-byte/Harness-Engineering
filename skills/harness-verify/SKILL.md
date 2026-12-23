---
name: harness-verify
description: Layer 4 of a harness. Writes the project's checklist, sets up exact code checks, and has the plugin's independent verifier do its first real job - comparing the harness with what the person actually said - before it is called active. Use when building or redoing the verification layer, or when mistakes get through.
---

# Layer 4 · Verification: the pit wall

The driver cannot see everything from the cockpit. If the same Claude that did the work also checks it, it
will mostly agree with itself. The plugin ships one independent, read-only checker, the agent
`harness-engineering:verifier`. This layer teaches it your project and **puts it to work once**, so
"active" means it has really run.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md`, `harness/state.json`,
`harness/context/*`, `harness/tools.md`, `harness/output/spec.md` and
`.claude/skills/<job_command>/SKILL.md`. Layers 1 to 3 must be done. This layer asks no questions unless
the verifier finds something only the person can answer.

## 1. Split the checks

| If the check is… | It is done by |
|---|---|
| exact (arithmetic, thresholds, allowed values, a quote exists, tests pass) | code |
| a judgement (is this what was asked, does this proof hold, what was missed) | the verifier |
| not covered by any rule | the person |

## 2. Code checks

**`repeating` projects:**

1. Find Python: try `python3 --version`, then `python --version` (3.8+). Store the working
   command as `"python"` in `state.json`.
2. Copy the kit into the project with its own command, from the project root:
   `<python> "${CLAUDE_PLUGIN_ROOT}/kit/harness_kit.py" install`. Do not retype it. Only if that command is
   refused, Read the plugin file and Write `harness/checks/harness_kit.py`. It handles the work log, run log,
   quote checks, reports and, when `scoring` is true, weighted scores and decision bands.
3. If `scoring` is true, make sure `harness/checks/scoring.json` exists and matches
   `harness/context/rules.md` (same IDs, same scale). Then run `<python> harness/checks/harness_kit.py doctor`
   and fix anything it reports.
   **Rules that are not scores** (routing, categories, "urgent only if…", "amount above X goes to
   the manager"): the kit cannot express them. Write a small project-specific script,
   `harness/checks/rules_check.py`, standard library only, that re-derives every rule-based field
   from the result and the quotes and fails when they disagree. Give it planted-mistake test files in
   `harness/checks/selftest/` and run them in step 3. Keep each rule traceable to a line in `rules.md`.
4. If PDFs arrive, run `<python> -c "import pypdf"`. If it fails, tell the person:
   `pip install pypdf` (needed only for PDFs).
5. No Python available: tell the person exact checks need Python 3 (link: python.org/downloads)
   and that until then the verifier also re-checks totals and quotes, which is less reliable.
   Set `"python": null` in `state.json` and adjust the job skill to say so.

**`build` projects:** the project's own commands: tests, lint, type check, build. If the project exists, run
each once now and tell the person about any that fail or are missing. In an empty project nothing can run
yet: write the commands you will use and mark them "from stage 1". A check that cannot be run is not a check.

## 3. The checklist

Write `harness/checks/checklist.md` from
`${CLAUDE_PLUGIN_ROOT}/skills/harness-verify/templates/checklist-build.md` or
`${CLAUDE_PLUGIN_ROOT}/skills/harness-verify/templates/checklist-repeating.md`. Fill it from their answers:

- what the customer expects most, as yes/no questions;
- everything on the "must never happen" list;
- everything that "went wrong so far" in an existing project;
- the most likely over-judgement or shortcut for each rule;
- what waits for someone else's confirmation.

Every line must be something a stranger could check. "Good quality" is not; "the total equals the sum of the
lines" is.

For `repeating` projects with the kit, also prove that a planted mistake is caught:
`<python> harness/checks/harness_kit.py selftest <one real item or its text file>`. It invents a quote in
memory, so there is nothing to clean up.

## 4. The verifier's first job

Start the agent `harness-engineering:verifier` and wait for its answer. Give it exactly this:

> Setup check. Compare the harness in this project with what the person said in
> `harness/context/answers.md`. Report anything lost, changed, invented or contradictory.

- `confirm`: go on.
- `correct`: fix the findings in the harness files, then ask it **once** more: "Check again whether your
  `must` findings are fixed." Fix what is left and go on. Two rounds are the limit; findings marked
  `should` never need another round.
- `escalate`, or a finding only the person can answer: ask them that one question, fix, and go on.

The plugin notes that the verifier ran in `harness/checks/verifier-active.txt`. Never write that file
yourself. If it does not appear after a verdict, say so honestly and check the plugin's hooks with `/hooks`.
If the agent does not exist in this session, the plugin is not fully loaded: ask the person to run
`/reload-plugins`, then continue here.

## 5. Tell them what it found

Only now, in two or three lines, with the real result:

```
✅ 4 of 6 · Verification: the verifier is active.
It compared the setup with your answers and found <2 gaps, which I fixed: …  /  no gaps>.
From now on it checks <the thing they care about most> before I say something is done.
```

Set `layers.verification = "done"`.
