<h1 align="center">Harness Engineering</h1>

<p align="center"><b>You already have the engine. This builds the race car around it.</b></p>

<p align="center">
  <a href="https://sahilprajapati756-byte.github.io/Harness-Engineering/"><img src="assets/harness-wheel.svg" width="830" alt="Six layers turning around an AI model: context, tools, output, verification, memory and automation"></a>
</p>

<p align="center"><sub>Watch it turn, or <a href="https://sahilprajapati756-byte.github.io/Harness-Engineering/">open the touch version</a> and tap any part to see what it does.</sub></p>

## A new model every month. The same old problem.

Almost every month a new AI model arrives, and it's better than the last one. We switch, we're
excited, and a week later we're back to typing:

> *"No, that's not what I meant."*<br>
> *"I already told you this."*<br>
> *"You said it was working. It isn't."*

So maybe the question isn't *"which model is best?"* Maybe it's this:

- Are we using these models **properly**?
- Are we using even close to **100%** of what they can do?
- Are we getting the **result we wanted**, or spending most of our time correcting it and writing one more prompt?

If you've felt this too, this project is for you.

## Imagine someone gives you a V12 engine

It's one of the most powerful engines you can own. Now, where do you put it?

**Put it in a tractor.** It's loud and it burns a lot of fuel, but it will never win a race.
**Put it in a race car.** Same engine, completely different result.

Next month a stronger engine comes out, so you buy it and put it in the same tractor.
You still have a tractor.

**That's how most of us use AI today.** The model is the V12. An empty chat box is the tractor. We keep
upgrading the engine, and nobody builds the car.

## So we built the car

The car around the engine is called a **harness**: everything around the AI model that turns its power
into the result you wanted.

A race team doesn't win with an engine alone. It has a briefing, steering and brakes, a finish line, a
pit wall and data from past laps. Your AI needs the same things, so the harness adds them in six layers.
**Tap any layer to open it:**

<details>
<summary><b>1. Context</b>: what the AI knows</summary>

**In a race car:** the race briefing. The fastest driver still loses without knowing the track.

**What it does:** asks you simple questions with suggested answers, then shows you one page: *"Here's what I
understood. Correct?"* It's written down, so you don't have to explain your project again in every new chat.
</details>

<details>
<summary><b>2. Tools</b>: what the AI can use</summary>

**In a race car:** steering, brakes and track limits. Power is only useful when you can control it.

**What it does:** tells you which tools you already have, which one is missing and why you need it. You
approve each one. If you need nothing new, it tells you that too. Then it sets limits on what Claude may change.
</details>

<details>
<summary><b>3. Output</b>: what a great result looks like</summary>

**In a race car:** the finish line. You can't win if nobody agreed where the race ends.

**What it does:** shows you samples before the real work starts, and lets you choose: a quick demo, a pilot
or the full app.
</details>

<details>
<summary><b>4. Verification</b>: how the work gets checked</summary>

**In a race car:** the pit wall. Engineers see the problem the driver can't.

**What it does:** a separate checker, which didn't do the work, compares it with what you asked for and looks
for proof. "It works" is not proof. A passed test is.
</details>

<details>
<summary><b>5. Memory</b>: what the AI remembers</summary>

**In a race car:** data from past laps. The team never starts the next race from zero.

**What it does:** keeps your decisions and finished work. When you correct a mistake, it suggests a lesson and
saves it **only if you say yes**.
</details>

<details>
<summary><b>6. Automation</b>: when the AI runs by itself</summary>

**In a race car:** the start lights. The car goes on the signal, but only when it's ready to race.

**What it does:** if your work repeats every day or week, it suggests a schedule. If you're building an app or
a website, it skips this layer.
</details>

## What changes for you

| | AI in an empty chat | AI with a harness |
|---|---|---|
| **New chat** | You explain the project again | It reads your project first |
| **Unclear request** | It guesses | It asks, and suggests answers |
| **The result** | You find out at the end | You pick a sample at the start |
| **"It's done"** | You have to trust it | A separate checker looks for proof |
| **A mistake** | It can come back next week | It becomes a lesson, if you approve |

Same model. Same V12. Now it's in a race car.

## Start your engine

You need [Claude Code](https://claude.com/claude-code). **You don't need to know how to write prompts, build
agents or connect tools.** That's the job of the harness.

**1. Install it.** In Claude Code, type:

```
/plugin install harness-engineering --marketplace sahilprajapati756-byte/Harness-Engineering
```

**2. Open your project.** An empty folder is fine. So is an app that isn't going well.

**3. Start the harness:**

```
/harness
```

**4. Answer a few questions.** You only decide four things: is this what I meant, are these tools OK, which
result do I want, and shall we start?

**5. See this message, then start building:**

> ✅ **Your harness is complete.** Shall we start building your pilot?

After that, just talk normally. "Add a login page" is enough. There are no commands to remember.

<sub>On an older Claude Code version, run `/plugin marketplace add sahilprajapati756-byte/Harness-Engineering`, then `/plugin install harness-engineering@harness-engineering`.</sub>

## See a finished one

Both examples were written by hand to show what a finished harness looks like. The people, projects and
results in them are fictional.

- [**Coding project**](examples/coding-project/): a web API, where every change gets a summary, proof and a review.
- [**Résumé screener**](examples/resume-screener/): daily applications, where every score needs a quote from the résumé.

## What it can't do

We'd rather tell you now:

- **It doesn't make the model smarter.** It gives the model what it needs to do its best work.
- **It doesn't promise perfect results.** It makes mistakes easier to catch, and you still make the decisions that matter.
- **It isn't free of effort.** The setup needs your honest answers and uses some extra tokens at the start.
  Unclear answers give an unclear car.

<details>
<summary><b>For the curious: files, commands and contributing</b></summary>

### What it adds to your project

```
your-project/
├── CLAUDE.md             what Claude reads at the start of every session
├── .claude/              limits and your project's own workflow
└── harness/              context, tools, output, the checker's list, memory and reports
```

### What the plugin runs

- **A checker:** one read-only agent, the verifier. Your project adds its own checklist.
- **Four small hooks** ([`hooks/`](hooks/)), which are short local scripts. They keep your project files locked
  until the setup is finished, and remind Claude to have its changes reviewed. They send nothing anywhere, and
  do nothing in projects without a harness. They see Claude's file edits, not files written by terminal commands.
- Say "skip the setup" to turn it off for a project. Claude Code asks you to confirm.

### Extra commands

You never need these, but they're here:

| Command | What it does |
|---|---|
| `/harness-status` | Checks that every layer works and says what to do next |
| `/calibrate` | Turns a mistake into a proposed lesson |
| `/harness-context`, `/harness-tools`, `/harness-output`, `/harness-verify`, `/harness-memory`, `/harness-automate` | Redo one layer |

### Requirements

Claude Code. For repeating work with exact checks, also Python 3.8 or newer.

### Contributing

```
python -m unittest discover -s tests -v
claude plugin validate .
```

Read [the six layers in depth](docs/the-six-layers.md) first. If you change `kit/harness_kit.py`, copy it
over `examples/resume-screener/harness/checks/harness_kit.py`.
</details>

## Credits

The idea of a harness in layers, and the racing comparison, follow the talk
[Stop Upgrading Your AI Model (Build A Harness Instead)](https://www.youtube.com/watch?v=QRFyNJnrHxM).
This is an independent project and isn't affiliated with its authors. MIT licensed.
