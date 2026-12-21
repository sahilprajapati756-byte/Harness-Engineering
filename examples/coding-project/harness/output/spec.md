# Output specification

**Format:** a task summary in Markdown, written to `harness/reports/<YYYY-MM-DD>-<task-slug>.md`
and repeated as the reply, using `harness/output/template.md` unchanged.

**Sections, in order:** Asked · Result · What changed (file table) · Proof (check table with the
exact commands and results) · Reviewer verdict · Not done / risks · Decisions.

**Complete when** every row of the Proof table has a command that was actually run in this task,
and the reviewer verdict is recorded.
