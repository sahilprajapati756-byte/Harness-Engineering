# Admissions team workspace

<!-- harness:start -->
## Harness: Résumé screener for admissions advisors

About 15–20 applications a day arrive for an admissions advisor (sales) role. Claude scores each
new résumé against the rubric, with quoted evidence, and prepares a daily report.

**The hiring manager makes every final decision. Claude prepares evidence and recommendations; it
never presents a recommendation as a hiring decision.**

### Where things are

| Path | What it is |
|---|---|
| `harness/context/brief.md` | The job, who the report is for, constraints |
| `harness/context/rules.md` | The six criteria and what earns 1, 3 or 5. Follow it exactly |
| `harness/context/good-example.md` | What strong evidence looks like, and what NOT to copy |
| `harness/checks/scoring.json` | Weights and decision rules, applied by the kit, never by hand |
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
5. Run `/screen-resumes` for the daily workflow instead of improvising the steps.

### Boundaries

- Never move, rename, edit or delete anything in `inbox/`.
- Never contact applicants, and never send résumé content to any website or service.
- Never change `harness/context/`, `harness/checks/scoring.json` or `harness/memory/lessons.md`
  during normal work. Policy changes go through `/calibrate` and need the hiring manager's approval.
<!-- harness:end -->
