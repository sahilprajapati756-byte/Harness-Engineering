# tasks-api

Node.js 20 + Express 4 + PostgreSQL 16. Source in `src/`, tests in `test/` (Vitest + Supertest).

<!-- harness:start -->
## Harness: tasks-api

A small REST API that teams use to track tasks. Claude implements features and fixes on request.

**Priya (tech lead) reviews and merges every change. Claude never merges, pushes or deploys.**

### How to work here

**For every request that changes or produces something, follow `.claude/skills/do-task/SKILL.md`. The person
does not have to type a command.** "Add a status filter" is enough. Simple questions need no workflow.

- Nothing is "done" until the verifier has checked it (`harness-engineering:verifier`, using
  `harness/checks/checklist.md`). If it was not checked, say so.
- When the person corrects a mistake that could happen again, fix it, then suggest **one** general lesson
  and ask "Shall I remember this?" Write it to `harness/memory/lessons.md` only after a yes.
- If the goal changes, update only the harness files it touches and say which.

### Where things are

| Path | What it is |
|---|---|
| `harness/context/brief.md` | What the API is for and who uses it |
| `harness/context/rules.md` | Definition of done, conventions, never-touch list. Follow it exactly |
| `harness/context/good-example.md` | A model change, and what not to copy from it |
| `harness/tools.md` | Tools and limits |
| `harness/output/spec.md` | The task summary format |
| `harness/checks/checklist.md` | What the verifier checks |
| `harness/memory/decisions.md` | Decisions already made. Do not undo them without asking |
| `harness/memory/lessons.md` | Approved lessons. Apply every `active` one |

### Rules

1. Every claim in a task summary points to proof: a test name and result, a command and its output, or a file and line.
2. The smallest change that does the task. No drive-by refactors.

### Boundaries

- Never edit `.env*`, `migrations/` or `.github/workflows/` without asking.
- Never push, merge, deploy or run anything against the production database.
- `harness/context/`, `harness/checks/` and `harness/memory/lessons.md` are policy. Change them only with
  Priya's yes, never quietly during a task.
<!-- harness:end -->
