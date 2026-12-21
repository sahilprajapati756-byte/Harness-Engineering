# Tools

## Inbox: local folder `inbox/`
- **Why:** résumés must be read; nothing else is needed for scoring.
- **Connected:** a Google Drive for desktop synced folder in production; `inbox/` in this example.
  No connector is required, so nothing can be deleted or shared in Drive by Claude.
- **May:** read and list files.
- **Must never:** edit, move, rename or delete files. Enforced: `deny Edit(./inbox/**)`, `deny Bash(rm:*)`, `deny Bash(mv:*)`.
- **Test:** `python harness/checks/harness_kit.py worklog` lists every file.

## Python check kit `harness/checks/harness_kit.py`
- **Why:** exact checks (quotes exist, totals, decisions, work log).
- **May:** run any kit command. Enforced: `allow Bash(python harness/checks/harness_kit.py:*)`.

## Web access
- **Not allowed.** Applicant data must not leave the machine. Enforced: `deny WebFetch`, `deny WebSearch`,
  `deny Bash(curl:*)`, `deny Bash(wget:*)`.

## Applicant contact
- **No tool connected, on purpose.** The hiring team contacts applicants.
