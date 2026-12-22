<p align="center"><img src=".claude-plugin/icon.png" width="96" alt=""></p>

# Harness Engineering

**You already have a Formula 1 engine. This builds the car around it.**

Today's models are powerful, but most people use them like a plain chat: a different answer every
time, no proof behind claims, nothing remembered tomorrow. A stronger model doesn't fix that. A
**harness** does: the system around the model that gives it the right information, the right tools
with limits, a fixed way of working, an independent checker, memory and, where it helps, a schedule.

This is a [Claude Code](https://claude.com/claude-code) plugin. Install it, run **`/harness`** in any
project, answer a few questions, and Claude builds the six layers around your work.

## Install

In Claude Code:

```
/plugin install harness-engineering --marketplace sahilprajapati756-byte/Harness-Engineering
```

<sub>Older Claude Code versions: `/plugin marketplace add sahilprajapati756-byte/Harness-Engineering`, then `/plugin install harness-engineering@harness-engineering`.</sub>

Then open any project folder and run:

```
/harness
```

Commands from a plugin may also be listed with the plugin's name in front (for example
`/harness-engineering:harness`); typing `/harness` finds it.

## What happens

`/harness` takes 15–40 minutes, most of it the first layer. You can stop at any time; running it again
continues where you left off.

| # | Layer | Like an F1 team's… | What Claude does | You |
|---|---|---|---|---|
| 1 | **Context** | race briefing | Interviews you, then writes `CLAUDE.md`, the brief, the rules for judging good work, and a good example with a *do-not-copy* list | answer questions |
| 2 | **Tools** | steering, brakes, radio, track limits | Works out which tools the job needs, explains each one and how to connect it, then sets limits that Claude Code **enforces** | connect, confirm limits |
| 3 | **Output** | rehearsed pit stop | Builds 2–3 sample outputs from your real data (text report, interactive HTML dashboard, spreadsheet, task summary), you pick one, it becomes a fixed template and a one-command workflow | pick a sample |
| 4 | **Verification** | pit wall | Hands exact checks to code and creates an independent, read-only verifier agent personalised to your rules; proves it catches a planted mistake | nothing |
| 5 | **Memory** | data from every past race | A record of work already done (nothing is redone) and lessons from your corrections, which never change without your approval | nothing |
| 6 | **Automation** | start lights | Only for repeating work, and only after it works by hand: helps you schedule it | choose a time |

## What you end up with

```
your-project/
├── CLAUDE.md                      rules Claude reads every session
├── .claude/
│   ├── settings.json              enforced limits: what Claude may read, change, send or delete
│   ├── skills/<your-command>/     your one-command workflow, e.g. /screen-resumes or /do-task
│   └── agents/verifier.md         your personalised, read-only checker
└── harness/
    ├── context/                   brief, rules, good example
    ├── tools.md                   each tool, why it's there, its limits
    ├── output/                    the fixed format and template
    ├── checks/                    exact checks (repeating work)
    ├── memory/                    work log, run log, decisions, approved lessons
    └── reports/                   every result, in the same format
```

## Two worked examples

Both were written by hand to show what a finished harness looks like. Their people, projects and results
are fictional.

| | [Résumé screener](examples/resume-screener/) | [Coding project](examples/coding-project/) |
|---|---|---|
| Kind | `repeating`: 15–20 applications a day | `build`: a web API maintained by a team |
| Your command | `/screen-resumes` | `/do-task <what to do>` |
| Output | [interactive dashboard](examples/resume-screener/harness/reports/2026-12-20.html) ranking applicants, every score backed by a quote | [task summary](examples/coding-project/harness/reports/2026-12-21-due-date-filter.md): what changed, the proof, the reviewer's verdict |
| Verification | code checks every quote exists and computes totals; the verifier checks each quote really earns its score | the verifier re-runs tests, lint and types, and compares the change with the request |
| Memory | already-screened files are skipped; `/calibrate` turns disagreements into approved rules | decisions log; `/calibrate` for repeated mistakes |
| Automation | weekday mornings, after manual runs are trusted | none |

The résumé example's scores and reviewer verdicts are illustrative; its totals, recommendations and quote
checks come from running the real check kit on them. It shows why the verifier matters: correcting one
score given for an unmeasured claim moves an applicant from *Shortlist* (4.10) to *Maybe* (3.60).

## All commands

| Command | What it does |
|---|---|
| `/harness` | Build all six layers, in order; resumes where you left off |
| `/harness-context`, `/harness-tools`, `/harness-output`, `/harness-verify`, `/harness-memory`, `/harness-automate` | Build or redo one layer (e.g. `/harness-tools` after connecting a new tool) |
| `/harness-status` | Check every layer actually works, and what to do next |
| `/calibrate <date or task> <what was wrong>` | Turn a disagreement into a proposed general rule; saved only if you approve; then shows every past result it would change |

## Design principles

1. **Code does arithmetic; the model does judgement.** Totals, thresholds, "does this quote exist", "was
   this file already processed" are checked by code, never by the model.
2. **No evidence, no claim.** Every judgement points to the exact words, line, test or output that proves it.
3. **The checker may say "this is fine".** A reviewer that must always find a flaw will invent one.
4. **Limits are enforced, not requested.** A sentence in `CLAUDE.md` is a request; `.claude/settings.json` is enforced.
5. **Recording work is automatic; changing policy is not.** Lessons need your yes, and are replayed on past results first.
6. **Automate only what already works by hand.**

## What it does not do

- It does not make the model smarter. It makes its output consistent, checkable and repeatable.
- It does not replace your judgement: you make the decisions that matter.
- It is only as good as your answers in Layer 1. Vague rules give vague results; `/calibrate` sharpens them over time.

## Requirements

- Claude Code (CLI, desktop app or IDE extension).
- For repeating work with exact checks: Python 3.8+ (`pip install pypdf` if your items are PDFs).
  Build projects need nothing extra.

## Repository layout

```
.claude-plugin/       plugin and marketplace manifests, icon
skills/               /harness, the six layer skills, /harness-status, /calibrate (+ their templates)
kit/harness_kit.py    the exact-check kit copied into projects (single file, standard library only)
examples/             two worked examples
docs/                 the six layers in depth
tests/                kit and plugin structure tests
```

## Contributing

```
python -m unittest discover -s tests -v
claude plugin validate .
```

Try a change locally with `claude --plugin-dir .` in a test project. If you change `kit/harness_kit.py`,
copy it over `examples/resume-screener/harness/checks/harness_kit.py` (a test checks they match).

## Credits

The six-layer framing follows the talk
[Stop Upgrading Your AI Model (Build A Harness Instead)](https://www.youtube.com/watch?v=QRFyNJnrHxM).
This project is an independent implementation and is not affiliated with its authors. MIT licensed.
