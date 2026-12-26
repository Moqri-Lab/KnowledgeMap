# Reader brief: CD33 and tau

The map asks: **does more or full-length CD33 lead to more tau pathology in the brain?** CD33 is a receptor that restrains microglia. The common risk allele gives more full-length CD33; the protective allele favours a short form that lacks exon 2 and the sialic-acid-binding domain. So here the harmful direction is MORE CD33, and the comparison judged is **more or full-length CD33 against reduced, absent or short-form (exon 2 skipped) CD33**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is how CD33 affects tau, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on CD33 and tau, but that is not the central aim, or tau is only one of several outcomes.
   - `people only`: a study of patients, genetics, imaging, biomarkers (for example CD33 variants and tau in spinal fluid) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on CD33 and tau.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main tau result).
3. **route**: what the paper's main tau result measures, exactly one of:
   - `Phosphorylation`: how much tau is phosphorylated (phospho-tau, AT8, PHF1 and similar), or the kinases acting on tau.
   - `Aggregation`: tau aggregates, tangles, insoluble tau, or neuritic-plaque tau in tissue.
   - `Spread`: seeding or spread of tau from cell to cell or region to region, including uptake of tau by cells.
   - `No tau step tested`: tau is not measured; or only total tau or the tau gene's expression is measured; or the result is only about damage that follows tau (neuron loss, atrophy, inflammation, behaviour) with no measure of tau itself; or the result is only about binding to tau.
4. **verdict** on ONE claim: **With more or full-length CD33, there is more tau pathology: more phosphorylated tau, more aggregated tau or tangles, or wider seeding or spread.** These all count as the comparison: normal CD33 against a knockout, one-copy loss or knockdown (normal is the "more" arm); extra (overexpressed) CD33 against normal; the risk allele or full-length form against the protective allele or the short form without exon 2. An antibody or drug that acts on CD33 is NOT a change to the gene: give the verdict the abstract supports, and say "antibody" or "drug" under mutation.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on a tau measure and it goes the way the claim says: for example mice with normal CD33 have more phosphorylated tau than CD33 knockout mice), `Contradicts` (goes the other way: for example CD33 knockout mice have more tau pathology), `No difference`, `Mixed` (depends on age, stage, the model or the conditions), `Not compared` (no such comparison on a tau measure). Less neuron loss or less atrophy with no tau measure is `Not compared`, route `No tau step tested`. For `people only`, `review` and `not relevant`, give `Not compared`.
5. **amyloid**: was amyloid-β present in the system where tau was measured? Exactly one of `Yes` (an amyloid model, added Aβ, or plaques present), `No` (a tau-only model or system), `Not stated`.
6. **result**: one line, at most 20 words, plain and specific, on what the paper found for CD33 and tau. Example style: "Tau mice with normal CD33 had more phosphorylated tau than tau mice lacking CD33."
7. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
8. **mutation**: how CD33 was changed (for example "knockout", "knockdown", "overexpression", "short form without exon 2", a named variant such as rs12459419), or "not changed" when CD33 was only measured.

Be strict about `Supports` and `Contradicts`: the abstract must state the paper's own result for the comparison on a tau measure.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation.
