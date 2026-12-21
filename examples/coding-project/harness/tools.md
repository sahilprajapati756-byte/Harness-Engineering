# Tools

## git and the project's npm scripts
- **Why:** read code, run checks, see the diff.
- **May:** `npm test`, `npm run lint`, `npm run typecheck`, `git status`, `git diff`, `git log`. Enforced as `allow`.
- **Must never:** `git push`, `git merge`, `npm publish`, `npm run deploy`, `npm run migrate`. Enforced as `deny`.

## Local PostgreSQL (Docker)
- **Why:** the test suite needs a database.
- **May:** `docker compose up -d db`, `docker compose logs db`.
- **Must never:** connect to the production database. No production credentials exist on this machine.

## GitHub CLI (`gh`)
- **Why:** read issues and CI results for context.
- **May:** `gh issue view`, `gh pr view`, `gh run view`. Enforced as `allow`.
- **Asks first:** `gh pr create`, `gh issue comment`.
- **Must never:** `gh pr merge`. Enforced as `deny`.

## Web access
- **Allowed** for documentation lookups (Express, zod, Vitest). No customer data is in this repository.
