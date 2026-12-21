<!-- harness:start -->
## Harness: {{project}}

{{one-paragraph description of the work and its goal}}

**{{decider}} makes every final decision. Claude prepares evidence and recommendations; it never
presents a recommendation as a decision.**

### Where things are

| Path | What it is |
|---|---|
| `harness/context/brief.md` | The job, who it is for, constraints |
| `harness/context/rules.md` | How to judge good work. Follow it exactly |
| `harness/context/good-example.md` | What strong evidence looks like, and what NOT to copy |
| `harness/tools.md` | Connected tools and their limits |
| `harness/output/spec.md` | The output format. Every run uses it unchanged |
| `harness/memory/lessons.md` | Approved lessons. Apply every `active` one |
| {{other project paths, e.g. inbox, src/, tests/}} | {{what they are}} |

### Rules

1. {{evidence rule, e.g. "Every score above 1 quotes the source verbatim. No quote, no score."}}
2. Between two plausible judgements, choose the lower / more cautious one.
3. Never use: {{excluded attributes}}.
4. {{project-specific rule}}
5. Run `/{{job-command}}` for the standard workflow instead of improvising the steps.

### Boundaries

- {{never-do list, one per line: e.g. never delete or move source files; never contact anyone}}
- Never change `harness/context/`, `harness/checks/scoring.json` or `harness/memory/lessons.md`
  during normal work. Policy changes go through `/calibrate` and need {{decider}}'s approval.
<!-- harness:end -->
