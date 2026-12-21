# Decisions

Choices a future session needs to know, so it does not undo or re-argue them. Newest first.
Routine work does not belong here.

<!-- Decisions go below this line. -->

## 2026-12-21 · Filter parameters use explicit names, not a query language
- decided: `GET /tasks` filters are separate query parameters (`due_before`, `due_after`, `status`).
- why: the front end builds simple forms; a query language (`?q=due<2027-01-01`) was rejected as harder to validate and document.
- files: src/routes/tasks.ts, src/schemas/tasks.ts

## 2026-11-30 · Dates are UTC ISO 8601 at the API boundary
- decided: store `timestamptz`, return ISO 8601 with `Z`; the front end converts to local time.
- why: two teams in different time zones saw different due dates.
- files: src/db/tasks.ts, src/serializers/task.ts
