# What a strong task looks like

This shows the **standard of evidence**, not code to copy.

> Task: "Return 404 instead of 500 when a task id does not exist."
> Changed `src/services/tasks.ts` (throw `HttpError(404, "task_not_found")` when the query returns
> no row) and added `test/tasks.get.test.ts › returns 404 for an unknown id`, which failed before the
> change. `npm test`: 148 passed. Lint and typecheck clean. No other files changed.

## Why it is strong

- **Scope**: one service function and one test; nothing else touched.
- **Proof**: a test that fails without the change, and the command results.
- **Conventions**: uses `HttpError`, error code in snake_case.

## Do NOT copy these incidental details

The tasks resource, the 404 status, the file names and the size of this change. A larger feature
that touches five files is just as strong if every change is in scope and proven the same way.
