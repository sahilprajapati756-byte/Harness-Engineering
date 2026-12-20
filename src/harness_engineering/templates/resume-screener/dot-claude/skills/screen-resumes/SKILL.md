---
name: screen-resumes
description: Screen new résumés in inbox/ against the rubric, have each scorecard independently verified, and write today's report. Use when asked to screen, review or process applications or résumés.
---

# Screen résumés

Follow these steps in order. Do not skip the checks, even for one file.
`harness-eng` is the project CLI; if it is not on PATH use `python -m harness_engineering`.

## 1. Load the rules

Read `CLAUDE.md`, `context/jd.md`, `context/rubric.md`, `context/ideal-candidate.md`
and `memory/calibration.md`. Run `harness-eng rules` to see weights and thresholds.

## 2. Find new work

```
harness-eng pending --extract --json
```

- If `count` is 0: run `harness-eng runlog add no_new --detail "inbox checked, nothing new"`,
  reply "No new applications." and **stop**.
- For each item with an `error`: run `harness-eng record <id> --status failed --note "<error>"`
  and list it in your final message. Do not score it.
- Note the `date` field. Today's scorecards go in `work/scorecards/<date>/`.

## 3. Score each résumé separately

For each pending item with a `text` file, read **only** that file (and the rules). Do not let
one applicant's wording influence another's. Write `work/scorecards/<date>/<id>.json`:

```json
{
  "item_id": "<id>",
  "label": "<applicant's name as written, for display only>",
  "source": "<path from pending>",
  "text": "<text path from pending>",
  "summary": "<one sentence, no personal details>",
  "scores": {
    "C1": { "score": 1, "evidence": ["<verbatim quote>"], "reason": "<why this score under the rubric>" }
  },
  "concerns": ["<what is missing or doubtful>"],
  "questions": ["<what to ask on the call>"]
}
```

Include all six criteria. See `context/scorecard.example.json` for a complete example.
Do not add a total or recommendation: the CLI computes them.

## 4. Mechanical check

```
harness-eng check work/scorecards/<date>/<id>.json --write --json
```

If the status is `fail`, fix only what the issues name:

- `quote_not_found`: find the exact words in the text file and copy them precisely.
  If the passage does not exist, remove the quote and lower the score to what the
  remaining evidence supports (1 if none).
- `missing_evidence`: quote the passage, or lower the score to 1.
- `invalid_score` / `missing_score`: use 1, 3 or 5 for every criterion.

Re-run the check. After two failed attempts, leave the file as is: the report will list it
under "Needs attention" for a person.

## 5. Independent review

For every scorecard that passed, use the **verifier** agent, one scorecard per call, giving it
only these paths: the scorecard, its text file, `context/rubric.md`, `memory/calibration.md`.
Do not pass your reasoning or opinions about the applicant.

Store the verifier's JSON verdict in the scorecard as `"review"`. Then:

- `confirm`: nothing else to do.
- `correct`: apply each correction to `scores` (score, evidence, reason), keep the original
  values under `"review"."corrections"`, and run step 4 again. Do not argue with the
  correction; if you believe it is wrong, set the verdict to `escalate` and explain in `notes`.
- `escalate`: leave the scores, the report will flag it for a person.

Add any `missed_concerns` to `concerns`.

## 6. Report and record

```
harness-eng report --json
```

Then, for every item that has a scorecard: `harness-eng record <id> --status done --report <report path>`.

Finally log the outcome:

```
harness-eng runlog add reported --detail "<n> screened" --count screened=<n> --count failed=<n>
```

Use `partial` instead of `reported` if any file failed or needs attention. If something broke
part-way (for example the CLI errors), log `failed` with the error in `--detail` and stop.

## 7. Reply

Give the report path, the number screened, how many in each recommendation, and anything
that needs a person (failed files, check failures, escalations). Do not restate every score.
