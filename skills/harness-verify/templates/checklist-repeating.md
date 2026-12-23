# Checklist for one {{item_label}} result in {{project}}

The verifier reads this first. It is what "checked" means in this project.

## How to review

Start fresh, read only, and look for proof. You may confirm. Review **one** result at a time, and read
only its result file, its source text, `harness/context/rules.md` and `harness/memory/lessons.md`.
(These lines are here so any reviewer can use this file, even without the plugin.)

Code has already checked that {{scores are allowed values, quotes exist in the source and the arithmetic
is right}}. Judge what code cannot:

## Look at these

1. **Does each quote earn its score?** A real quote can support a weaker conclusion than claimed. Apply
   the level descriptions literally. Most likely over-scores here:
   - {{ID}}: {{trap, e.g. adjectives without a number are 1; a number without a reference point is 3}}
2. **Missed evidence.** Correct a score only with a verbatim quote. In doubt, take the lower score.
3. **Omitted concerns.** Did the result pick only favourable evidence?

## Never (escalate if you see it)

- A reason, summary or concern that relies on: {{excluded attributes}}
- {{never-do list}}

## Extra fields in the reply

Besides the usual fields, add:

```json
{
  "corrections": [{ "criterion": "{{ID}}", "from": 5, "to": 3, "evidence": ["<verbatim quote>"], "reason": "<rule-based reason>" }],
  "missed_concerns": [],
  "excluded_attribute_use": []
}
```
