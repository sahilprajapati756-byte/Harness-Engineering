# Example: résumé screener (a `repeating` harness)

This folder is what `/harness` builds for a recruiter who receives 15–20 applications a day for an
admissions advisor (sales) role. Every file here was produced by the six layers; the four résumés
in `inbox/` are fictional.

**See the result first:** open [`harness/reports/2026-12-20.html`](harness/reports/2026-12-20.html)
in a browser (or read the [Markdown version](harness/reports/2026-12-20.md)).

| Layer | Files |
|---|---|
| 1 Context | `CLAUDE.md` (harness section), `harness/context/brief.md`, `rules.md`, `good-example.md`, `harness/checks/scoring.json` |
| 2 Tools | `harness/tools.md`, `.claude/settings.json` (inbox read-only, no web, no deletes) |
| 3 Output | `harness/output/spec.md`, `harness/output/template.html`, `.claude/skills/screen-resumes/SKILL.md` |
| 4 Verification | `harness/checks/harness_kit.py`, `.claude/agents/verifier.md` |
| 5 Memory | `harness/memory/lessons.md`, `work-log.json`, `runs.jsonl` |
| 6 Automation | pending on purpose: manual runs come first |

## What the sample run shows

| Applicant | Result | Why it matters |
|---|---|---|
| Ananya Rao | Shortlist, 4.80 | Every score backed by a verbatim quote with numbers |
| Rohan Mehta | Maybe, 3.60 | The screener first gave C2 a 5 for "consistently exceeded targets". The verifier corrected it to 3 (no number), which moved him from Shortlist (4.10) to Maybe |
| Daniel Okafor | Not recommended, 1.90 | No sales experience: C1 = 1 rejects regardless of other strengths |
| Meera Iyer | Not recommended, 1.70 | The first draft quoted "exceeded quota by 40%", which is not in her résumé. The code check caught the invented quote |

Running `/screen-resumes` again reports **Nothing new**: the work log remembers the four files by content.

## Try it yourself

1. Copy this folder somewhere, rename `.gitignore.example` to `.gitignore`.
2. Delete `harness/runs/`, `harness/reports/`, `harness/work/` and the two files `harness/memory/work-log.json`
   and `runs.jsonl` to start fresh.
3. Open the folder in Claude Code (accept the trust prompt) and run `/screen-resumes`.

You need Python 3.8+ for the check kit.
