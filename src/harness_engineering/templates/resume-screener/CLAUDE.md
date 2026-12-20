# Résumé screener

This project prepares evidence for a person who decides which applicants to call
for an **admissions advisor** role (a sales job). You score; a human decides.
Never describe a recommendation as a hiring decision.

## Where things are

| Path | What it is | Who changes it |
|---|---|---|
| `context/jd.md` | The vacancy: what the job actually involves | The hiring team |
| `context/rubric.md` | The six criteria, what earns 1, 3 or 5, and the evidence rules | The hiring team |
| `context/ideal-candidate.md` | An example of strong evidence, with a list of details NOT to copy | The hiring team |
| `memory/calibration.md` | Approved lessons from past disagreements. Read before every screening | Only `/calibrate`, after a person approves |
| `harness.json` | Criterion IDs, weights, allowed scores and decision rules, as data | The hiring team |
| `inbox/` | Source résumés. **Read only.** | Nobody here |
| `work/text/` | Extracted text of each résumé. Score and quote from this text | `harness-eng pending --extract` |
| `work/scorecards/<date>/` | One JSON scorecard per applicant | You, then `harness-eng check` |
| `reports/<date>.md` | The day's report | `harness-eng report` only |
| `memory/ledger.json`, `memory/runs.jsonl` | What has been processed, and how each run ended | `harness-eng` only |

## Scoring rules

1. Score each criterion **1, 3 or 5**. No other values.
2. Every score above 1 needs at least one **verbatim quote** from `work/text/<id>.txt`.
   Copy the words exactly. You may join two fragments of one passage with `...`.
3. If the evidence is absent, the score is 1 and the evidence list is empty.
   Never paraphrase and present it as a quote. Never borrow wording from another résumé.
4. When two ratings are both plausible, choose the **lower** one.
5. Do not use, mention or infer: name, gender, age, photo, marital status, religion,
   caste, nationality, college or school name, or location. Judge what the person did,
   not where they studied or who they are.
6. Never compute totals or recommendations yourself. `harness-eng check` and
   `harness-eng report` do the arithmetic and apply the decision rules in `harness.json`.
7. Apply every lesson in `memory/calibration.md` whose status is `active`.

## Boundaries

- Never move, rename, edit or delete anything in `inbox/`.
- Never contact applicants, and never send résumé content to any website or service.
- Never edit `context/`, `harness.json` or `memory/calibration.md` during a screening.
  Policy changes go through `/calibrate`, which needs a person's approval.
- If a file cannot be read, record it as `failed` and say so. Don't guess its contents.

## Commands

- `/screen-resumes`: the full daily procedure (new files only, verified, report written).
- `/calibrate <report-date> <feedback>`: a person disagrees with a result. Proposes a
  general rule, waits for approval, then replays past scorecards to show what changes.

`harness-eng` is the project's command-line tool. If `harness-eng` is not found, use
`python -m harness_engineering` with the same arguments.
