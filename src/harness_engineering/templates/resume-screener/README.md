# Résumé screener harness

Claude scores each new résumé against your rubric with quoted evidence, code checks the
quotes and does the arithmetic, a separate verifier agent reviews every scorecard, and you
get the same report every morning. You decide whom to call.

## First run (10 minutes)

1. Check the wiring:
   ```
   harness-eng doctor
   ```
2. If you created this project without `--samples`, copy the files from `samples/` into
   `inbox/` to try it on fictional applicants.
3. Open the folder in Claude Code (`claude` in a terminal, or the Code tab in Claude Desktop)
   and run:
   ```
   /screen-resumes
   ```
4. Open `reports/<today>.md`.
5. Run `/screen-resumes` again. It should say there is nothing new: that is the memory layer working.

## Make it yours

| Change | Edit |
|---|---|
| The job | `context/jd.md` |
| What earns 1, 3 or 5 | `context/rubric.md` |
| Criteria, weights, thresholds | `harness.json` (then `harness-eng doctor` and `harness-eng rules`) |
| What strong evidence looks like | `context/ideal-candidate.md` |
| Where résumés arrive | `"inbox"` in `harness.json`. A Google Drive for desktop or OneDrive synced folder works |

Keep `context/rubric.md` and `harness.json` in step: `doctor` fails if a criterion ID is
missing from the rubric.

## When you disagree with a result

```
/calibrate 2026-12-21 The applicant ranked 3rd of 25 should not be a 1 for performance
```

Claude proposes a general rule, waits for your yes, records it in `memory/calibration.md`,
then re-scores past applicants and shows every recommendation that would change.

## Run it every weekday morning

- **Claude Desktop**: create a scheduled task with the prompt `/screen-resumes`, this folder,
  and a weekday 9:00 schedule. The computer must be on and the app open.
- **Windows Task Scheduler**: run `powershell -File scripts\run-daily.ps1`.
- **macOS / Linux cron**: `0 9 * * 1-5 /path/to/this/folder/scripts/run-daily.sh`.

### Before the first unattended run

1. **Trust the folder once.** Open it with `claude` interactively and accept the trust
   prompt. Until then Claude Code ignores the `allow` rules in `.claude/settings.json`, and a
   headless run cannot do anything.
2. **Use a long-lived sign-in.** Run `claude setup-token` and set the `CLAUDE_CODE_OAUTH_TOKEN`
   environment variable for the account the scheduler runs as (or use an API key).
   Ordinary interactive logins expire and the run will fail with an authentication error.
3. **Run the script by hand once** and check `harness-eng runlog show` says `reported` or `no_new`.
   `/screen-resumes` must already work interactively before you schedule it.

Check how runs ended with `harness-eng runlog show`: `reported`, `no_new`, `partial` and
`failed` are recorded separately, so a quiet inbox never looks like a broken run.

## Privacy

`inbox/`, `work/`, `reports/` and the ledger are in `.gitignore`. Résumés contain personal
data: do not commit them, and check your organisation's rules before sending applicant
data to any AI service.
