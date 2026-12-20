# Harness Engineering

**Stop upgrading the model. Build the harness.**

A stronger model still gives three different answers to the same question if nothing around
it defines what "good" means, checks the evidence, or remembers yesterday. This project gives
you that surrounding system, ready to run with [Claude Code](https://claude.com/claude-code):

- **Project templates** that set up all six layers of a harness: context, tool access,
  output, verification, memory and automation.
- **`harness-eng`**, a small dependency-free Python CLI for the parts that should be
  ordinary code rather than model judgement: arithmetic, decision thresholds, checking
  that quotes really exist, de-duplicating work, and rendering the same report every day.

The flagship template is a résumé screener that turns about 20 applications a day into a
verified, evidence-backed morning report. A recruiter still makes every decision. The
`starter` template applies the same design to leads, support tickets, content review or
research screening.

## Quick start

You need Python 3.9+ and [Claude Code](https://docs.claude.com/en/docs/claude-code) (the CLI, or the Code tab in Claude Desktop).

```powershell
pip install "harness-engineering[pdf] @ git+https://github.com/OWNER/harness-engineering"
harness-eng new resume-screener my-screener --samples
cd my-screener
harness-eng doctor
claude
```

Then, inside Claude Code:

```
/screen-resumes
```

Open `reports/<today>.md`. Run `/screen-resumes` again and it reports nothing new, because
the ledger remembers what it already processed.

> `pipx install` works too and keeps the CLI isolated. Drop `[pdf]` if you only use
> `.docx`, `.txt` or `.md` files; PDF reading is the only optional dependency.

## What happens on each run

```
inbox/ ──► harness-eng pending --extract   new files only (SHA-256 ledger), text extracted once
              │
              ▼
        Claude scores each item             rubric + calibration lessons, verbatim quotes
              │
              ▼
        harness-eng check                   allowed scores? quotes exist? weights → total → decision
              │
              ▼
        verifier agent (fresh context)      does each real quote actually support its score?
              │
              ▼
        harness-eng report                  same structure every day, numbers computed by code
              │
              ▼
        harness-eng record / runlog         done, failed, no_new: a quiet inbox ≠ a broken run
```

## The six layers, and where each lives

| Layer | Question it answers | In a project |
|---|---|---|
| **Context** | What counts as good work? | `CLAUDE.md`, `context/rubric.md`, `context/ideal-candidate.md`, `harness.json` |
| **Tool access** | What can the system read or change? | `.claude/settings.json`: inbox read-only, policy files need approval, no web access |
| **Output** | What steps and deliverable repeat? | `.claude/skills/screen-resumes/SKILL.md`, `harness-eng report` |
| **Verification** | How do we catch a plausible mistake? | `harness-eng check` (code), `.claude/agents/verifier.md` (judgement) |
| **Memory** | What carries over between runs? | `memory/ledger.json` (work done), `memory/calibration.md` (approved lessons) |
| **Automation** | What starts the work? | `scripts/run-daily.ps1`, `scripts/run-daily.sh`, or a Claude Desktop scheduled task |

More detail, including the design choices that go beyond the original idea, is in
[docs/the-six-layers.md](docs/the-six-layers.md).

## Templates

| Template | Use it for |
|---|---|
| `resume-screener` | A complete worked example: six weighted criteria, 1/3/5 scale, shortlist thresholds, four fictional sample résumés |
| `starter` | Any evidence-scored review. Rename the criteria, write the rubric, fill the TODOs |

```powershell
harness-eng templates
harness-eng new starter lead-qualifier
```

## CLI reference

Run inside a project folder (any subfolder works). Add `--json` for machine-readable output.

| Command | What it does |
|---|---|
| `new <template> <dir> [--samples]` | Create a project |
| `doctor` | Check the project is wired up: weights, rubric/config drift, permissions, PDF support |
| `rules` | Show criteria, weights and decision rules |
| `score C1=5 C2=3 ...` | Compute a total and decision by hand |
| `pending [--extract]` | List new, revised and previously failed inbox files; extract their text |
| `ledger` | Every inbox file and its state |
| `check <scorecard> [--write]` | Scale, evidence, quote existence, arithmetic and decision |
| `report [--date]` | Render `reports/<date>.md` from that day's scorecards |
| `record <id> --status done\|failed\|skipped` | Update the ledger |
| `runlog add <status>` / `runlog show` | Record or show run outcomes |
| `diff <old> <new>` | Every score and decision that changed between two sets of scorecards |

Decision rules are data, not code. From `harness.json`:

```json
{ "label": "Shortlist", "when": { "all": [
    { "left": "total", "op": ">=", "right": 3.8 },
    { "left": "C1", "op": ">=", "right": 3 },
    { "left": "C2", "op": ">=", "right": 3 } ] } }
```

Rules are tried in order and the first match wins. Totals use exact decimal arithmetic,
so 3.8 is never 3.7999.

## Design principles

1. **Code does arithmetic; the model does judgement.** The model never writes a total.
2. **No quote, no score.** Anything above the minimum needs verbatim evidence that code can find.
3. **The checker may say "this is fine".** A reviewer that must always find a flaw will invent one.
4. **Permissions are enforced, not requested.** A sentence in a Markdown file cannot revoke
   access; `.claude/settings.json` can.
5. **Recording work is automatic; changing policy is not.** `/calibrate` proposes a general
   rule, waits for a person's yes, then replays past cases to show every decision it changes.
6. **Distinguish every outcome.** New report, nothing new and failed run are logged differently.

## Before you rely on it

- Test with a borderline case and one with missing evidence, not only a clear one.
  Three identical answers on one easy input prove consistency, not correctness.
- If you screen people, check the law that applies to automated assessment where you
  operate, keep a person responsible for every decision, and audit outcomes regularly.
- Source files, extracted text, scorecards and reports are excluded from git by the
  template's `.gitignore`. Keep it that way.

## Contributing

```powershell
git clone https://github.com/OWNER/harness-engineering
cd harness-engineering
pip install -e ".[pdf]"
python -m unittest discover -s tests -v
```

New templates go in `src/harness_engineering/templates/<name>/` and need a `harness.json`
and a one-line `TEMPLATE.txt`. Folders and files that start with a dot are stored without
it (`dot-claude/`, `gitignore`) so packaging keeps them; `harness-eng new` restores the dot.
The scaffold test runs `doctor` against every template.

## Credits

The six-layer framing follows the talk
[Stop Upgrading Your AI Model (Build A Harness Instead)](https://www.youtube.com/watch?v=QRFyNJnrHxM).
This project is an independent implementation and is not affiliated with its authors.

MIT licensed.
