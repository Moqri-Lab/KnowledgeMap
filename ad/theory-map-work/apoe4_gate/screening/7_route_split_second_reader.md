# Route split, second reader

Input: the same papers with the first reader's sub-group, note and proposed route. Read every abstract in full and judge each paper yourself; do not defer to the first reader.

Decide which ONE route the paper's own data measure:

- `Binding`: apoE binding to Aβ itself: affinity, speed, amount of apoE-Aβ complex (including soluble complex in human brain or fluid), binding site, or which form of Aβ is bound. Claim under test: apoE4 binds soluble Aβ less well than apoE3.
- `Fibril and plaque formation`: Aβ aggregation or deposition rather than binding: fibril or oligomer formation in the test tube; fibrillar vs diffuse plaques, seeding stage or plaque morphology in animals; anti-apoE antibodies or interaction blockers acting on plaques; apoE inside amyloid deposits; apoE's own aggregation, misfolding or fragments as a possible seed. Claim under test: apoE4 speeds the conversion of Aβ into fibrils and plaques.
- `Neither`: the main readout is something else.

If a paper measures both, choose the one its main result rests on.

`apoe4_result` for the chosen route: `E4 more` | `E4 less` | `No difference` | `Mixed` | `Not compared`. For `Binding` it refers to binding or complex amount; for `Fibril and plaque formation` to aggregation or deposition promoted (an apoE4 that is a weaker inhibitor of aggregation is `E4 more`).

Output: JSON list in input order, keys `pmid`, `route`, `apoe4_result`, `agree`, `reason` (at most 25 words, required when you disagree). The second reader's route stands.
