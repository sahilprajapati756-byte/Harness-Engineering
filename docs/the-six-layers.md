# The six layers

A **harness** is everything around a model that gives it the information, permissions, procedure,
checks, history and trigger it needs to do one job reliably. The model is the engine; the harness is
the car, the team and the race strategy. This page explains each layer, what `/harness` builds for it,
and the design choices behind it.

## Two kinds of project

| Kind | Meaning | Examples |
|---|---|---|
| `repeating` | The same kind of item arrives again and again and each needs the same treatment | résumés, leads, support tickets, invoices, content to review |
| `build` | Making or changing something | software, an API, a document, research |

Layer 1 decides the kind; layers 3, 5 and 6 build different things for each.

## Finish the harness first

An engineer does not start the race while the car is on the jacks. `/harness` builds all six layers before
it builds the person's project, and three things make that real:

- **The goal is parked, not lost.** Whatever the person says they want is saved in `harness/state.json` and
  built right after the setup. A deadline ("just draft it, demo tomorrow") shortens the questions; it skips
  no layer.
- **A lock.** While `"setup"` is `in_progress`, a hook refuses edits to project files. It also refuses them
  if setup is marked `complete` while a key file or the verifier's first check is missing. Only the person
  can skip setup: Claude Code asks them to confirm it.
- **"Done" needs proof.** Layers 1 to 3 need the person's OK, layer 4 the verifier's verdict. What only
  someone else can confirm, such as a client's prices, is listed as waiting and holds nothing up.

The person is needed four times: is this what you meant, are these tools OK, which result do you want, and
shall we start.

The lock does nothing in projects without a harness, or with one made before version 0.3. Its known limit: it
sees Claude's file edits, not files written by a terminal command.

## 1. Context: what does the AI know?

**In a race car:** the race briefing. Objective, track, conditions, constraints, strategy.

