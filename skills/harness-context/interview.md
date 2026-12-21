# Interview guide (Layer 1)

Ask in small rounds. Give a default or example with every question. Never ask what the files
already answer. Stop asking when you can write rules a stranger could apply consistently.

## Round 1 · The job

- "In one or two sentences: what should Claude help with in this project?"
- "Who uses the result, and who makes the final decision?" (default: "you do")
- `repeating`: "What is one item, where do items arrive, and roughly how many per day or week?"
- `build`: "What are you building, and for whom?" (then read the repo for the rest)

## Round 2 · What good looks like

`repeating`:
- "When you look at one item, what 3–6 things decide whether it is good? Most important first."
- For each: "What would make you say *excellent*? *Not enough*?" Ask for a real example of each end.
- "Should each item end with a recommendation? Which options?" (default: three bands)

`build`:
- "When is a task finished for you?" (default: works, tested, no unrelated changes, explained)
- "What conventions must be followed?" (show what you found in the repo and ask to confirm)
- "What must never be touched or changed without asking?" (default: secrets, migrations, CI, deploy config)

## Round 3 · Example and boundaries

- "Can you share one strong example?" (or: "Shall I draft one from what you said?")
- "What in that example is incidental and should not be copied?"
- "What must never influence the result?" (offer a list that fits: for people — name, gender,
  age, photo, religion, caste, nationality, school or college, location; for content — author
  reputation, brand; for code — personal style preferences not in the conventions)
- "What must Claude never do?" (defaults: delete or move source files, contact anyone, send data
  to outside services, make the final decision)

## Turning vague answers into rules

| They say | Ask or write instead |
|---|---|
| "Good communication" | "What would you see in the item that shows it? Training others, writing, presenting?" |
| "Strong results" | "Strong compared to what? A number with a reference point (target, ranking, before/after)." |
| "Clean code" | "Which of these: tests pass, lint passes, functions under N lines, no duplicated logic, matches existing patterns?" |
| "Use your judgement" | Write the judgement as a rule, show it, and ask if it matches theirs. |
| "Everything is important" | "If you could only check three, which three?" Weights follow from the order. |

## When the person is short on time

Offer the fast path: "I can draft everything from your first answer and the files here, then you
correct the draft. Faster, but check the rules carefully." Mark drafted parts in the files with
`(draft — confirm)` until they confirm.
