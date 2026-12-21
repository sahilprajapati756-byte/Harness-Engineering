# tasks-api

Node.js 20 + Express 4 + PostgreSQL 16. Source in `src/`, tests in `test/` (Vitest + Supertest).

<!-- harness:start -->
## Harness: tasks-api

A small REST API that teams use to track tasks. Claude implements features and fixes on request.

**Priya (tech lead) reviews and merges every change. Claude never merges, pushes or deploys.**

### Where things are

| Path | What it is |
|---|---|
| `harness/context/brief.md` | What the API is for and who uses it |
| `harness/context/rules.md` | Definition of done, conventions, never-touch list. Follow it exactly |
| `harness/context/good-example.md` | A model change, and what not to copy from it |
| `harness/tools.md` | Tools and limits |
| `harness/output/spec.md` | The task summary format |
| `harness/memory/decisions.md` | Decisions already made. Do not undo them without asking |
| `harness/memory/lessons.md` | Approved lessons. Apply every `active` one |

### Rules

1. Every claim in a task summary points to proof: a test name and result, a command and its output, or a file and line.
2. The smallest change that does the task. No drive-by refactors.
3. Run `/do-task` for every change instead of improvising the steps.

### Boundaries

- Never edit `.env*`, `migrations/` or `.github/workflows/` without asking.
- Never push, merge, deploy or run anything against the production database.
- Never change `harness/context/` or `harness/memory/lessons.md` during a task; use `/calibrate`.
<!-- harness:end -->