A job description says what the work is. It does not say how to judge it; that gap is where inconsistent
answers come from. `/harness-context` asks simple questions with suggested answers, shows one page ("Here's
what I understood. Correct?") and writes:

- `harness/context/answers.md`: what the person said, in their own words. The verifier compares everything
  else with this file.
- `harness/context/brief.md`: the goal, who uses the result and what they expect, **who decides**, what must
  never happen.
- `harness/context/rules.md`: for repeating work, 3–6 criteria with what earns each score on a small
  scale (1, 3, 5); for build work, the definition of done, conventions and a never-touch list.
- `harness/context/good-example.md`: one strong example **plus a list of what not to copy**. A model
  imitates whatever stands out in an example; naming the incidental details (company, city, tool,
  style) makes it copy the standard of evidence instead.
- `CLAUDE.md`: a short section loaded in every session: the job, how to work here, where files live, core
  rules, boundaries, and that a person makes the decisions.
- `harness/checks/scoring.json` (scoring projects): weights and decision rules as data, so code can apply them.

In an existing project it reads the code first and asks "What went wrong so far?" Each answer becomes a rule
and a line in the verifier's checklist.

Two rules remove most over-judgement: **no evidence, lowest score**, and **between two plausible
scores, take the lower**. The interview turns vague answers ("good communication") into checkable
ones ("trained others, presented, wrote").

## 2. Tools: what can the AI use?

**In a race car:** steering, brakes and radio, each with a purpose, all within track limits.

`/harness-tools` lists each **need** (read new items, design the screens, run the tests), checks what is
already there, and suggests at most three additions: what each is for, whether it is free or paid, official
or community-made, and what happens without it. **The person is always asked, even when nothing new is
needed.** They connect and sign in themselves; Claude never handles passwords or keys.

Then the limits. Being able to list files proves access, not safety. Each tool's actions are sorted
into read (allow), write (ask, or allow only in the harness's own output folder), send (deny unless
needed) and delete/move/share (deny), and written to `.claude/settings.json`, which Claude Code
enforces. A rule only in `CLAUDE.md` is a request; a rule in settings is a limit.

## 3. Output: what does a great result look like?

**In a race car:** the finish line. You can't win if nobody agreed where the race ends.

`/harness-output` lets the person **choose from samples** before the work starts.

- **Build projects** choose how far to go (quick demo, pilot or full app; usually the pilot, one main part
  that really works) and how it looks, from two or three sample screens or pages. The choice becomes
  `harness/output/spec.md` with small stages, each ending in something they can see or try.
- **Repeating work** chooses a report from samples made with their real data: a text report, an interactive
  HTML dashboard or spreadsheet rows. If today's result is a tidy table and tomorrow's is three paragraphs,
  nothing can be compared.

What this layer fixes:

- `harness/output/spec.md` and a fixed template. For HTML, the template never changes; each run only
  injects new data, so every report looks identical, with tables, charts, filters and search.
- `.claude/skills/<command>/SKILL.md`: the whole procedure as one command (`/screen-resumes`,
  `/do-task`). Read the rules, plan small, do the work, prove it, have it reviewed, show it, remember.
  Nobody has to type the command: `CLAUDE.md` tells Claude to follow it for every normal request.

Results are always saved as data as well, so the verifier and later runs can compare them; a designed
page is drawn from the data, never the only copy.

## 4. Verification: how is a plausible mistake caught?

**In a race car:** the pit wall. Engineers see the problem the driver can't.

If the same Claude checks its own work it mostly agrees with itself. `/harness-verify` splits checks:

| Check | Done by |
|---|---|
| Allowed scores, evidence present, **each quote exists in the source**, weighted total, decision band | code (`harness/checks/harness_kit.py`) |
| Tests, lint, type checks, build | code (the project's own commands) |
| Does a real quote actually earn its score? Is the change what was asked? What was missed? Any excluded attribute used? | the verifier agent |
| Cases the rules don't cover | the person (escalation) |

The verifier ships with the plugin (`agents/verifier.md`), so it exists before any project does. Each
project adds `harness/checks/checklist.md`: what to run, what to look at, what must never happen. It starts
with a fresh context, gets file paths but never the worker's reasoning, and has no editing tools. It is
**allowed to confirm**: a checker that must always find a flaw will invent one. Its corrections need evidence
too.

**"Active" means it has really run.** Its first job is part of the setup: comparing the harness with what the
person said, and reporting anything lost, changed or invented. A hook records its first verdict in
`harness/checks/verifier-active.txt`.

**It is hard to forget.** The hooks list every changed file in `harness/work/unreviewed.txt`. If Claude tries
to end its turn while files have not been reviewed, it is sent back once: run the verifier, or say honestly
that the review is still to come. It asks once per round of changes, so it can never loop. For repeating
work, code checks also face a planted mistake (an invented quote) before the layer is done.

Example: "consistently exceeded targets" is a real phrase, but it has no number. Scored 5 it gives a
total of 4.10 (*Shortlist*); the rubric allows 3 at most, which gives 3.60 (*Maybe*). One unsupported
score crossed a decision boundary. The kit's tests check this exact case.

## 5. Memory: two different questions

**In a race car:** data from past laps. The team never starts the next race from zero.

**What has already been done?** Repeating projects keep `harness/memory/work-log.json`, keyed by a hash
of each item's **content**, not its name: two different `resume.pdf` files are two items, a revised file
is new work, failed items are retried. Every run also writes one line to `runs.jsonl`. Build projects
keep `decisions.md` so later sessions don't undo choices already made.

**What should change after a mistake?** This must never happen silently, or small changes pile up into
rules nobody agreed to. When the person corrects something that could happen again, Claude suggests one
**general** lesson and saves it to `lessons.md` only after a yes. `/calibrate`, which only the owner can start,
goes further: it finds out why the result was wrong, proposes the rule, and after approval re-checks past
results and shows every outcome that would change, including unexpected ones. Lessons are withdrawn, never
deleted. This changes what future runs read; it does not retrain the model.

## 6. Automation: what starts the work?

**In a race car:** the start lights. The car goes on the signal, once it is ready to race.

It is only ever suggested. `/harness-automate` skips build projects entirely. For repeating work it refuses to schedule anything
until a manual run has produced a report the owner has read. Then: a Claude Desktop scheduled task, or
Windows Task Scheduler / cron with the provided script. Before the first unattended run the folder must
be trusted once interactively (Claude Code ignores a project's `allow` rules until then), and the
scheduler needs a long-lived sign-in (`claude setup-token`). Every run ends in `runs.jsonl` as
`reported`, `no_new`, `partial` or `failed`, so a quiet day never looks like a broken one.

## Adapting to other work

| Use | What the harness produces | What the verifier must confirm |
|---|---|---|
| Sales qualification | A handoff with the buyer's stated need and next step | The prospect actually said it |
| Customer support | A proposed resolution linked to an order | The policy covers the order; the action is allowed |
| Content review | Claims that need evidence | Each citation supports the exact claim |
| Research | Studies compared by method and outcome | Units, sample and conclusion match the paper |
| Software | A change with proof | Tests pass; the change is what was asked, and nothing more |

Change one layer at a time and re-run the same fixed cases after each change. Compare models only
once the remaining errors are about understanding, not missing context, wrong data or a broken workflow.
