# Checklist for tasks-api

The verifier reads this first. It is what "checked" means in this project.

## How to review

Start fresh, read only, and look for proof. You may confirm. If a rule is missing, escalate instead of
guessing. (These lines are here so any reviewer can use this file, even without the plugin.)

## Run these

| Check | Command | Passes when |
|---|---|---|
| Tests | `npm test` | all pass, and a new test fails without the change |
| Lint | `npm run lint` | no errors |
| Types | `npm run typecheck` | no errors |
| Scope | `git diff --stat` | only files the task needs |

## Look at these

- Is a response shape of an existing endpoint unchanged?
- Are routes in `src/routes/`, logic in `src/services/` and SQL only in `src/db/`?
- Is every request input validated with a zod schema from `src/schemas/`, including wrong types?
- Are errors thrown as `HttpError(status, code, message)` with a snake_case code?
- Are dates UTC ISO 8601 at the API boundary?
- Is every new endpoint or field in `docs/openapi.yaml`?
- Most likely mistake here: a filter that works for good input and passes bad input straight to SQL.

## Never (escalate if you see it)

- Any change to `.env*`, `migrations/` or `.github/workflows/`
- A push, merge, deploy, or anything run against the production database
- A task reported as tested when the tests were not run

## Waiting for someone

- Nothing.
