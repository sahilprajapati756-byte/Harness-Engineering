# Lessons

Approved rules learned from disagreements. Every run reads this file and applies every lesson
whose status is `active`.

A lesson is added only after the owner says yes, when Claude suggests one or through `/calibrate`. Lessons are never deleted: a
lesson that turns out wrong becomes `status: withdrawn` with a reason, so it stays clear which rules
applied when.

```
## L-001 · <short title>
- status: active
- approved: YYYY-MM-DD by <who>
- origin: <report or task, and what was disagreed with — no personal details>
- rule: <a general rule that applies to any item or task>
- replay: <n> past results re-checked, <n> outcomes changed
```

<!-- Lessons go below this line. -->
