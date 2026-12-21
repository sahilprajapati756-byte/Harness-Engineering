---
name: harness-output
description: Layer 3 of a harness. Shows the owner sample outputs built from their own context and data, lets them pick or adjust one, then fixes the format (harness/output/) and writes the project's one-command workflow skill in .claude/skills/. Use when building or redoing the output layer, or when results come back in a different shape each time.
---

# Layer 3 · Output — the rehearsed pit stop

A pit crew does not improvise. Every stop follows the same sequence, so it is fast and comparable.
This layer fixes **what the result looks like** and **the steps that produce it**, so day one and day
five can be compared side by side.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md`, `harness/state.json`,
`harness/context/*` and `harness/tools.md`. Layers 1 and 2 must be done.

## 1. Understand how the result is used

Usually the context already answers these; ask only what is missing:

- Who reads it, where (browser, email, chat, spreadsheet, pull request), and how often?
- What decision do they make from it, and what do they need to see first?
- Does it need to be compared over time or shared with others?

## 2. Show samples, not questions

Build **2 or 3 real samples** and let the person choose. Use one real item from their connected
tool or folder if one is available (anonymise personal data in what you show); otherwise use the
example from `harness/context/good-example.md`. Save samples to `harness/output/samples/`.

Pick the samples that fit the project from `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/styles/`:

| Style | File | Best for |
|---|---|---|
| Summary report | `report.md` | Readers in chat, email or a repo; quick scanning |
| Interactive dashboard | `dashboard.html` | Many items a day, ranking, filtering, charts; opened in a browser |
| Spreadsheet rows | `sheet.md` | People who already work in Sheets or Excel, or feed a CRM |
| Task summary | `task-summary.md` | `build` projects: what changed, how it was proven, what is left |

For the dashboard sample, fill the template with sample data using the kit:
`python "${CLAUDE_PLUGIN_ROOT}/kit/harness_kit.py" render --template "${CLAUDE_PLUGIN_ROOT}/skills/harness-output/styles/dashboard.html" --data <sample-data.json> --out harness/output/samples/dashboard.html`
(the data format is described at the top of `dashboard.html`). Tell the person the file path so
they can open it in a browser. If Python is not available, write the sample HTML directly.

Present them as: **A**, **B**, **C**, one line each on what it is good at, and your recommendation
with the reason. Then ask: "Which one, and what would you change?" Apply their changes (sections,
order, what goes first, colours, extra fields) and show the final version once.

## 3. Fix the format

Write:

- `harness/output/spec.md`: format, sections in order, every field with its meaning, sorting,
  and what makes a result complete. Another session must be able to produce the same thing from
  this file alone.
- `harness/output/template.html` or `template.md`: the chosen style, adapted. For HTML the template
  stays fixed and only the data changes on each run; that is what keeps outputs identical.
- Each run also saves its results as data (`harness/runs/<date>/<id>.json`). The report is drawn
  from the data, so the verifier and later runs can compare results; never keep results only in
  a designed page.

## 4. Write the project's workflow skill

Choose a short command name with the person (a verb and an object: `screen-resumes`,
`qualify-leads`, `triage-tickets`, `do-task`). Write `.claude/skills/<name>/SKILL.md` from:

- `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/templates/job-skill-repeating.md` for `repeating`
  projects,
- `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/templates/job-skill-build.md` for `build` projects.

Fill every `{{placeholder}}` from the context, tools and spec. Remove steps that do not apply
(for example, the scoring check when `scoring` is false). Keep the step that sends each result to
the verifier: Layer 4 creates that agent next.

Set `job_command` and `layers.output = "done"` in `state.json`. Tell the person their new command
(`/<name>`) and that it will work fully once Layers 4 and 5 are built.
