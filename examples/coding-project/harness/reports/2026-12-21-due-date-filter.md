## Task summary · Filter tasks by due date

**Asked:** "Let the front end list tasks due before or after a date."
**Result:** done — `GET /tasks` accepts `due_before` and `due_after` (ISO 8601 dates, UTC).

### What changed
| File | Change |
|---|---|
| `src/schemas/tasks.ts` | Added optional `due_before` / `due_after` to the list query schema (ISO date, validated) |
| `src/db/tasks.ts` | `listTasks` adds `due_at < $n` / `due_at >= $n` conditions when the filters are present |
| `src/routes/tasks.ts` | Passes the parsed filters to the service |
| `test/tasks.list.test.ts` | 4 new tests: before, after, both, invalid date → 400 |
| `docs/openapi.yaml` | Documented both parameters |

### Proof
| Check | Command / evidence | Result |
|---|---|---|
| Tests | `npm test` | 152 passed, 0 failed (4 new; the 3 filter tests failed before the change) |
| Lint | `npm run lint` | clean |
| Types | `npm run typecheck` | clean |
| Behaviour | `GET /tasks?due_before=2027-01-01` in `test/tasks.list.test.ts › due_before excludes later tasks` | returns 2 of 5 seeded tasks |

### Reviewer
correct → confirm: the first version accepted `due_before=tomorrow` (string passed to SQL unparsed). Fixed by
validating with `z.string().datetime()`; the invalid-date test now returns 400 `invalid_query`.

### Not done / risks
- No index on `due_at`; fine at current volume (~20k rows), worth adding in a migration task if lists slow down.

### Decisions
- Separate query parameters instead of a query language (recorded in `harness/memory/decisions.md`).
