# Spreadsheet style

One row per item, appended to one sheet or tab (never edit earlier rows). Columns, in order:

| Column | Meaning |
|---|---|
| date | Run date, YYYY-MM-DD |
| id | Content-hash id of the item |
| label | Short display name |
| source | Where the item came from (file path or link) |
| total | Weighted total, computed by the kit |
| recommendation | From the decision rules, computed by the kit |
| one score column per criterion | The score |
| key_evidence | The single strongest verbatim quote |
| concerns | Semicolon-separated |
| reviewer | confirm / correct / escalate |
| flags | Anything a person must look at |

The kit can write this as CSV: `harness_kit.py report --format csv`. If the sheet is in Google
Sheets or Excel online, the job skill appends the CSV rows through the connected tool, to one
named tab only.
