---
name: {{job-command}}
description: {{One sentence: what it does to new items and what it produces}}. Use whenever the person wants {{items}} {{screened / qualified / triaged / reviewed}}, even without typing a command.
---

# {{Job title}}

Follow every step in order, for every item, every time. Do not skip the checks.
`KIT` below means `{{python}} harness/checks/harness_kit.py`.

## 1. Load the rules

Read `CLAUDE.md`, `harness/context/brief.md`, `harness/context/rules.md`,
`harness/context/good-example.md`, `harness/output/spec.md` and `harness/memory/lessons.md`
(apply every lesson whose status is `active`).
<!-- scoring only --> Run `KIT rules` to see the weights and decision rules.

## 2. Find new work

{{Choose one and delete the other:}}
- Local or synced folder: run `KIT pending --extract --json`.
- Connected tool ({{tool}}): list items in {{location}}; for each, save its text to
  `harness/work/text/<id>.txt` where `<id>` is the first 12 characters of the SHA-256 of the item's
  content, then run `KIT pending --extract --json` on that folder.

- If nothing is pending: run `KIT runlog add no_new --detail "checked, nothing new"`, reply
  "Nothing new." and **stop**.
- Items that could not be read: `KIT record <id> --status failed --note "<reason>"`; list them in
  your final reply. Do not guess their content.
- Note the `date`. Results for this run go in `harness/runs/<date>/`.

## 3. Judge each item on its own

For each pending item, read only its text file and the rules. Never let one item's wording affect
another. Write `harness/runs/<date>/<id>.json`:

```json
{
  "item_id": "<id>",
  "label": "<short display name>",
  "source": "<path or link>",
  "text": "harness/work/text/<id>.txt",
  "summary": "<one sentence, no excluded attributes>",
  "scores": {
    "{{ID}}": { "score": 1, "evidence": ["<verbatim quote>"], "reason": "<why, under the rules>" }
  },
  "concerns": [],
  "questions": []
}
```

Include every criterion. Do not write totals or recommendations: the kit computes them.

## 4. Code check

`KIT check harness/runs/<date>/<id>.json --write --json`

If it fails, fix only what the issues name:
- `quote_not_found`: copy the exact words from the text file. If they do not exist, remove the
  quote and lower the score to what the remaining evidence supports.
- `missing_evidence`: quote the passage, or use the lowest score.
- `invalid_score` / `missing_score`: use an allowed score for every criterion.
After two failed attempts leave it: the report lists it under "Needs attention".

## 5. Independent review

For each item that passed, start the **verifier** agent (`harness-engineering:verifier`) with only these
paths: the result file, its text file, `harness/checks/checklist.md`, `harness/context/rules.md`,
`harness/memory/lessons.md`. Never pass your own reasoning. If that agent is not available, give the same
paths to another read-only agent and tell it to follow the checklist.

Save its JSON reply in the result file as `"review"`. Then:
- `confirm`: done.
- `correct`: apply each correction exactly, keep the originals in `review.corrections`, run step 4 again.
  If you believe a correction is wrong, set the verdict to `escalate` and explain in `notes`.
- `escalate`: leave it; the report flags it for {{decider}}.
Add any `missed_concerns` to `concerns`.

## 6. Report, record, log

1. `KIT report --date <date> --json` → writes `harness/reports/<date>.{{html|md}}` from
   `harness/output/template.{{html|md}}`.
2. For every item with a result: `KIT record <id> --status done --report <report path>`.
3. `KIT runlog add reported --detail "<n> processed" --count processed=<n> --count failed=<n>`
   (`partial` if anything failed or needs attention; `failed` with the error if a step broke).

## 7. Reply

The report path, how many items, how many in each recommendation, and anything that needs
{{decider}}: failed files, check failures, escalations. Do not repeat every score.

If the person corrects a judgement that could happen again, suggest one general lesson and ask "Shall I
remember this?" `/calibrate` then shows what it would change in past results. Save nothing without a yes.
