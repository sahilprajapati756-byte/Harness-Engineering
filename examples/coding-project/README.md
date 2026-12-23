# Example: coding project (a `build` harness)

What `/harness` adds to an existing codebase: a small task-tracking web API (Node.js, Express,
PostgreSQL). It was written by hand as a reference. The application code is not included; these are the
files the harness adds.

| Layer | Files |
|---|---|
| 1 Context | `CLAUDE.md` (harness section), `harness/context/answers.md`, `brief.md`, `rules.md` (definition of done, conventions, never-touch list), `good-example.md` |
| 2 Tools | `harness/tools.md`, `.claude/settings.json` (tests and lint allowed; push, deploy, migrations and `.env` blocked) |
| 3 Output | `harness/output/spec.md`, `harness/output/template.md`, `.claude/skills/do-task/SKILL.md` |
| 4 Verification | `harness/checks/checklist.md`, used by the plugin's verifier (re-runs the checks, compares the change with the request) |
| 5 Memory | `harness/memory/decisions.md`, `harness/memory/lessons.md` |
| 6 Automation | skipped: work starts from a person's request |

A task starts with a normal message ("add a status filter") and ends with a summary in the same format:
see [`harness/reports/2026-12-21-due-date-filter.md`](harness/reports/2026-12-21-due-date-filter.md)
(an illustrative summary, not output from a real run).
