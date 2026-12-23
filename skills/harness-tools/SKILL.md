---
name: harness-tools
description: Layer 2 of a harness. Works out which tools, connectors, plugins or Claude features this project needs, tells the person what they already have and what is missing and why (cost, who makes it), gets their OK, helps connect it, and sets enforced limits in .claude/settings.json. Use when building or redoing the tool layer, or after adding a new tool or connector.
---

# Layer 2 · Tools: steering, brakes and track limits

Power is only useful when you can control it. This layer gives Claude the tools the job needs, and
limits that are **enforced**, not just requested. Most people do not know which tools exist or which one
fits, so you tell them. **Never skip this conversation, even when nothing new is needed.**

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md`, then `harness/state.json` and
`harness/context/*`. If Layer 1 is not done, do it first.

## 1. Work out what the job needs

List each **need** as a verb: read the incoming items, design the screens, make images, test the app in
a browser, save the data, put it online, notify someone. Then for each need:

1. **Look at what they already have:** the tools and connectors in this session, installed plugins and
   skills, `.mcp.json`, `.claude/settings.json`, and programs on the computer (`git --version`,
   `node --version`, `python --version`). Check, do not assume.
2. **Use the simplest thing that works:** what is already here → a Claude feature → an official connector
   or plugin from the vendor → a community one. `${CLAUDE_PLUGIN_ROOT}/skills/harness-tools/catalog.md`
   lists options by need.
3. **Suggest a new tool only if the result would clearly be worse without it.** An animation tool belongs
   in a game or a product film, not in a billing system.

Before you recommend something new, look up its official page if you can: who makes it, what it costs, how
it is connected today. If you could not check, say "please check the price"; never guess one.

## 2. Tell them, and get an OK

**Nothing new needed:**

```
Tools: I don't need anything new for this.

I'll use          For
<existing tool>   <what, in plain words>

Is that OK, or is there a tool you already use that I should work with?
```

**Something would help:**

```
Tools: you already have most of what we need. I suggest adding one.

Need            Tool        Have it?   Cost               Made by             Why
<plain words>   <tool>      no         free / paid / ?    official/community  <what gets better>

Without it: <what I would do instead, and what is worse>

Shall I help you connect it, or go on without it?
```

At most three suggestions, the most useful first, each with what happens **without** it, so "no" is an
easy answer. If a Claude feature they may not know fits (for example Artifacts to share a page as a link),
mention it here in one line.

Wait for the answer. It is the proof for this layer. (On the fast path it goes in the same message as the
understanding page and the output choice.)

## 3. Help connect, one tool at a time

- Give exact steps for their setup, from the vendor's current official instructions. Do not guess package
  names. Typical routes: Settings → Connectors in Claude; `/plugin` or `claude mcp add …` in Claude Code;
  `/mcp` to see servers and sign in; a program they install and sign in to (`gh auth login`).
- **The person signs in, pays and accepts terms themselves.** Never ask for, read, store or type
  passwords, API keys or tokens. If a tool needs a key, tell them where to put it (an environment
  variable or their secret store), never in a harness file.
- When they say it is connected, **test it with the smallest read-only action** and tell them the result.
- If it cannot be connected now, note it as `not connected` with the reason and go on. The harness must
  work without it.

## 4. Set the limits

For each tool, sort its actions (MCP tools are named `mcp__<server>__<tool>`):

| Class | Default |
|---|---|
| Read / list / search | allow |
| Create / update / write | ask, or allow only in the project's own output location |
| Send / post / publish / message anyone, spend money | deny unless the job truly needs it, then ask |
| Delete / move / share / change permissions | deny |

Start from the person's "must never happen" list. Write the limits in two places:

1. **Enforced:** merge into `.claude/settings.json` (create it if missing, keep every existing rule), using
   `permissions.allow`, `ask` and `deny` with rules such as `"mcp__gdrive__delete_file"`,
   `"Edit(./inbox/**)"`, `"Bash(rm:*)"`. Deny edits to folders with source files the person gave you.
   Give every `Bash(...)` rule its `PowerShell(...)` twin so the limits also hold on Windows. For a `build`
   project, allow its everyday safe commands (test, lint, local build) so they are not asked each time.
   See `${CLAUDE_PLUGIN_ROOT}/skills/harness-tools/settings.example.json`; its `mcp__gdrive__...` names are
   illustrations, use the real ones from this session.
   Add no rules about the `harness/` folder yet. Layer 5 does that last; earlier, every correction during
   the setup would ask the person for another approval.
   Claude Code asks the person before this file is written. Tell them first: "You'll see an approval. It
   sets what I'm **not** allowed to do."
2. **Written down:** `harness/tools.md`, one section per tool: why it is here, what it may do, what it must
   never do, how it is connected and how to test it. Also list what they said no to, so nobody suggests it
   again.

A rule in CLAUDE.md is a request. A rule in settings.json is enforced. If the project will run unattended:
Claude Code applies a project's `allow` rules only after the folder has been trusted once interactively.

## 5. Finish

Add their answer to `answers.md`. Set `layers.tools = "done"`, and `inbox` if items arrive somewhere
specific. One line for the person: what we use, and the most important thing Claude now cannot do.
