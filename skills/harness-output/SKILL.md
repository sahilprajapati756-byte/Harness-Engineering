---
name: harness-output
description: Layer 3 of a harness. Agrees the result before the work starts - for apps and other builds, how far to go (quick demo, pilot or full app) and how it should look, from 2-3 samples; for repeating work, the report format - then fixes it in harness/output/ and writes the project's workflow in .claude/skills/. Use when building or redoing the output layer, or when results come back different from what the person expected.
---

# Layer 3 · Output: the finish line

You cannot win if nobody agreed where the race ends. This layer fixes **what the person will get** and
**the steps that produce it**, before the real work starts. **They always choose from samples; you never
choose for them silently.**

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md`, `harness/state.json`,
`harness/context/*` and `harness/tools.md`. Layers 1 and 2 must be done (on the fast path: drafted).

## A. `build` projects

### 1. How far do we go?

Explain it in terms of **their** project, one line each, and recommend one:

| Choice | What they get | Good when |
|---|---|---|
| **Quick demo** | Looks real, sample data, nothing is saved for real | You must show the idea to someone soon |
| **Pilot** (usually recommended) | One main part that really works from start to end | You want to use it, learn, then grow |
| **Full app** | Everything on the list, built in stages | The pilot is proven, or every part is needed on day one |

Say what is **not** included in the one you recommend. With a deadline, recommend the demo or pilot that fits it.

### 2. What does it look like?

Make **2 or 3 samples that really differ** (layout and mood, not just the colour) using their own words and
believable sample data, and save them in `harness/output/samples/`:

- **App, website, game:** the single most important screen, as one plain HTML file per sample. A picture to
  choose from, with no working logic. Do not start building the product here.
- **Document, research, content:** one page each: outline, tone, a sample paragraph.
- **API, script, data, no screen:** what a user types and what they get back, in two styles.
- **Existing project whose look stays:** one sample of the changed part in the current style, and one improved.

Show them the way they can see best: an Artifact or the built-in browser if this session has it, otherwise
the file path to open. Name them **A**, **B**, **C**, say in one line what each is good at, and recommend one.

### 3. Ask both in one message

"Which one do you want: demo, pilot or full app? And which look: A, B or C? Tell me anything you'd change."
Apply their changes to the chosen sample and show it once more only if the change was big. Their choice is
the proof for this layer.

### 4. Write it down

`harness/output/spec.md`:

- **What we make:** demo, pilot or full app, and in one line what is included and what is not.
- **The look:** the chosen sample's path and the changes they asked for.
- **Stages:** three to six small stages. Each ends with something they can **see or try**, in their words
  ("you can enter an order and see the quotation"), with how it will be checked. Stage 1 is the smallest
  thing that proves the main idea.
- **After each stage** they get the short summary in `harness/output/template.md`, made from
  `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/styles/task-summary.md`.

## B. `repeating` projects

1. From the context: who reads the result, where, and what they decide from it. Ask only what is missing.
2. Build **2 or 3 samples from one real item** (hide personal data in what you show; if there is no item,
   use `good-example.md`), in `harness/output/samples/`. Styles are in
   `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/styles/`:

   | Style | File | Best for |
   |---|---|---|
   | Summary report | `report.md` | Reading in chat, email or a repo |
   | Interactive dashboard | `dashboard.html` | Many items, ranking, filters, charts; opens in a browser |
   | Spreadsheet rows | `sheet.md` | People who work in Sheets or Excel, or feed a CRM |

   For the dashboard sample use the kit:
   `python "${CLAUDE_PLUGIN_ROOT}/kit/harness_kit.py" render --template "${CLAUDE_PLUGIN_ROOT}/skills/harness-output/styles/dashboard.html" --data <sample-data.json> --out harness/output/samples/dashboard.html`
   (the data format is described at the top of `dashboard.html`). Without Python, write the HTML directly.
3. Show them as A, B, C with your recommendation and ask: "Which one, and what would you change?"
4. Write `harness/output/spec.md` (format, sections in order, every field and its meaning, sorting, what
   makes a result complete) and `harness/output/template.html` or `template.md`. The template never changes
   between runs; only the data does. Every run also saves its results as data
   (`harness/runs/<date>/<id>.json`), so they can be checked and compared.

## C. The project's workflow

Write `.claude/skills/<name>/SKILL.md` from
`${CLAUDE_PLUGIN_ROOT}/skills/harness-output/templates/job-skill-build.md` (name it `do-task` unless
something fits better) or `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/templates/job-skill-repeating.md`
(a verb and an object: `screen-resumes`, `qualify-leads`). You choose the name; do not ask.

Fill every `{{placeholder}}` and remove steps that do not apply, but **never** the verifier step. Claude
Code asks the person before this file is written; tell them first that it holds the steps Claude will follow.

The person does not need the command: CLAUDE.md tells Claude to follow this file for every request.
Update the job command there if you changed the name.

## Finish

Add their choice to `answers.md`. Set `job_command`, `target` (`demo`, `pilot`, `full` or `report`) and
`layers.output = "done"`. One line for the person: what they will get.
