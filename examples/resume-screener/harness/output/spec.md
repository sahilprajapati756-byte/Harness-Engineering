# Output specification

**Format:** HTML dashboard, `harness/reports/<date>.html`, filled from `harness/output/template.html`
by `harness_kit.py report`. Data for every run is also kept in `harness/runs/<date>/`.

**Order on the page**
1. Title and date, and the reminder that the hiring manager decides.
2. Tiles: number screened, then one per recommendation (Shortlist, Maybe, Not recommended, Needs attention).
3. Filter chips and search.
4. Overview table, best first: name, total (with bar), recommendation, reviewer verdict, flags.
5. One section per applicant: each criterion with score, weight, verbatim evidence and reason;
   concerns; questions to ask on the call; reviewer verdict and any corrections.
6. The decision rules applied.

**Each applicant result** (`harness/runs/<date>/<id>.json`) has: `item_id`, `label`, `source`,
`text`, `summary` (no personal attributes), `scores` (all six criteria, each with `score`,
`evidence`, `reason`), `concerns`, `questions`, and after review `review`.

**Complete when** every new résumé has a result that passed `check`, was reviewed, and is either
in the overview or listed under Needs attention with the reason.
