---
name: harness-context
description: Layer 1 of a harness. Asks the project owner simple questions with suggested answers, shows one page of what it understood, and writes CLAUDE.md plus harness/context/ (their answers, brief, rules for good work, a good example). Use when building or redoing the context layer, or when Claude keeps misunderstanding what good work means in this project.
---

# Layer 1 · Context: the race briefing

The fastest driver still loses without knowing the track. This layer gives every future session the same
briefing, written down once, so the person does not have to explain the project again.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` first. If there is no
`harness/state.json` yet, create it with `"setup": "in_progress"` before asking anything.

## 1. Learn what you can without asking

- Read `state.json` (the goal may already answer the first question), `CLAUDE.md`, `README*` and any
  `harness/context/*`.
- If there is code: find the language, framework, test command, structure and conventions yourself.
- If there is a folder of incoming items (`inbox/`, `data/`, …), open one or two. They show what the
  work is and where items arrive.
- Decide the likely **kind**: `repeating` (the same kind of item keeps arriving) or `build` (making or
  changing something). Usually their goal makes it obvious; then just say it, do not ask.

## 2. Ask

Use the question bank in `${CLAUDE_PLUGIN_ROOT}/skills/harness-context/interview.md`. Two or three short
rounds are enough for most projects. After each round, add their words to `harness/context/answers.md`.

**Existing project?** Read it first, tell them in two or three lines what you see, then ask the most
useful question there is: **"What went wrong so far, or what keeps annoying you?"** Every answer becomes
a rule and later a line in the verifier's checklist.

By the end you must know:

| Every project | `repeating` also | `build` also |
|---|---|---|
| The goal, and the problem it solves | What one item is and where items arrive | The main thing a user does, step by step |
| Who uses the result, and **what they expect** | 3–6 things that decide if an item is good, in order | What must exist first, and what can wait |
| **What a great result looks like** | What earns a high, middle and low score | How it is run and tested, or that you choose |
| **What must never happen** | Whether items end in a recommendation | What must never be touched |
| Who decides | | |

If they are in a hurry, follow the fast path in the `harness` skill: draft what you can, mark it
`(draft — confirm)`, and never invent a fact as if they said it. Prices, rates, legal rules and
customer data are always drafts until someone confirms them.

## 3. Turn answers into rules

Vague answers become checkable rules. For each standard or criterion write:

- the **question to ask of the evidence** ("Can we see a measured result and what it was measured against?"),
- what earns each level, with a concrete example of the top level,
- the **evidence rule**: every judgement above the lowest level points to the exact words, line, file or
  test that proves it. No evidence, lowest level;
- the **tie rule**: between two plausible levels, choose the lower.

For `repeating` projects that need scores and recommendations:

- Scale: 1, 3, 5 unless the person wants otherwise. Fewer levels mean more consistent scoring.
- Weights: turn "most important first" into weights that add up to 1 and show them.
- Decision rules: propose thresholds from the weights (e.g. shortlist at 3.8+ with the two most
  important criteria at least 3; reject below 3.0 or if the most important criterion is 1), and show
  two or three worked examples.
- Write these to `harness/checks/scoring.json` using the format in
  `${CLAUDE_PLUGIN_ROOT}/kit/scoring.example.json`. Set `"scoring": true` in `state.json`.

## 4. The example, with limits

Ask for one strong real example (anonymised if it has personal data), an app or site they like, or draft
one yourself and ask if it is realistic. Then note what is incidental in it: the company, the colours,
the length, the style. Write those under **Do not copy**. A model imitates whatever stands out.

## 5. Write the files

Templates are in `${CLAUDE_PLUGIN_ROOT}/skills/harness-context/templates/`:

| Write | From template |
|---|---|
| `harness/context/answers.md` | no template: one heading per round, the question in short, their words |
| `harness/context/brief.md` | `brief.md` |
| `harness/context/rules.md` | `rules-repeating.md` or `rules-build.md` |
| `harness/context/good-example.md` | `good-example.md` |
| `CLAUDE.md` (between the harness markers) | `claude-section.md` |

Keep the CLAUDE.md section under about 60 lines. Detail belongs in `harness/context/`. The job command
is chosen in Layer 3; use `do-task` for `build` until then.

## 6. "Here's what I understood. Correct?"

Show **one page** in plain words, and wait for the answer:

```
Here's what I understood

You want        <the goal>
For             <who uses it, and what they expect>
A great result  <in one or two lines they would recognise>
It must never   <the never list>
You decide      <what>; I decide <what they left to you>
I assumed       <every draft or guess, or leave this line out>
Waiting for     <what only someone else can confirm, or leave this line out>

Is this correct, or is something wrong or missing?
```

Fix what they say and show only the changed lines. Their yes is the proof for this layer: write it in
`answers.md`, update `state.json` (`project`, `goal`, `kind`, `decider`, `waiting_for`, and for repeating
work `item_label` and `scoring`) and set `layers.context = "done"`. On the fast path this page goes in the
same message as the tools and the output choice.
