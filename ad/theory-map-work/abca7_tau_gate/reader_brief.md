# Reader brief: ABCA7 and tau

The map asks: **does less or faulty ABCA7 lead to more tau pathology in the brain?** The Alzheimer's risk variants of ABCA7 include rare variants that stop the protein being made. So the comparison judged is **reduced, absent or faulty ABCA7 against normal ABCA7**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is how ABCA7 affects tau, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on ABCA7 and tau, but that is not the central aim, or tau is only one of several outcomes.
   - `people only`: a study of patients, genetics, imaging, biomarkers (for example ABCA7 variants and tau in spinal fluid) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on ABCA7 and tau.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main tau result).
3. **route**: what the paper's main tau result measures, exactly one of:
   - `Phosphorylation`: how much tau is phosphorylated (phospho-tau, AT8, PHF1 and similar), or the kinases acting on tau.
   - `Aggregation`: tau aggregates, tangles, insoluble tau, or neuritic-plaque tau in tissue.
   - `Spread`: seeding or spread of tau from cell to cell or region to region, including uptake of tau by cells.
   - `No tau step tested`: tau is not measured; or only total tau or the tau gene's expression is measured; or the result is only about damage that follows tau (neuron loss, atrophy, inflammation, behaviour) with no measure of tau itself; or the result is only about binding to tau.
4. **verdict** on ONE claim: **With reduced, absent or faulty ABCA7, there is more tau pathology: more phosphorylated tau, more aggregated tau or tangles, or wider seeding or spread.** These all count as the comparison: a knockout, one-copy loss or knockdown against normal; a risk or loss-of-function variant against the normal form; normal against extra (overexpressed) ABCA7, read the same way round (the lower-ABCA7 arm is the "less" arm). A drug that changes ABCA7 is NOT a change to the gene: give the verdict the abstract supports, and say "drug" under mutation.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on a tau measure and it goes the way the claim says: for example ABCA7 knockout mice have more phosphorylated tau), `Contradicts` (goes the other way: for example ABCA7 knockout mice have less tau pathology), `No difference`, `Mixed` (depends on age, stage, the model or the conditions), `Not compared` (no such comparison on a tau measure). Less neuron loss or less atrophy with no tau measure is `Not compared`, route `No tau step tested`. For `people only`, `review` and `not relevant`, give `Not compared`.
5. **amyloid**: was amyloid-β present in the system where tau was measured? Exactly one of `Yes` (an amyloid model, added Aβ, or plaques present), `No` (a tau-only model or system), `Not stated`.
6. **result**: one line, at most 20 words, plain and specific, on what the paper found for ABCA7 and tau. Example style: "ABCA7 knockout mice with mutant tau had more phosphorylated tau than mice with normal ABCA7."
7. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
8. **mutation**: how ABCA7 was changed (for example "knockout", "one copy lost", "knockdown", "overexpression", a named variant), or "not changed" when ABCA7 was only measured.

Be strict about `Supports` and `Contradicts`: the abstract must state the paper's own result for the comparison on a tau measure.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation.
