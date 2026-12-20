# The six layers

A **harness** is everything around a model that gives it the information, permissions,
procedure, checks, history and trigger it needs to do one particular job reliably.
Each layer below lists what the templates do and why, including where this project goes
further than a demo needs to.

## 1. Context: what counts as good work?

A job description says what the work is. It does not say how to judge an application. The
rubric does: criteria, weights, a fixed scale (1, 3, 5) and what earns each score.

- **Split into files people can maintain separately**: `context/jd.md`, `context/rubric.md`,
  `context/ideal-candidate.md`, and `CLAUDE.md` for rules every session starts with.
- **Machine-readable policy in `harness.json`**: weights and thresholds are data, so code can
  apply them. `harness-eng doctor` fails if the written rubric drops a criterion ID.
- **Examples with limits**: a model imitates whatever stands out in an example. The
  example file says which details are incidental (employer, city, tool) so it copies the
  standard of evidence, not the surface.
- **Lower when unsure; no evidence means the minimum.** These two rules remove most
  over-scoring.

## 2. Tool access: what can the system read or change?

Being able to list files proves retrieval works. It says nothing about what else is possible.

- `.claude/settings.json` **denies** edits to `inbox/`, `reports/` and the ledger, denies
  `rm`, `mv`, `curl`, `wget` and web access, and **asks** before any change to policy files.
  In a headless scheduled run nobody can approve, so "ask" means "no".
- The CLI only reads the inbox. Extracted text goes to `work/text/`.
- To use Google Drive or OneDrive, point `"inbox"` in `harness.json` at a synced folder.
  If you use a Drive connector instead, give it read-only scope on the inbox folder.

## 3. Output: what steps and deliverable repeat?

- **The skill** (`/screen-resumes`) fixes the order of operations: rules, new files,
  score each separately, check, review, report, record.
- **The report is rendered by code** (`harness-eng report`), so day five looks like day one
  and every number in it was computed, not written.

A well-formatted report can still contain a fabricated claim. That is the next layer's job.

## 4. Verification: how do we catch a plausible mistake?

Split by what each checker is good at:

| Check | Done by |
|---|---|
| Every criterion scored, on the allowed scale | `harness-eng check` |
| Scores above the minimum cite evidence | `harness-eng check` |
| Each quote exists in the source text | `harness-eng check` (normalises case, quotes, dashes, hyphenated line breaks; allows `...` between fragments in order) |
| Weighted total and decision band | `harness-eng check` (exact decimals) |
| A real quote actually supports the score | verifier agent |
| Omitted concerns, use of excluded attributes | verifier agent |
| Rule combinations the rubric does not cover | escalate to a person |

The verifier starts with a fresh context, gets only file paths (not the screener's
reasoning), has read-only tools, and is explicitly allowed to confirm. Corrections must quote
the source verbatim, and the corrected card is re-checked by code. Two agents can share a blind
spot, so "escalate" exists and the report flags it.

**Worked example.** C2 (performance) scored 5 for "consistently exceeded targets" gives a total
of 4.10 and *Shortlist*. The phrase is real but has no number, so the rubric says 3 at most.
At 3, C2 contributes 0.50 less: total 3.60, *Maybe*. One unsupported rating crossed a
decision boundary. `tests/test_harness.py` checks this exact case.

## 5. Memory: two different questions

**What work has already finished?** `memory/ledger.json` is keyed by a SHA-256 hash of each
file's bytes, not its name. Two people can both send `resume.pdf`, and a revised file can keep its
name. States: `new`, `revised` (same path, new content), `retry` (failed before), `duplicate`
(same content under another name) and `done`. Failed files stay eligible.

**What should change after a mistake?** This must not happen silently. `/calibrate` can only be
started by a person (`disable-model-invocation: true`). It diagnoses the disagreement, proposes
a **general** rule, waits for approval, appends it to `memory/calibration.md`, re-scores past
cases into `work/replay/`, and `harness-eng diff` shows every changed decision, including ones
nobody asked to change. Lessons are withdrawn, never deleted.

This changes what future runs read. It does not retrain the model.

## 6. Automation: what starts the work?

Only automate a procedure that already works by hand. Options:

- Claude Desktop scheduled task with the prompt `/screen-resumes` (computer on, app open).
- `scripts/run-daily.ps1` from Windows Task Scheduler, or `scripts/run-daily.sh` from cron;
  both run `claude -p` headless and log to `work/logs/`.

Before scheduling: open the folder interactively once and accept the trust prompt (Claude
Code ignores a project's `allow` rules until then), and give the scheduler a long-lived
credential (`claude setup-token` → `CLAUDE_CODE_OAUTH_TOKEN`, or an API key). Both failures
show up as a `failed` run, which is exactly why run outcomes are logged.

`harness-eng runlog show` distinguishes `reported`, `no_new`, `partial` and `failed`, so a
quiet inbox never looks the same as a broken connection.

## Adapting the design

| Use | What the system produces | What must be verified |
|---|---|---|
| Sales qualification | Handoff with the buyer's stated need and next step | The prospect actually said it |
| Customer support | Proposed resolution linked to an order | Policy covers the order; action is authorised |
| Content review | Claims that need evidence | Each citation supports the exact claim |
| Research assistance | Studies compared by method and outcome | Units, sample and conclusion match the paper |

Start from `harness-eng new starter <folder>`. Change one layer at a time, replay the same
fixed cases after each change, and only compare models once the remaining errors are about
understanding rather than missing context, wrong data or a broken workflow.
