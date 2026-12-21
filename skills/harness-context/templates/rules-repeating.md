# Rules for judging one {{item_label}}

Scores are **{{scale, e.g. 1, 3 or 5}}**. Weights and decision rules are in
`harness/checks/scoring.json`; code computes totals and recommendations, never the model.

**Evidence rule.** Every score above the lowest quotes the source **verbatim** (you may join
fragments of one passage with `...`). No quote, lowest score. Never paraphrase and call it a quote.
**Tie rule.** Between two plausible scores, choose the lower.
**Judge each item on its own.** Never compare with or borrow wording from another item.

## {{ID}} · {{criterion name}} ({{weight}}%)

Question to ask of the evidence: {{question}}

- **{{top}}**: {{what earns it, with a concrete example}}
- **{{middle}}**: {{partial, unmeasured or indirect evidence}}
- **{{bottom}}**: {{absent, or only adjectives}}

<!-- repeat for each criterion -->

## Never judge on

{{excluded attributes}}. If a criterion can only be judged using one of these, give the lowest
score and add a question for the {{decider}} instead.
