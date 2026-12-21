---
name: harness-context
description: Layer 1 of a harness. Interviews the project owner and writes CLAUDE.md plus harness/context/ (brief, rules for judging good work, a good example with a do-not-copy list). Use when building or redoing the context layer, or when Claude keeps misunderstanding what good work means in this project.
---

# Layer 1 · Context — the race briefing

Before a driver goes out, the team briefs them: the objective, the track, the conditions, the
constraints, the strategy. This layer gives Claude the same thing, written down, so every session
starts from the same understanding instead of guessing.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` first.

## 1. Learn what you can without asking

- Read `harness/state.json`, `CLAUDE.md`, `README*` and existing `harness/context/*` if present.
- For a codebase: identify language, framework, test command, folder structure and conventions
  from the files themselves. Do not ask what you can read.
- Decide a provisional **kind**: `repeating` or `build` (see the layout reference). Confirm it
  with the person in plain words: "It sounds like the same kind of item arrives again and again,
  and each one needs the same treatment. Is that right?"

## 2. Interview

Ask in small rounds (2–4 questions per message). Offer a default or an example answer with each
question so the person can reply "yes" or "you decide". Use their language. Skip any question
already answered. Use `${CLAUDE_PLUGIN_ROOT}/skills/harness-context/interview.md` for the question
bank and for how to turn vague answers into usable rules.

Minimum you must end up knowing:

| For every project | `repeating` also needs | `build` also needs |
|---|---|---|
| What the work is and the goal | What one item is and where items arrive | Stack, structure, how to run and test it |
| Who uses the result, and **who decides** | 3–6 criteria for judging an item, in order of importance | What "done" means for a task |
| What a great result looks like (an example) | What earns a high, middle and low score for each | Conventions to follow, things never to touch |
| What must never influence the result or never happen | Whether items need a recommendation (e.g. shortlist / maybe / no) | Who reviews changes |

## 3. Turn answers into rules

Vague answers become checkable rules. For each criterion or standard, write:

- the **question to ask of the evidence** ("Can we see a measured result and what it was measured against?"),
- what earns each level, with a concrete example of the top level ("a number with a reference point, e.g. '120% of target'"),
- the **evidence rule**: every judgement above the lowest level must point to the exact words,
  line, file or test that proves it. No evidence, lowest level.
- the **tie rule**: between two plausible levels, choose the lower.

For `repeating` projects that need scores and recommendations:

- Scale: 1, 3, 5 unless the person wants otherwise. Fewer levels mean more consistent scoring.
- Weights: ask which criteria matter most; turn "high / medium / low" into weights that add up
  to 1 and show them. Let the person adjust.
- Decision rules: propose thresholds from the weights (e.g. shortlist at 3.8+ with the two most
  important criteria at least 3; reject below 3.0 or if the most important criterion is 1), show
  two or three worked examples, and let the person adjust.
- Write these to `harness/checks/scoring.json` using the format in
  `${CLAUDE_PLUGIN_ROOT}/kit/scoring.example.json`. Set `"scoring": true` in `state.json`.

## 4. The example, with limits

Ask for one strong real example (anonymised if it contains personal data), or draft one from the
interview and ask if it is realistic. Then ask: "What in this example is incidental — true of it,
but not a requirement?" (the company, the city, the tool, the wording style, the length). Write
those under **Do not copy**. A model imitates whatever stands out; this tells it what to ignore.

## 5. Write the files

Use the templates in `${CLAUDE_PLUGIN_ROOT}/skills/harness-context/templates/`:

| Write | From template |
|---|---|
| `harness/context/brief.md` | `brief.md` |
| `harness/context/rules.md` | `rules-repeating.md` or `rules-build.md` |
| `harness/context/good-example.md` | `good-example.md` |
| `CLAUDE.md` (between the harness markers) | `claude-section.md` |

The CLAUDE.md section must stay short (under ~60 lines): what the job is, where every file lives,
the core rules, the boundaries, and the line that says who decides. Detail belongs in
`harness/context/`.

Create `harness/state.json` (or update it) with `project`, `kind`, `decider`, `item_label`,
`scoring`, and `layers.context = "done"`.

## 6. Confirm

Show a compact summary: the goal, who decides, the criteria or standards (one line each), the
do-not-copy list and the never-do list. Ask: "Is anything wrong or missing?" Fix what they say,
then report the files written.
