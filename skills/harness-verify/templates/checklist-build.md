# Checklist for {{project}}

The verifier reads this first. It is what "checked" means in this project.

## How to review

Start fresh, read only, and look for proof. You may confirm. If a rule is missing, escalate instead of
guessing. (These lines are here so any reviewer can use this file, even without the plugin.)

## Run these

| Check | Command | Passes when |
|---|---|---|
| {{Tests}} | `{{command}}` | {{all pass}} |
| {{Build / lint / types}} | `{{command}}` | {{no errors}} |
| {{Opens and works}} | {{how to see it: a command, a page, a file}} | {{what must be visible}} |

{{If a check cannot exist yet because nothing is built, write "from stage 1" in the first column.}}

## Look at these

- {{the customer's most important expectation, as a yes/no question}}
- {{one line per convention or quality rule that is easy to get wrong}}
- {{the most likely mistake in this kind of project, e.g. sample numbers shown as real ones}}

## Never (escalate if you see it)

- {{never-do list and never-touch files}}

## Waiting for someone

- {{rules only a client or colleague can confirm, with who; or "nothing"}}. Do not fail work for these.
  Check only that they are still marked as unconfirmed wherever they are used.
