---
name: harness
description: Build a harness around Claude for this project, step by step - context, tool access, output, verification, memory and (only if useful) automation. Use when the person runs /harness, asks to set up harness engineering, or wants Claude to give consistent, checkable results for their project. Resumes where it left off.
argument-hint: "[optional: one sentence about the project]"
---

# /harness — build the six layers

The model is the engine. This skill builds the car around it, one layer at a time, by talking
with the person who owns the work. It does not make the model smarter; it makes its output
consistent, checkable and repeatable.

Shared rules and file layout: `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md`.
Read it first.

## Start

1. Read `harness/state.json` if it exists.
   - **It exists:** say which layers are done and continue with the first one that is still
     `pending`. If all are done, say so and offer `/harness-status` or redoing one layer
     (e.g. `/harness-tools` after adding a tool).
   - **It does not exist:** this is a new harness. Look around **before asking anything**:
     list the project root (the current working directory), read `README*`, `CLAUDE.md`,
     `package.json`, `pyproject.toml` or similar if present. If there is a folder of incoming items
     (`inbox/`, `data/`, `emails/`, …), open one or two: they tell you what the work is and where
     items arrive, so don't propose a connector for something that already lands in the project.
     A project that already has code is probably a `build` project.
2. Greet the person in one short paragraph, in their language:
   - what is about to happen ("six layers; the first three need your answers, the rest I
     build from them"),
   - that they can stop at any point and run `/harness` again to continue,
   - roughly how long it takes (15–40 minutes, mostly Layer 1).
   If `$ARGUMENTS` describes the project, use it and skip the question it answers.

## The layers, in order

For each layer: read that layer's skill file and follow it completely, then update
`harness/state.json`, then show a one-line checkpoint and move on. Do not ask "shall I continue?"
between layers unless the layer itself needs input.

| # | Layer | Follow | Needs the person? |
|---|---|---|---|
| 1 | Context | `${CLAUDE_PLUGIN_ROOT}/skills/harness-context/SKILL.md` | Yes: interview |
| 2 | Tool access | `${CLAUDE_PLUGIN_ROOT}/skills/harness-tools/SKILL.md` | Yes: connect tools, confirm limits |
| 3 | Output | `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/SKILL.md` | Yes: pick a sample |
| 4 | Verification | `${CLAUDE_PLUGIN_ROOT}/skills/harness-verify/SKILL.md` | No (shown a summary) |
| 5 | Memory | `${CLAUDE_PLUGIN_ROOT}/skills/harness-memory/SKILL.md` | No |
| 6 | Automation | `${CLAUDE_PLUGIN_ROOT}/skills/harness-automate/SKILL.md` | Only for `repeating` projects |

Checkpoint format (one line each):

```
✅ Layer 1 · Context — CLAUDE.md + 3 context files. Claude now knows what good work looks like here.
```

## Finish

When every layer is `done` or `skipped`:

1. Run the checks in `${CLAUDE_PLUGIN_ROOT}/skills/harness-status/SKILL.md`.
2. Show the final summary:
   - the project's own command (e.g. `/screen-resumes`) and what it does in one line,
   - what each layer now guarantees (one line each),
   - the first thing to do next: run the command on one real item and read the result.
3. Suggest committing `CLAUDE.md`, `.claude/` and `harness/` (except the git-ignored folders),
   so the harness is versioned like code. Do not commit unless asked.

## If the person wants to stop early

Save `state.json` with the current layer still `pending`, tell them their progress is saved and
that `/harness` continues from here. Never leave a half-written file: finish or revert the file
you were writing.
