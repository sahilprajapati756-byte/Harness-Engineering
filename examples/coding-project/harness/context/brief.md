# Brief

## The work
`tasks-api` is the REST API behind a team task board: projects, tasks, assignees, due dates and
comments. About 40 teams use it daily through a web front end that another team maintains.

## Who it is for
- **Requests work:** anyone on the backend team, through `/do-task`
- **Decides:** Priya (tech lead) reviews and merges every change
- **What they need from a finished task:** to review it in five minutes, trusting that the checks ran

## Constraints
- The API contract is consumed by the front end: changing a response shape needs a version bump.
- PostgreSQL schema changes need a reviewed migration.

## What would be harmful
- A change reported as tested when the tests were not run.
- A silent change to an existing response shape.
- Unrelated refactoring hidden inside a feature.
