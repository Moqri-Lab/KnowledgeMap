# Reader brief: CLU (clusterin, apolipoprotein J) and tau

The map asks: **does less clusterin lead to more tau pathology in the brain?** The Alzheimer's risk variants of the CLU gene do not change the protein; they are thought to lower how much clusterin is made. So the comparison judged is **less or no clusterin against normal clusterin**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is how clusterin affects tau, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on clusterin and tau, but that is not the central aim, or tau is only one of several outcomes.
   - `people only`: a study of patients, genetics, imaging, biomarkers (for example soluble clusterin and tau in spinal fluid or blood) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on clusterin and tau.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main tau result).
3. **route**: what the paper's main tau result measures, exactly one of:
   - `Phosphorylation`: how much tau is phosphorylated (phospho-tau, AT8, PHF1 and similar), or the kinases acting on tau.
   - `Aggregation`: tau aggregates, tangles, insoluble tau, or neuritic-plaque tau in tissue.
   - `Spread`: seeding or spread of tau from cell to cell or region to region, including uptake of tau by cells.
   - `No tau step tested`: tau is not measured; or only total tau or the tau gene's expression is measured; or the result is only about damage that follows tau (neuron loss, atrophy, inflammation, behaviour) with no measure of tau itself; or the result is only about binding to tau.
4. **verdict** on ONE claim: **With less or no clusterin, there is more tau pathology: more phosphorylated tau, more aggregated tau or tangles, or wider seeding or spread.** These all count as the comparison: a clusterin knockout or knockdown against normal; tau without clusterin against tau with clusterin added in a test tube or to cells; normal clusterin against extra (overexpressed or supplied) clusterin, read the same way round (the lower-clusterin arm is the "less" arm); a risk variant shown to lower clusterin against the normal variant. A drug that changes clusterin is NOT a change to the gene: give the verdict the abstract supports, and say "drug" under mutation.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on a tau measure and it goes the way the claim says: for example clusterin knockout mice have more phosphorylated tau), `Contradicts` (goes the other way: for example clusterin knockout mice have less tau pathology), `No difference`, `Mixed` (depends on age, stage, the model or the conditions), `Not compared` (no such comparison on a tau measure). Less neuron loss or less atrophy with no tau measure is `Not compared`, route `No tau step tested`. For `people only`, `review` and `not relevant`, give `Not compared`.
5. **amyloid**: was amyloid-β present in the system where tau was measured? Exactly one of `Yes` (an amyloid model, added Aβ, or plaques present), `No` (a tau-only model or system), `Not stated`.
6. **result**: one line, at most 20 words, plain and specific, on what the paper found for clusterin and tau. Example style: "Clusterin knockout mice with mutant tau had more phosphorylated tau than mice with normal clusterin."
7. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
8. **mutation**: how clusterin was changed (for example "knockout", "knockdown", "overexpression", "clusterin added", a named variant), or "not changed" when clusterin was only measured.

Be strict about `Supports` and `Contradicts`: the abstract must state the paper's own result for the comparison on a tau measure.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation.
