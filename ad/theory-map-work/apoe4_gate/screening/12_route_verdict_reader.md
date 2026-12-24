# Route verdict reader

Input: the papers shown on the map (pmid, title, system, abstract, `route`, `claim`). Each paper was placed on one route, a step in the life of amyloid-β (Aβ). `claim` is what that route says about apoE4, the risk variant. Read every abstract in full. Judge only from the title and abstract; do not use outside knowledge of the paper.

For each paper answer three questions.

## 1. `verdict`: what does this paper's own result say about the claim? One value.

- `Supports`: the paper compares apoE4 (protein, allele, knock-in, carriers) with apoE3 or apoE2, and the difference goes the way the claim says.
- `Contradicts`: it makes that comparison and the difference goes the opposite way.
- `No difference`: it makes that comparison and reports no difference between the variants on this step.
- `Mixed`: it makes that comparison and the direction depends on conditions (preparation, lipid state, Aβ form, age, cell type), or different measures in the abstract point different ways.
- `Not compared`: the paper does not compare apoE4 with another variant on this step. This includes papers that add, remove or change apoE without comparing variants, papers on one variant only, and papers on a rare variant with no apoE4 arm.

Judge the comparison on the step the route names, not on some other outcome in the abstract. If the abstract reports the comparison only for another outcome, the verdict is `Not compared`. A difference the abstract calls a trend or not significant counts as `No difference`.

## 2. `apoe_effect`: only when `verdict` is `Not compared`, otherwise an empty string. What does apoE itself (having it, or more of it) do to this step, in the direction of amyloid? One value.

- `More amyloid`: apoE pushes the step toward more amyloid (more production, more binding that promotes deposits, faster aggregation, more or denser deposits, more vessel amyloid, less breakdown, slower transport or clearance).
- `Less amyloid`: apoE pushes the step toward less amyloid.
- `No effect`: changing apoE does not change the step.
- `Mixed`: it depends on conditions.
- `Not stated`: the abstract does not let you tell. Use this for apoE–Aβ binding papers that show binding without saying what it does to amyloid.

## 3. `result`: at most 15 words, in plain words, stating what the paper found on this step, with the direction. Example: "apoE3 formed about 20 times more stable complex with Aβ than apoE4".

Output: a JSON list in input order, one object per paper, with keys `pmid`, `verdict`, `apoe_effect`, `result`. Use the values exactly as written above. Every input paper must appear once.
