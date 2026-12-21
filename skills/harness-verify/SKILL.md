---
name: harness-verify
description: Layer 4 of a harness. Builds the project's verification from layers 1-3 - exact code checks (via the optional kit or the project's own test commands) plus a personalised, read-only verifier agent with a fresh context - and proves the checks catch a planted mistake. Use when building or redoing the verification layer.
---

# Layer 4 · Verification — the pit wall

The driver cannot see everything from the cockpit. Engineers on the pit wall watch telemetry, lap
times and tyre temperatures, and say when something is wrong. If the same Claude that did the work
also checks it, it will mostly agree with itself. This layer adds an independent checker, and
hands anything exact to code.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md`, `harness/state.json`,
`harness/context/*`, `harness/tools.md`, `harness/output/spec.md` and the job skill in
`.claude/skills/<job_command>/SKILL.md`. Layers 1–3 must be done. This layer asks no questions;
it shows a summary at the end.

## 1. Split the checks: code vs judgement

| If the check is… | It is done by |
|---|---|
| exact (arithmetic, thresholds, allowed values, a quote exists, a file was already processed, tests pass) | code |
| a judgement (does this real quote earn this score, is this change what was asked, what was missed) | the verifier agent |
| not covered by any rule | escalated to the person |

Write the list for this project before building anything.

## 2. Code checks

**`repeating` projects:**

1. Find Python: try `python3 --version`, then `python --version` (3.8+). Store the working
   command as `"python"` in `state.json`.
2. Copy `${CLAUDE_PLUGIN_ROOT}/kit/harness_kit.py` to `harness/checks/harness_kit.py` (Read the
   plugin file, Write the project copy; don't use a shell copy). It handles the work log, run log,
   quote checks, reports and, when `scoring` is true, weighted scores and decision bands.
3. If `scoring` is true, make sure `harness/checks/scoring.json` exists and matches
   `harness/context/rules.md` (same IDs, same scale). Then run `<python> harness/checks/harness_kit.py doctor`
   and fix anything it reports.
   **Rules that are not scores** (routing, categories, "urgent only if…", "amount above X goes to
   the manager"): the kit cannot express them. Write a small project-specific script,
   `harness/checks/rules_check.py`, standard library only, that re-derives every rule-based field
   from the result and the quotes and fails when they disagree. Give it planted-mistake test files in
   `harness/checks/selftest/` and run them in step 4. Keep each rule traceable to a line in `rules.md`.
4. If PDFs arrive, run `<python> -c "import pypdf"`. If it fails, tell the person:
   `pip install pypdf` (needed only for PDFs).
5. No Python available: tell the person exact checks need Python 3 (link: python.org/downloads)
   and that until then the verifier also re-checks totals and quotes, which is less reliable.
   Set `"python": null` in `state.json` and adjust the job skill to say so.

**`build` projects:** the code checks are the project's own commands from the definition of done
(tests, lint, type check, build). Run each once now. If one does not exist or does not work, tell
the person; a definition of done that cannot be run is not a check.

## 3. The verifier agent

Write `.claude/agents/verifier.md` from
`${CLAUDE_PLUGIN_ROOT}/skills/harness-verify/templates/verifier-repeating.md` or
`verifier-build.md`. Personalise it:

- the exact criteria or standards from `rules.md`, with the most likely over-judgement for each
  (e.g. "an unmeasured claim like 'consistently exceeded targets' is not a 5");
- the excluded attributes and never-do list from the context;
- what the output must contain, from `spec.md`;
- the tools: **read-only** (`Read, Grep, Glob`, plus `Bash` only for build projects so it can run
  tests; never Edit or Write).

Keep these rules in every verifier, unchanged:
- It starts fresh and is given file paths, never the worker's reasoning.
- **It is allowed to confirm.** A checker that must always find a problem will invent one.
- Corrections must carry their own evidence, exactly like the original work.
- When the rules do not cover the case, it escalates instead of guessing.

## 4. Prove it works

Plant one known mistake and show it is caught:

- `repeating`: create `harness/work/selftest.json`, a copy of a valid result with one invented quote,
  run `<python> harness/checks/harness_kit.py check harness/work/selftest.json --source <its text file>`,
  confirm it reports `quote_not_found`, then delete the self-test file.
- `build`: confirm the test command fails when it should (for example, run it on the current code
  and report the result; do not break the person's code to prove it).

## 5. Show the summary and finish

Two short lines for the person, for example:

```
Code checks: every quote exists in the source, scores are 1/3/5, totals and recommendations are computed from scoring.json.
Verifier: checks each quote really earns its score, looks for missed red flags and any use of name, age or college; it may confirm.
```

Set `layers.verification = "done"`.
