# Admissions team workspace

<!-- harness:start -->
## Harness: Résumé screener for admissions advisors

About 15–20 applications a day arrive for an admissions advisor (sales) role. Claude scores each
new résumé against the rubric, with quoted evidence, and prepares a daily report.

**The hiring manager makes every final decision. Claude prepares evidence and recommendations; it
never presents a recommendation as a hiring decision.**

### How to work here

**For every request that changes or produces something, follow `.claude/skills/screen-resumes/SKILL.md`. The person
does not have to type a command.** "Check the new applications" is enough. Simple questions need no workflow.

- Nothing is "done" until the verifier has checked it (`harness-engineering:verifier`, using
  `harness/checks/checklist.md`). If it was not checked, say so.
- When the person corrects a mistake that could happen again, fix it, then suggest **one** general lesson
  and ask "Shall I remember this?" Write it to `harness/memory/lessons.md` only after a yes.
- If the goal changes, update only the harness files it touches and say which.

### Where things are

| Path | What it is |
|---|---|
| `harness/context/brief.md` | The job, who the report is for, constraints |
| `harness/context/rules.md` | The six criteria and what earns 1, 3 or 5. Follow it exactly |
| `harness/context/good-example.md` | What strong evidence looks like, and what NOT to copy |
| `harness/checks/scoring.json` | Weights and decision rules, applied by the kit, never by hand |
| `harness/checks/checklist.md` | What the verifier checks |
| `harness/tools.md` | Connected tools and their limits |
| `harness/output/spec.md` | The report format. Every run uses it unchanged |
| `harness/memory/lessons.md` | Approved lessons. Apply every `active` one |
| `inbox/` | Incoming résumés. **Read only** |

### Rules

1. Every score above 1 quotes the résumé verbatim. No quote, no score.
2. Between two plausible scores, choose the lower one.
3. Never use name, gender, age, photo, marital status, religion, caste, nationality, college or
   school name, or location.
4. Never compute totals or recommendations yourself: `python harness/checks/harness_kit.py` does.

### Boundaries

- Never move, rename, edit or delete anything in `inbox/`.
- Never contact applicants, and never send résumé content to any website or service.
- `harness/context/`, `harness/checks/` and `harness/memory/lessons.md` are policy. Change them only with
  the hiring manager's yes, never quietly during normal work.
<!-- harness:end -->
