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

## 1. Context: what counts as good work?

**F1:** the race briefing — objective, track, conditions, constraints, strategy.

A job description says what the work is. It does not say how to judge it; that gap is where
inconsistent answers come from. `/harness-context` interviews the owner and writes:

- `harness/context/brief.md`: the work, who uses the result, **who decides**, what would be harmful.
- `harness/context/rules.md`: for repeating work, 3–6 criteria with what earns each score on a small
  scale (1, 3, 5); for build work, the definition of done, conventions and a never-touch list.
- `harness/context/good-example.md`: one strong example **plus a list of what not to copy**. A model
  imitates whatever stands out in an example; naming the incidental details (company, city, tool,
  style) makes it copy the standard of evidence instead.
- `CLAUDE.md`: a short section loaded in every session — the job, where files live, core rules,
  boundaries, and that a person makes the decisions.
- `harness/checks/scoring.json` (scoring projects): weights and decision rules as data, so code can apply them.

Two rules remove most over-judgement: **no evidence, lowest score**, and **between two plausible
scores, take the lower**. The interview turns vague answers ("good communication") into checkable
ones ("trained others, presented, wrote").

## 2. Tools: what can the system read or change?

**F1:** steering, brakes, DRS, radio — each with a purpose, all within track limits.

`/harness-tools` reads the context, lists each **need** (read new items, look up a record, run the
tests), and recommends the simplest tool for each, from a local folder up to an official connector.
Most people waste time here because they don't know what to connect; the recommendation comes from
what the project actually needs. The person connects and signs in themselves; Claude never handles
passwords or keys.

Then the limits. Being able to list files proves access, not safety. Each tool's actions are sorted
into read (allow), write (ask, or allow only in the harness's own output folder), send (deny unless
needed) and delete/move/share (deny), and written to `.claude/settings.json`, which Claude Code
enforces. A rule only in `CLAUDE.md` is a request; a rule in settings is a limit.

## 3. Output: what steps and result repeat?

**F1:** the pit stop — a rehearsed sequence, the same every time.

If today's result is a tidy table and tomorrow's is three paragraphs, nothing can be compared.
`/harness-output` builds **2–3 samples from the person's real data** (a text report, an interactive
HTML dashboard, spreadsheet rows, a task summary) and lets them pick and adjust one, instead of asking
an abstract "what format do you want?". The choice becomes:

- `harness/output/spec.md` and a fixed template. For HTML, the template never changes; each run only
  injects new data, so every report looks identical, with tables, charts, filters and search.
- `.claude/skills/<command>/SKILL.md`: the whole procedure as one command (`/screen-resumes`,
  `/do-task`). Read the rules, find new work, judge each item on its own, check, review, report, record.

Results are always saved as data as well, so the verifier and later runs can compare them; a designed
page is drawn from the data, never the only copy.

## 4. Verification: how is a plausible mistake caught?

**F1:** the pit wall — engineers who see what the driver can't.

If the same Claude checks its own work it mostly agrees with itself. `/harness-verify` splits checks:

| Check | Done by |
|---|---|
| Allowed scores, evidence present, **each quote exists in the source**, weighted total, decision band | code (`harness/checks/harness_kit.py`) |
| Tests, lint, type checks, build | code (the project's own commands) |
| Does a real quote actually earn its score? Is the change what was asked? What was missed? Any excluded attribute used? | the verifier agent |
| Cases the rules don't cover | the person (escalation) |

The verifier is a separate agent with a fresh context. It gets file paths, never the worker's reasoning,
and read-only tools. It is **allowed to confirm**: a checker that must always find a flaw will invent one.
Its corrections need evidence too, and are re-checked by code. The layer ends by planting a mistake
(an invented quote) and showing it is caught.

Example: "consistently exceeded targets" is a real phrase, but it has no number. Scored 5 it gives a
total of 4.10 (*Shortlist*); the rubric allows 3 at most, which gives 3.60 (*Maybe*). One unsupported
score crossed a decision boundary. The kit's tests check this exact case.

## 5. Memory: two different questions

**F1:** every race is data for the next.

**What has already been done?** Repeating projects keep `harness/memory/work-log.json`, keyed by a hash
of each item's **content**, not its name: two different `resume.pdf` files are two items, a revised file
is new work, failed items are retried. Every run also writes one line to `runs.jsonl`. Build projects
keep `decisions.md` so later sessions don't undo choices already made.

**What should change after a mistake?** This must never happen silently, or small changes pile up into
rules nobody agreed to. `/calibrate` can only be started by the owner. It diagnoses the disagreement,
proposes a **general** rule, waits for approval, saves it to `lessons.md`, then re-checks past results
and shows every outcome that would change, including unexpected ones. Lessons are withdrawn, never
deleted. This changes what future runs read; it does not retrain the model.

## 6. Automation: what starts the work?

**F1:** the start lights trigger a sequence that is already rehearsed.

`/harness-automate` skips build projects entirely. For repeating work it refuses to schedule anything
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
