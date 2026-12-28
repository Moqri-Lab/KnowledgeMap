# Reader brief: BIN1 (bridging integrator 1, amphiphysin 2) and tau

The map asks: **does less BIN1 lead to more tau pathology in the brain?** The Alzheimer's risk variants near BIN1 lie outside the coding sequence and do not change the protein; which way they move BIN1 levels in the brain is not settled. The map follows the experiments, most of which lower BIN1. So the comparison judged is **reduced or absent BIN1 against normal BIN1**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is how BIN1 affects tau, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on BIN1 and tau, but that is not the central aim, or tau is only one of several outcomes.
   - `people only`: a study of patients, genetics, imaging, biomarkers (for example BIN1 variants and tau in spinal fluid or on PET) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on BIN1 and tau.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main tau result).
3. **route**: what the paper's main tau result measures, exactly one of:
   - `Phosphorylation`: how much tau is phosphorylated (phospho-tau, AT8, PHF1 and similar), or the kinases acting on tau.
   - `Aggregation`: tau aggregates, tangles, insoluble tau, or neuritic-plaque tau in tissue.
   - `Spread`: seeding or spread of tau from cell to cell or region to region, including uptake of tau by cells.
   - `No tau step tested`: tau is not measured; or only total tau or the tau gene's expression is measured; or the result is only about damage that follows tau (neuron loss, atrophy, inflammation, behaviour) with no measure of tau itself; or the result is only about binding to tau.
4. **verdict** on ONE claim: **With reduced or absent BIN1, there is more tau pathology: more phosphorylated tau, more aggregated tau or tangles, or wider seeding or spread.** These all count as the comparison: a knockout, one-copy loss or knockdown against normal; a variant shown to lower BIN1 against the normal form; normal against extra (overexpressed) BIN1, read the same way round (the lower-BIN1 arm is the "less" arm). A drug that changes BIN1 is NOT a change to the gene: give the verdict the abstract supports, and say "drug" under mutation.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on a tau measure and it goes the way the claim says: for example BIN1 knockout mice have more phosphorylated tau), `Contradicts` (goes the other way: for example BIN1 knockout mice have less tau pathology), `No difference`, `Mixed` (depends on age, stage, the model or the conditions), `Not compared` (no such comparison on a tau measure). Less neuron loss or less atrophy with no tau measure is `Not compared`, route `No tau step tested`. For `people only`, `review` and `not relevant`, give `Not compared`.
5. **amyloid**: was amyloid-β present in the system where tau was measured? Exactly one of `Yes` (an amyloid model, added Aβ, or plaques present), `No` (a tau-only model or system), `Not stated`.
6. **result**: one line, at most 20 words, plain and specific, on what the paper found for BIN1 and tau. Example style: "BIN1 knockout mice with mutant tau had more phosphorylated tau than mice with normal BIN1."
7. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
8. **mutation**: how BIN1 was changed (for example "knockout", "one copy lost", "knockdown", "overexpression", a named variant), or "not changed" when BIN1 was only measured.

Be strict about `Supports` and `Contradicts`: the abstract must state the paper's own result for the comparison on a tau measure.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation.
