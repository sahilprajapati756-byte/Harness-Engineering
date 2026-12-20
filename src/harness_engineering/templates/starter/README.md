# Starter harness

A blank harness with all six layers wired up. Fill in the TODOs, then run `/run-harness`.

1. `context/brief.md`: what arrives, who reads the result, what they decide.
2. `harness.json`: rename `Q1`–`Q3`, set weights (must add up to 1) and decision rules.
3. `context/rubric.md`: what earns 1, 3 or 5 for each criterion. Keep IDs in step with `harness.json`.
4. `context/good-example.md`: one strong example and the details NOT to copy.
5. `CLAUDE.md`: the TODO lines (purpose, excluded attributes, boundaries).
6. `harness-eng doctor`, put a few real items in `inbox/`, open Claude Code, run `/run-harness`.

Test it on a borderline item and one with missing evidence before you trust it, and run
it twice to confirm the second run finds nothing new.

Schedule it with `scripts/run-daily.ps1` (Windows) or `scripts/run-daily.sh` (cron), or a
Claude Desktop scheduled task with the prompt `/run-harness`.

### Before the first unattended run

1. **Trust the folder once.** Open it with `claude` interactively and accept the trust
   prompt. Until then Claude Code ignores the `allow` rules in `.claude/settings.json`, and a
   headless run cannot do anything.
2. **Use a long-lived sign-in.** Run `claude setup-token` and set the `CLAUDE_CODE_OAUTH_TOKEN`
   environment variable for the account the scheduler runs as (or use an API key).
   Ordinary interactive logins expire and the run will fail with an authentication error.
3. **Run the script by hand once** and check `harness-eng runlog show` says `reported` or `no_new`.
   `/run-harness` must already work interactively before you schedule it.
