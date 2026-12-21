# Rules for work in tasks-api

## Definition of done

- [ ] It does what was asked, demonstrated by a test that fails without the change
- [ ] `npm test` passes
- [ ] `npm run lint` and `npm run typecheck` pass
- [ ] No changes outside the task's scope
- [ ] New endpoints or fields are in `docs/openapi.yaml`
- [ ] The task summary in `harness/output/spec.md` is filled in

## Conventions

- TypeScript strict mode; no `any` without a comment explaining why.
- Routes in `src/routes/<resource>.ts`, business logic in `src/services/`, SQL only in `src/db/`.
- Validate request input with the zod schemas in `src/schemas/`; never trust `req.body` directly.
- Errors: throw `HttpError(status, code, message)`; the error middleware formats them.
- Dates are ISO 8601 strings in UTC at the API boundary.
- Tests: one `describe` per endpoint, Supertest against the app, a fresh test database per run.

## Evidence rule

Every claim in a task summary points to proof: a test name and its result, a command and its
output, or a file and line. "Should work" is not evidence.

## Never touch without asking

- `.env*` and anything holding secrets
- `migrations/` (schema changes need a separate, reviewed migration task)
- `.github/workflows/` and deploy configuration
- Response shapes of existing endpoints (front-end contract)

## When unsure

Choose the smaller change, say what you were unsure about, and ask.
