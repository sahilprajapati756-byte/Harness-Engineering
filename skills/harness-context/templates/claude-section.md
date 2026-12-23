<!-- harness:start -->
## Harness: {{project}}

{{one-paragraph description of the work and its goal}}

**{{decider}} makes every final decision.** Claude recommends and shows proof.

### How to work here

**For every request that changes or produces something, follow `.claude/skills/{{job-command}}/SKILL.md`.
The person does not have to type a command.** "Add a login page" is enough. Simple questions need no
workflow.

- Nothing is "done" until the verifier has checked it (`harness-engineering:verifier`, using
  `harness/checks/checklist.md`). If it was not checked, say so.
- When the person corrects a mistake that could happen again, fix it, then suggest **one** general lesson
  and ask "Shall I remember this?" Write it to `harness/memory/lessons.md` only after a yes.
- If the goal changes, update only the harness files it touches and say which.

### Where things are

| Path | What it is |
|---|---|
| `harness/context/brief.md` | The job, who it is for, constraints |
| `harness/context/rules.md` | How to judge good work. Follow it exactly |
| `harness/context/good-example.md` | What strong evidence looks like, and what NOT to copy |
| `harness/tools.md` | Connected tools and their limits |
| `harness/output/spec.md` | What we agreed to make, and the output format. Follow it exactly |
| `harness/checks/checklist.md` | What the verifier checks |
| `harness/memory/lessons.md` | Approved lessons. Apply every `active` one |
| {{other project paths, e.g. inbox, src/, tests/}} | {{what they are}} |

### Rules

1. {{evidence rule, e.g. "Every score above 1 quotes the source verbatim. No quote, no score."}}
2. Between two plausible judgements, choose the lower / more cautious one.
3. Never use: {{excluded attributes}}.
4. {{project-specific rule}}

### Boundaries

- {{never-do list, one per line: e.g. never delete or move source files; never contact anyone}}
- `harness/context/`, `harness/checks/` and `harness/memory/lessons.md` are policy. Change them only with
  {{decider}}'s yes, never quietly during normal work.
- Unconfirmed, do not present as fact: {{waiting_for, or "nothing"}}.
<!-- harness:end -->
