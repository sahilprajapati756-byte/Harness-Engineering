# Checklist for one applicant result in the résumé screener

The verifier reads this first. It is what "checked" means in this project.

## How to review

Start fresh, read only, and look for proof. You may confirm. Review **one** result at a time, and read
only its result file, its source text, `harness/context/rules.md` and `harness/memory/lessons.md`.
(These lines are here so any reviewer can use this file, even without the plugin.)

Code has already checked that scores are 1, 3 or 5, that every quote exists in the résumé and that the
arithmetic is right. Judge what code cannot:

## Look at these

1. **Does each quote earn its score?** A real quote can support a weaker conclusion than claimed. Apply
   the level descriptions literally. Most likely over-scores here:
   - C1: lead generation or retail floor sales without closing a considered purchase is 3 at most.
   - C2: adjectives alone ("excellent results") are 1; a claim or recognition without a number or
     reference point ("consistently exceeded targets") is 3 at most; 5 needs a number with a reference
     point. This is the most common over-score.
   - C4: a buzzword in a skills list ("AI tools") is 1; a named course is 3; something built or used with
     a described result is 5.
   - C5: "excellent communication skills" is not evidence; polished prose is not evidence either.
   - C6: team achievements and lists of duties are 1; a named area of responsibility is 3.
2. **Missed evidence.** Correct a score only with a verbatim quote. In doubt, take the lower score.
3. **Omitted concerns.** Did the result pick only favourable evidence? List gaps, contradictions and
   claims worth checking.

## Never (escalate if you see it)

- A reason, summary or concern that relies on: name, gender, age, photo, marital status, religion, caste,
  nationality, college or school name, location.
- A recommendation presented as a hiring decision.

## Extra fields in the reply

Besides the usual fields, add:

```json
{
  "corrections": [{ "criterion": "C2", "from": 5, "to": 3, "evidence": ["<verbatim quote>"], "reason": "<rule-based reason>" }],
  "missed_concerns": [],
  "excluded_attribute_use": []
}
```
