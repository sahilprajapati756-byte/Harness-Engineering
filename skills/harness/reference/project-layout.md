# Harness project layout (shared reference)

Every layer skill reads this file. It defines where a harness lives inside the person's
project, so the layers can be built, re-run and checked independently.

**Paths.** Every path below is relative to the **project root: the current working directory**.
`harness/` is a folder inside it (`./harness/state.json`). `/harness` is the name of a command,
never a path: do not look for a `/harness` folder anywhere else on the machine.

## Files the harness creates

```
<project>/
├── CLAUDE.md                        harness section between the two marker lines below
├── .claude/
│   ├── settings.json                tool limits (merged into any existing file, never replaced)
│   └── skills/<job-command>/SKILL.md   the project's own workflow (Layer 3)
└── harness/
    ├── state.json                   the goal, progress and the facts every layer needs
    ├── context/
    │   ├── answers.md               what the person said, in their own words
    │   ├── brief.md                 what the work is, who it is for, who decides
    │   ├── rules.md                 how to judge good work (rubric / standards / definition of done)
    │   └── good-example.md          one strong example + "do not copy" list
    ├── tools.md                     each tool: why it is needed, what it may and may not do
    ├── output/
    │   ├── spec.md                  the chosen output: what, how far, stages or sections, format
    │   ├── samples/                 the samples the person chose from
    │   └── template.html | template.md   the fixed template every run fills
    ├── checks/
    │   ├── checklist.md             what the verifier checks in this project
    │   ├── verifier-active.txt      written by the plugin when the verifier first gives a verdict
    │   ├── harness_kit.py           repeating work only: copied from the plugin's kit/
    │   └── scoring.json             scoring projects only: criteria, weights, scale, decision rules
    ├── memory/
    │   ├── work-log.json            repeating jobs: items already processed (by content hash)
    │   ├── runs.jsonl               repeating jobs: how each run ended
    │   ├── decisions.md             build projects: decisions and why
    │   └── lessons.md               approved lessons from /calibrate (every run reads this)
    ├── work/                        scratch, and the plugin's list of unreviewed files (git-ignored)
    ├── runs/<YYYY-MM-DD>/           per-run results, one JSON per item (git-ignored)
    └── reports/                     finished outputs (git-ignored unless the owner wants them)
```

The verifier itself ships with the plugin as the agent `harness-engineering:verifier`. A project only
adds its checklist.

`CLAUDE.md` markers. Replace only what is between them; never touch the rest of the file:

```
<!-- harness:start -->
...
<!-- harness:end -->
```

## Project kinds

Decided in Layer 1 and stored in `state.json`. It changes what the later layers build.

| Kind | Meaning | Examples | Memory | Automation |
|---|---|---|---|---|
| `repeating` | The same kind of item arrives again and again and each needs the same treatment | résumés, leads, support tickets, invoices, articles to review | work log + run log + lessons | offered (only after manual runs work) |
| `build` | Making or changing something: software, a document, research, a site | a web app, an API, a thesis, a data pipeline | decisions + lessons | skipped |

## state.json

```json
{
  "version": 2,
  "setup": "in_progress",
  "goal": "A booking website for my salon, so customers stop calling to book",
  "project": "Salon booking website",
  "kind": "build",
  "decider": "you",
  "target": "pilot",
  "job_command": "do-task",
  "layers": {
    "context": "done",
    "tools": "done",
    "output": "pending",
    "verification": "pending",
    "memory": "pending",
    "automation": "pending"
  },
  "waiting_for": ["price list: the salon owner"],
  "notes": "",
  "updated": "2026-12-24"
}
```

- **`setup`**: `in_progress` from the first minute, `complete` only at the very end, `off` when the
  person clearly skips it. The plugin's lock reads this value, so keep it on a line of its own.
  `complete` without the files and the verifier's first check keeps the project locked.
- **`goal`**: what they want made or done, in their words. Add to it; never lose it.
- **`layers`**: `pending`, `done` or `skipped` (with the reason in `notes`).
- **`waiting_for`**: what only somebody else can confirm, and who.
- `repeating` projects also have `item_label`, `inbox`, `inbox_path`, `extensions`, `scoring` and `python`.

Update `layers` and `updated` at the end of every layer.

## Rules for every layer skill

1. **Read before writing.** Read `harness/state.json` and every file the layer depends on.
   If a file already exists, show what you would change and change only that.
2. **Never overwrite the person's own files.** Merge into `CLAUDE.md` (between markers),
   `.claude/settings.json` (merge permission lists) and `.gitignore` (append missing lines).
3. **Make every question easy.** The person may never have done this before.
   - Plain words, their language, no jargon. If a technical word is needed, explain it in brackets.
   - One to three questions at a time, each with **two to four suggested answers** and your recommended
     one first. If you have a tool that shows clickable choices (`AskUserQuestion`), use it; otherwise
     number the choices so they can reply "1b, 2a".
   - Say in a few words why you ask when it is not obvious.
   - Always accept "you decide": choose, say what you chose, and mark it as yours, not theirs.
   - Never ask what the files or an earlier answer already tell you.
4. **Show the result, not the paperwork.** End each layer with one line on what the person now has. Name
   files only if they ask.
5. **No secrets in files.** Never write passwords, API keys or tokens into the harness.
6. **Approvals are expected, not obstacles.** Claude Code always asks the person before anything is
   written inside `.claude/`, and before commands not yet allowed. Before the first such step, say in
   one line that an approval prompt is coming and what it does. If a step is refused, explain what it
   would have done and ask again. Never work around a refusal: no staging folders, no install
   scripts for the person to run instead, no execution-policy bypasses.
   **Cause as few approvals as you can:** look around with Read, Glob and Grep instead of shell commands,
   change files with Write and Edit, and when you do need the shell, run one simple command at a time
   (`node --version`), never chains, loops or scripts. Each file in `.claude/` asks again on every change, so
   finish it in one write.
7. **Copy plugin files with Read and Write.** To put a template into the project, read the
   plugin file with the Read tool and write the project copy with the Write tool. Shell copy commands
   that touch the plugin folder are flagged as sensitive and differ between systems.
8. **Every shell rule needs a Windows twin.** On Windows, Claude Code may run commands through
   PowerShell instead of Bash. Each `Bash(<command>:*)` permission rule gets a matching
   `PowerShell(<command>:*)` rule (for example `PowerShell(python harness/checks/harness_kit.py:*)`),
   and each denied Bash command gets its PowerShell equivalent (`rm` → `PowerShell(Remove-Item:*)`).
9. **Personal data stays out of git.** `harness/work/`, `harness/runs/`, `harness/reports/`,
   `harness/memory/work-log.json` and `harness/memory/runs.jsonl` go in `.gitignore`.
10. **Keep their words.** After every round, add the person's answers to `harness/context/answers.md`,
    as they said them. The verifier compares everything else with this file.
11. **Finish the harness before the goal.** See the one rule in the `harness` skill.
