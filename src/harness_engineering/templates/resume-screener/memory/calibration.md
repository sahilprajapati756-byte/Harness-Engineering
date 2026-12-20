# Calibration lessons

Approved rules learned from disagreements between the screener and a person.
Every screening reads this file and applies lessons whose status is `active`.

Only `/calibrate` adds lessons, and only after a person says yes. Lessons are never
deleted: a lesson that turns out wrong gets `status: withdrawn` and a reason, so the
history of what policy applied when stays visible.

Format:

```
## L-001 · <short title>
- status: active
- approved: YYYY-MM-DD by <who>
- origin: report YYYY-MM-DD, <what the person disagreed with, without personal details>
- rule: <a general rule that applies to any applicant>
- replay: <n> scorecards re-scored, <n> recommendations changed
```

<!-- Lessons go below this line. -->
