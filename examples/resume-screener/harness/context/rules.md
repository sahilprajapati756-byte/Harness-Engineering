# Rubric

Scores are **1, 3 or 5**. Weights and decision rules live in `harness/checks/scoring.json`
(run `python harness/checks/harness_kit.py rules` to see them). This file says what earns each score.

**Evidence rule.** A score of 3 or 5 needs a verbatim quote from the résumé text.
No quote means a score of 1. Between two plausible scores, take the lower one.

## C1 · Relevant sales experience (25%)

Did the person sell something customers deliberate over before buying?

- **5**: Two or more years selling a considered purchase (education, insurance, property,
  financial products, B2B services) with responsibility for closing.
- **3**: Some sales or counselling experience, but transactional (retail floor, telesales
  of low-cost items), short, or support-only (lead generation without closing).
- **1**: No sales experience, or only a claim with nothing behind it.

## C2 · Demonstrated performance (25%)

Can we identify a measurable result, and what it was measured against?

- **5**: A number with a reference point: "120% of quarterly target", "ranked 2nd of 40",
  "conversion rose from 8% to 14%".
- **3**: A concrete achievement without a reference point ("closed 60 enrolments"), or
  recognition such as an award whose basis is unclear.
- **1**: Only adjectives: "consistently exceeded targets", "top performer", "excellent results".

A claim of success without a number is a 3 at most, and usually a 1. This is the single
most common over-score: check it twice.

## C3 · Customer experience (15%)

Who bought from this person, and how close is that to students and parents?

- **5**: Direct work with students, parents, or consumers making a similar
  high-stakes personal decision.
- **3**: Direct customer-facing work with a different audience (businesses, retail shoppers).
- **1**: No direct customer contact described.

## C4 · Curiosity about AI (15%)

What action demonstrates the interest? Saying "passionate about AI" is not an action.

- **5**: Built, used or taught something with AI tools and describes what they did with it.
- **3**: A course, certificate, or specific tool named as part of their work.
- **1**: Nothing, or only a buzzword in a skills list.

## C5 · Communication (10%)

What evidence supports the assessment of how they communicate?

- **5**: Evidence of communication as part of the job: training others, presenting,
  writing content, handling escalations, multilingual counselling.
- **3**: Customer-facing role where communication is implied, or a clear, well-organised
  résumé with specific statements.
- **1**: Nothing beyond "good communication skills".

Do not reward polished prose for its own sake, and do not penalise imperfect English
when the content is specific.

## C6 · Ownership (10%)

What responsibility did this person personally take?

- **5**: Started, fixed or ran something themselves: a process, a territory, a team, a project,
  with the outcome described.
- **3**: Named responsibility for a defined area ("handled the Pune territory").
- **1**: Only team achievements, or duties without any personal responsibility.

## Never score on

Name, gender, age, photo, marital status, religion, caste, nationality, college or school
name, location, or employment gaps by themselves. If a criterion can only be judged
using one of these, score it 1 and add a question for the call instead.
