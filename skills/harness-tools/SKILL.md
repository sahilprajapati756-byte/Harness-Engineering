---
name: harness-tools
description: Layer 2 of a harness. From the project's context, works out which tools Claude needs, explains each one and how to connect it, then sets enforced limits in .claude/settings.json and documents them in harness/tools.md. Use when building or redoing the tool layer, or after adding a new tool or connector.
---

# Layer 2 · Tool access — the controls and the track limits

A strategy is useless if the driver cannot steer, brake or hear the radio. But every control works
only within the rules of the race. This layer gives Claude the tools the job needs, and limits
that are **enforced**, not just requested.

Read `${CLAUDE_PLUGIN_ROOT}/skills/harness/reference/project-layout.md`, then
`harness/state.json`, `harness/context/brief.md` and `harness/context/rules.md`.
If Layer 1 is not done, run it first.

## 1. Work out what the job needs

From the context, list each **need** as a verb: read the incoming items, look up a record, write a
result, notify someone, run the tests, open the app in a browser. For each need, decide:

- Can it already be done with what is here (local files, git, the project's own commands)?
  Then no new tool is needed. Say so; fewer tools means fewer risks. In particular, if items
  already arrive in a folder inside the project, that folder is the inbox.
- Otherwise, pick options from `${CLAUDE_PLUGIN_ROOT}/skills/harness-tools/catalog.md`.
  Prefer, in order: a local folder or the project's own CLI → an official connector or MCP server
  from the vendor → a community server. Never suggest a tool the job does not need.

Check what is already connected before suggesting anything: look at the MCP tools available to you
in this session and at `.mcp.json` / `.claude/settings.json` in the project.

## 2. Recommend, in one table

```
| Need | Recommended tool | What Claude will do with it | Connected? |
|---|---|---|---|
| Read new résumés | Google Drive (connector) or a synced folder | Read files in "Applications" only | not yet |
```

Under the table, give the simplest option first and one alternative when there is a real trade-off
(e.g. "a Google Drive for desktop synced folder needs no connector at all").

## 3. Help connect, one tool at a time

For each tool the person wants:

- Give exact steps for their setup. Look up the vendor's current official instructions if you are
  not certain of the command or URL; do not guess package names.
- Typical routes: a connector added in Claude's settings (Settings → Connectors) and then visible
  in Claude Code; `claude mcp add ...` for an MCP server; `/mcp` inside Claude Code to see servers
  and sign in; a CLI the person installs and logs into (`gh auth login`).
- **The person signs in themselves.** Never ask for, read, store or type passwords, API keys or
  tokens. If a server needs a key, tell them where to put it (an environment variable or their
  secret store), never in a harness file.
- After they say it is connected, **test with the smallest read-only action** (list files in the one
  folder, read one record). This proves access, nothing more.

If a tool cannot be connected now, record it as `not connected` with the reason and continue: the
harness must still work with what is available (often a local folder).

## 4. Set the limits

For each connected tool, list the actions it exposes (MCP tool names appear as
`mcp__<server>__<tool>`) and classify each:

| Class | Default |
|---|---|
| Read / list / search | allow |
| Create / update / write | ask, or allow only inside the project's own output location |
| Send / post / publish / message anyone | deny unless the job truly needs it, then ask |
| Delete / move / share / change permissions | deny |

Then ask the person: "Anything else it must never do, or must only do in one place?" Use the
context's never-do list as the starting point.

Write the limits in two places:

1. **Enforced:** merge into `.claude/settings.json` (create it if missing; keep every existing
   rule). Use `permissions.allow`, `permissions.ask` and `permissions.deny` with rules such as
   `"mcp__gdrive__delete_file"`, `"Edit(./inbox/**)"`, `"Bash(rm:*)"`, `"WebFetch"`.
   Always add: deny edits to source/inbox folders and to `harness/memory/work-log.json`; ask before
   edits to `harness/context/**`, `harness/checks/scoring.json` and `harness/memory/lessons.md`.
   Give every `Bash(...)` rule its `PowerShell(...)` twin so the limits also hold on Windows.
   Writing this file needs the person's approval: say so before you write it.
   See `${CLAUDE_PLUGIN_ROOT}/skills/harness-tools/settings.example.json` (its `mcp__gdrive__...`
   names are illustrations; use the real tool names you see in this session).
2. **Documented:** `harness/tools.md`, one section per tool: why it is needed, what it may do,
   what it must never do, how it is connected, and how to test it.

A rule written only in CLAUDE.md is a request. A rule in settings.json is enforced. Say this to the
person in one line, because it is the point of this layer.

Note for later: Claude Code only applies a project's `allow` rules after the folder has been
trusted once in an interactive session. Mention this if the project will run unattended.

## 5. Finish

Update `state.json` (`layers.tools = "done"`, and `inbox` if items arrive somewhere specific).
Report the table again with the final `Connected?` column and the files written.
