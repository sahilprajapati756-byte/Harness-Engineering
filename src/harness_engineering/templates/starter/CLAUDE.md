# My harness

<!-- Replace every line marked TODO. Delete these comments when done. -->

TODO: one paragraph. What arrives, what you produce for whom, and who decides.
Example: "Inbound sales leads arrive as emails. We prepare a qualification scorecard
for the account executive, who decides whether to call."

You prepare evidence; a person decides. Never present a recommendation as a decision.

## Where things are

| Path | What it is | Who changes it |
|---|---|---|
| `context/brief.md` | What the work is and what a good result looks like | Your team |
| `context/rubric.md` | The criteria, what earns 1, 3 or 5, the evidence rules | Your team |
| `context/good-example.md` | One example of strong evidence, with details NOT to copy | Your team |
| `memory/calibration.md` | Approved lessons. Read before every run | Only `/calibrate`, after approval |
| `harness.json` | Criterion IDs, weights, allowed scores, decision rules | Your team |
| `inbox/` | Source files. **Read only.** | Nobody here |
| `work/text/` | Extracted text. Score and quote from this text | `harness-eng pending --extract` |
| `work/scorecards/<date>/` | One JSON scorecard per item | You, then `harness-eng check` |
| `reports/<date>.md` | The day's report | `harness-eng report` only |

## Scoring rules

1. Score each criterion with a value from `harness.json` → `scale.allowed`.
2. Every score above the minimum needs at least one **verbatim quote** from the item's
   text file. Never paraphrase and present it as a quote.
3. No evidence means the minimum score and an empty evidence list.
4. Between two plausible scores, choose the lower one.
5. TODO: list attributes that must never influence a score.
6. Never compute totals or recommendations yourself: `harness-eng` does that.
7. Apply every `active` lesson in `memory/calibration.md`.

## Boundaries

- Never move, edit or delete anything in `inbox/`.
- TODO: who must never be contacted, what must never be sent where.
- Never edit `context/`, `harness.json` or `memory/calibration.md` during a run.

## Commands

- `/run-harness`: the full procedure for new items.
- `/calibrate <report-date> <feedback>`: turn a disagreement into an approved rule.

If `harness-eng` is not found, use `python -m harness_engineering` with the same arguments.
