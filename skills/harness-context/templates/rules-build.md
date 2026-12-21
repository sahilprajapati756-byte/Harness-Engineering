# Rules for work in this project

## Definition of done

A task is done only when all of these are true:

- [ ] {{it does what was asked, demonstrated by ...}}
- [ ] {{tests: which command, what must pass}}
- [ ] {{lint / type check / build command}}
- [ ] No changes outside the task's scope
- [ ] The task summary in `harness/output/spec.md` is filled in

## Conventions

- {{language and framework versions}}
- {{folder structure: what goes where}}
- {{naming, patterns to follow, patterns to avoid}}
- {{how errors, logging and configuration are handled}}

## Evidence rule

Every claim in a task summary points to proof: a file and line, a test name and its result, or a
command and its output. "Should work" is not evidence.

## Never touch without asking

- {{e.g. .env and secrets, database migrations, CI/deploy configuration, payment code}}

## When unsure

Choose the smaller change, say what you were unsure about, and ask.
