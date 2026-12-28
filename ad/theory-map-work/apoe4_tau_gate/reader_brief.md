# Reader brief: APOE and tau

The map asks: **does APOE4 lead to more tau pathology in the brain?** APOE4 is one of three common forms of the APOE gene (ε2, ε3, ε4). So the comparison judged is **APOE4 against APOE3 or APOE2**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is how apoE affects tau, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on apoE and tau, but that is not the central aim, or tau is only one of several outcomes.
   - `people only`: a study of patients, carriers, genetics, imaging, biomarkers (for example APOE genotype and tau in spinal fluid, blood or PET) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on apoE and tau.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main tau result).
3. **route**: what the paper's main tau result measures, exactly one of:
   - `Phosphorylation`: how much tau is phosphorylated (phospho-tau, AT8, PHF1 and similar), or the kinases acting on tau.
   - `Aggregation`: tau aggregates, tangles, insoluble tau, or neuritic-plaque tau in tissue.
   - `Spread`: seeding or spread of tau from cell to cell or region to region, including uptake of tau by cells.
   - `No tau step tested`: tau is not measured; or only total tau or the tau gene's expression is measured; or the result is only about damage that follows tau (neuron loss, atrophy, inflammation, behaviour) with no measure of tau itself; or the result is only about apoE binding to tau.
4. **verdict** on ONE claim: **With APOE4, there is more tau pathology than with APOE3 or APOE2: more phosphorylated tau, more aggregated tau or tangles, or wider seeding or spread.** These all count as the comparison: apoE4 protein against apoE3 or apoE2 protein in a test tube or on cells; cells or animals carrying human APOE4 against those carrying APOE3 or APOE2. A comparison of apoE against no apoE (knockout, knockdown, or apoE added), or of more against less apoE, is NOT that comparison: give `Not compared`. A drug or antibody is not the comparison either.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on a tau measure and it goes the way the claim says: for example APOE4 knock-in tau mice have more phosphorylated tau than APOE3 knock-in tau mice), `Contradicts` (goes the other way: for example apoE3 neurons have more phosphorylated tau than apoE4 neurons, or APOE2 mice have more tau pathology than APOE4 mice), `No difference`, `Mixed` (depends on age, sex, stage, the cell type, the model or the conditions), `Not compared` (no such comparison on a tau measure). Less neuron loss or less atrophy with no tau measure is `Not compared`, route `No tau step tested`. For `people only`, `review` and `not relevant`, give `Not compared`.
5. **amyloid**: was amyloid-β present in the system where tau was measured? Exactly one of `Yes` (an amyloid model, added Aβ, or plaques present), `No` (a tau-only model or system), `Not stated`.
6. **result**: one line, at most 20 words, plain and specific, on what the paper found for apoE and tau. Example style: "APOE4 knock-in P301S mice had more phosphorylated tau and atrophy than APOE3 knock-in mice."
7. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
8. **mutation**: how apoE differed. When the abstract compares APOE4 with APOE3 or APOE2 (protein, cells or animals), write exactly `ε4 against ε3 or ε2`, followed after a semicolon by anything else (for example "ε4 against ε3 or ε2; knockout"). Otherwise write what was done ("knockout", "knockdown", "apoE added", "overexpression", "fragment of apoE4", "drug") or "not changed" when apoE was only measured.

Be strict about `Supports` and `Contradicts`: the abstract must state the paper's own result for the comparison on a tau measure.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation.
