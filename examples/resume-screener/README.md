# Example: résumé screener (a `repeating` harness)

This folder shows what a finished harness looks like for a recruiter who receives 15–20 applications a
day for an admissions advisor (sales) role. It was written by hand as a reference, and the four résumés
in `inbox/` are fictional.

**See the result first:** open [`harness/reports/2026-12-20.html`](harness/reports/2026-12-20.html)
in a browser (or read the [Markdown version](harness/reports/2026-12-20.md)).

| Layer | Files |
|---|---|
| 1 Context | `CLAUDE.md` (harness section), `harness/context/answers.md`, `brief.md`, `rules.md`, `good-example.md`, `harness/checks/scoring.json` |
| 2 Tools | `harness/tools.md`, `.claude/settings.json` (inbox read-only, no web, no deletes) |
| 3 Output | `harness/output/spec.md`, `harness/output/template.html`, `.claude/skills/screen-resumes/SKILL.md` |
| 4 Verification | `harness/checks/harness_kit.py`, `harness/checks/checklist.md` (used by the plugin's verifier) |
| 5 Memory | `harness/memory/lessons.md`, `work-log.json`, `runs.jsonl` |
| 6 Automation | skipped for now, on purpose: trusted manual runs come first |

## What the sample results show

The scores and reviewer verdicts below were written by hand to illustrate the format; they are not output
from a model. The totals, recommendations and quote checks come from running the check kit on them.

| Applicant | Result | Why it matters |
|---|---|---|
| Ananya Rao | Shortlist, 4.80 | Every score backed by a verbatim quote with numbers |
| Rohan Mehta | Maybe, 3.60 | Shows a verifier correction: C2 goes from 5 to 3 because "consistently exceeded targets" has no number, which moves him from Shortlist (4.10) to Maybe |
| Daniel Okafor | Not recommended, 1.90 | No sales experience: C1 = 1 rejects regardless of other strengths |
| Meera Iyer | Not recommended, 1.70 | Little evidence in the résumé, so low scores. Add a quote that isn't in it, such as "exceeded quota by 40%", and the code check rejects the result |

Running `/screen-resumes` again reports **Nothing new**: the work log remembers the four files by content.

## Try it yourself

1. Copy this folder somewhere, rename `.gitignore.example` to `.gitignore`.
2. Delete `harness/runs/`, `harness/reports/`, `harness/work/` and the two files `harness/memory/work-log.json`
   and `runs.jsonl` to start fresh.
3. Open the folder in Claude Code with this plugin installed, accept the trust prompt, and say "screen the
   new applications" (or run `/screen-resumes`).

You need Python 3.8+ for the check kit.
