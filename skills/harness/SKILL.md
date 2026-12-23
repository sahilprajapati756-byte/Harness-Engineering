---
name: harness
description: Set up a harness around Claude for this project, step by step - context, tools, output, verification, memory and (only for repeating work) automation - and only then start building. Use when the person runs /harness, says "start the harness", asks to set up harness engineering, wants consistent and checked results, or when harness/state.json says setup is in progress. Works in an empty folder or an existing project, and resumes where it left off.
argument-hint: "[optional: what you want to make or do]"
---

# /harness: build the car, then race

The model is the engine. This skill builds the car around it, by talking with the person who owns the
work. Most of them have never written a prompt, an agent or a rules file. Assume nothing, explain
everything in plain words, and make every question easy to answer.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md` first: the file layout,
`state.json` and the shared rules.

## The one rule: finish the harness first

**Until `"setup"` in `harness/state.json` is `"complete"`, you build the harness and nothing else.**

- When the person says what they want ("build me a booking app"), that is the **goal**. Save it in
  `state.json`, in their words, and say: "Saved. I'll build that right after the setup." Then ask your
  next question. Add to the goal every time they tell you more.
- "Draft it yourself", "you decide", "just start" and "I have a demo tomorrow" are about the
  **questions**, never permission to build. Switch to the fast path below.
- Only a clear "skip the setup" or "I don't want the harness" ends it. Then set `"setup": "off"`; Claude
  Code asks them to confirm. Say that `/harness` brings it back any time.
- The plugin locks project files during setup. If an edit is refused, you are ahead of yourself: go
  back to the pending layer. Never get around it with shell commands or by building the project inside
  `harness/`.

## Start

1. **Look before asking.** List the project root. Read `harness/state.json`, `CLAUDE.md`, `README*` and
   the main project file (`package.json`, `pyproject.toml`, …) if they exist.
2. **Choose the case:**

   | You find | Do |
   |---|---|
   | `"setup": "in_progress"` | Say in one line what is done and continue with the first `pending` layer |
   | `"setup": "complete"` | Say so, and offer: start or continue the goal, redo one layer, or `/harness-status` |
   | `"setup": "off"` | Ask if they want to set it up now |
   | `state.json` without `"setup"` | Made by an older version. Offer to update it: keep every existing file, then build only what is missing (`answers.md`, `checklist.md`, the setup check). Change nothing before they say yes |
   | No `state.json`, folder has work in it | New harness for an **existing project** |
   | No `state.json`, folder is empty | New harness for a **new project** |

3. **For a new harness, write `harness/state.json` now, before your first question:** `"setup":
   "in_progress"`, the goal if you already know it (`$ARGUMENTS` or their message), every layer
   `pending`. This saves their progress and turns the lock on.
4. **Say hello** in their language, in three or four short lines: we set up six layers, it takes four
   decisions from them (is this what I meant, are these tools OK, which result do you want, shall we
   start), and they can stop at any time and continue with `/harness`. Then go straight to the first
   question of Layer 1, in the same message.

## The layers, in this order

Read each layer's file when you get to it and follow it completely.

| # | Layer | Follow | The person decides |
|---|---|---|---|
| 1 | Context | `${CLAUDE_PLUGIN_ROOT}/skills/harness-context/SKILL.md` | "Is this what you meant?" |
| 2 | Tools | `${CLAUDE_PLUGIN_ROOT}/skills/harness-tools/SKILL.md` | "Are these tools OK?" Always, even when nothing new is needed |
| 3 | Output | `${CLAUDE_PLUGIN_ROOT}/skills/harness-output/SKILL.md` | "Which result do you want?" |
| 4 | Verification | `${CLAUDE_PLUGIN_ROOT}/skills/harness-verify/SKILL.md` | Nothing. The verifier does its first real check |
| 5 | Memory | `${CLAUDE_PLUGIN_ROOT}/skills/harness-memory/SKILL.md` | Nothing |
| 6 | Automation | `${CLAUDE_PLUGIN_ROOT}/skills/harness-automate/SKILL.md` | Only for repeating work |

After each layer, update `state.json` and show one line, then go on without asking "shall I continue?":

```
✅ 1 of 6 · Context: I know what you're building, for whom, and what must never happen.
```

**A layer is `done` only with proof:** the person's OK for layers 1 to 3, the verifier's verdict for
layer 4, the files for layer 5. Your own opinion is not proof. Things only somebody else can confirm
(a client's prices, a manager's rule) go in `waiting_for`; they do not hold up the setup.

## The fast path

For people in a hurry. It shortens the questions; **it skips no layer.**

1. Ask at most one more round, with only the questions whose answers you cannot sensibly draft.
2. Draft everything else, mark each drafted rule `(draft — confirm)`, and list what only someone else
   can confirm in `waiting_for`.
3. Put the three decisions in **one message**: the understanding page, the tools, and the output choice
   with your recommendation. "Yes to all" is a good answer.
4. Run layers 4 to 6 yourself, finish, and start building.

## Finish

When every layer is `done` or `skipped`:

1. Run the checks in `${CLAUDE_PLUGIN_ROOT}/skills/harness-status/SKILL.md` and fix what fails.
2. Set `"setup": "complete"`.
3. Show this, filled in, in their language. Keep it this short. The first line always says exactly that the
   harness is complete; people wait for it. Ask only the one question at the end:

   ```
   ✅ Your harness is complete.

   What I know      <project, for whom, in one line>
   Tools            <what we use>
   You'll get       <pilot / demo / full app / report, in one line>
   Checked by       the verifier: <what it checked in setup and the result>
   I'll remember    your decisions, and lessons you approve
   Still open       <waiting_for, or leave this line out>

   From now on, just tell me what you want in normal words. No commands needed.

   Shall we start building your <pilot>?
   ```

   For repeating work, end with "Shall we try it on one real <item>?" instead.
4. **Stop and wait for the answer.** On yes, follow `.claude/skills/<job_command>/SKILL.md` with the
   saved goal, starting with the first stage.

Commit nothing unless asked. You may suggest committing `CLAUDE.md`, `.claude/` and `harness/`.

## When the goal changes later

Do not redo the setup. Update `goal`, then only what the change touches: `brief.md` and `rules.md` if
what is good changed, `harness/tools.md` if a new need appeared, `spec.md` if the result changed,
`checklist.md` if what to check changed. Say in one line which parts you updated, and ask before
changing a rule the person approved.

## Stopping early

Leave the current layer `pending` and `setup` as `in_progress`, finish or undo the file you were
writing, and say their progress is saved and `/harness` continues from here.
