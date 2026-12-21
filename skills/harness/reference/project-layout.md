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
│   ├── skills/<job-command>/SKILL.md   the project's own one-command workflow (Layer 3)
│   └── agents/verifier.md           the project's personalised checker (Layer 4)
└── harness/
    ├── state.json                   progress and the facts every layer needs
    ├── context/
    │   ├── brief.md                 what the work is, who it is for, who decides
    │   ├── rules.md                 how to judge good work (rubric / standards / definition of done)
    │   └── good-example.md          one strong example + "do not copy" list
    ├── tools.md                     each tool: why it is needed, what it may and may not do
    ├── output/
    │   ├── spec.md                  the chosen output: format, sections, fields, order
    │   └── template.html | template.md   the fixed template every run fills
    ├── checks/                      only when exact checks are needed (Layer 4)
    │   ├── harness_kit.py           copied from the plugin's kit/
    │   └── scoring.json             criteria, weights, scale, decision rules (scoring projects)
    ├── memory/
    │   ├── work-log.json            repeating jobs: items already processed (by content hash)
    │   ├── runs.jsonl               repeating jobs: how each run ended
    │   ├── decisions.md             build projects: decisions and why
    │   └── lessons.md               approved lessons from /calibrate (every run reads this)
    ├── work/                        scratch: extracted text etc. (git-ignored)
    ├── runs/<YYYY-MM-DD>/           per-run results, one JSON per item (git-ignored)
    └── reports/                     finished outputs (git-ignored unless the owner wants them)
```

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
  "version": 1,
  "project": "Résumé screener for admissions advisors",
  "kind": "repeating",
  "decider": "the hiring manager",
  "job_command": "screen-resumes",
  "item_label": "applicant",
  "inbox": "Google Drive folder 'Applications' via the Drive connector",
  "scoring": true,
  "layers": {
    "context": "done",
    "tools": "done",
    "output": "pending",
    "verification": "pending",
    "memory": "pending",
    "automation": "pending"
  },
  "updated": "2026-12-21"
}
```

Layer values: `pending`, `done`, `skipped` (with a reason in `"notes"`).
Update `layers` and `updated` at the end of every layer. Keep other fields as facts, not prose.

## Rules for every layer skill

1. **Read before writing.** Read `harness/state.json` and every file the layer depends on.
   If a file already exists, show what you would change and change only that.
2. **Never overwrite the person's own files.** Merge into `CLAUDE.md` (between markers),
   `.claude/settings.json` (merge permission lists) and `.gitignore` (append missing lines).
3. **Ask, don't assume,** when an answer changes what gets built. Ask a few questions at a time,
   offer a sensible default for each, and accept "you decide".
4. **Show the result.** End each layer with a short list of files created or changed and
   one line on what the layer now guarantees.
5. **No secrets in files.** Never write passwords, API keys or tokens into the harness.
6. **Approvals are expected, not obstacles.** Claude Code always asks the person before anything is
   written inside `.claude/`, and before commands not yet allowed. Before the first such step, say in
   one line that an approval prompt is coming and what it does. If a step is refused, explain what it
   would have done and ask again. Never work around a refusal: no staging folders, no install
   scripts for the person to run instead, no execution-policy bypasses.
7. **Copy plugin files with Read and Write.** To put a template or the kit into the project, read the
   plugin file with the Read tool and write the project copy with the Write tool. Shell copy commands
   that touch the plugin folder are flagged as sensitive and differ between systems.
8. **Every shell rule needs a Windows twin.** On Windows, Claude Code may run commands through
   PowerShell instead of Bash. Each `Bash(<command>:*)` permission rule gets a matching
   `PowerShell(<command>:*)` rule (for example `PowerShell(python harness/checks/harness_kit.py:*)`),
   and each denied Bash command gets its PowerShell equivalent (`rm` → `PowerShell(Remove-Item:*)`).
9. **Personal data stays out of git.** `harness/work/`, `harness/runs/`, `harness/reports/`,
   `harness/memory/work-log.json` and `harness/memory/runs.jsonl` go in `.gitignore`.
