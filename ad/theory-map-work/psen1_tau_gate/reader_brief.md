# Reader brief: PSEN1 (presenilin 1) and tau

The map asks: **do disease mutations in PSEN1 (presenilin 1) lead to more tau pathology in the brain?**  So the comparison judged is **a disease-linked PSEN1 mutation against normal (wild-type) PSEN1**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is how PSEN1 affects tau, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on PSEN1 and tau, but that is not the central aim, or tau is only one of several outcomes.
   - `people only`: a study of patients, genetics, imaging, biomarkers (for example mutation carriers and tau in spinal fluid) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on PSEN1 and tau.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main tau result).
3. **route**: what the paper's main tau result measures, exactly one of:
   - `Phosphorylation`: how much tau is phosphorylated (phospho-tau, AT8, PHF1 and similar), or the kinases acting on tau.
   - `Aggregation`: tau aggregates, tangles, insoluble tau, or neuritic-plaque tau in tissue.
   - `Spread`: seeding or spread of tau from cell to cell or region to region, including uptake of tau by cells.
   - `No tau step tested`: tau is not measured; or only total tau or the tau gene's expression is measured; or the result is only about damage that follows tau (neuron loss, atrophy, inflammation, behaviour) with no measure of tau itself; or the result is only about binding to tau.
4. **verdict** on ONE claim: **With a disease mutation in PSEN1, there is more tau pathology than with normal PSEN1: more phosphorylated tau, more aggregated tau or tangles, or wider seeding or spread.** These all count as the comparison: a named disease mutation (for example M146L, L286V, A246E or ΔE9) against wild-type PSEN1, in cells, animals or a test tube. A PSEN1 knockout or knockdown is NOT a disease mutation: give the verdict `Not compared` and say "knockout" or "knockdown" under mutation. 
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on a tau measure and it goes the way the claim says: for example M146L, L286V, A246E or ΔE9 PSEN1 cells have more phosphorylated tau than wild-type cells), `Contradicts` (goes the other way: for example mutant PSEN1 mice have less phosphorylated tau), `No difference`, `Mixed` (depends on age, stage, the model or the conditions), `Not compared` (no such comparison on a tau measure). Less neuron loss or less atrophy with no tau measure is `Not compared`, route `No tau step tested`. A mouse that carries a PSEN1 mutation together with mutant APP or mutant tau counts only when it is compared with the same mouse without the PSEN1 mutation; a multi-transgenic mouse (for example 3xTg or 5XFAD) compared only with a normal mouse is `Not compared`. For `people only`, `review` and `not relevant`, give `Not compared`.
5. **amyloid**: was amyloid-β present in the system where tau was measured? Exactly one of `Yes` (an amyloid model, added Aβ, or plaques present), `No` (a tau-only model or system), `Not stated`.
6. **result**: one line, at most 20 words, plain and specific, on what the paper found for PSEN1 and tau. Example style: "M146L PSEN1 neurons had more phosphorylated tau than neurons with normal PSEN1."
7. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
8. **mutation**: the PSEN1 mutation(s) studied, each by name (for example M146L, L286V, A246E, ΔE9), or "knockout", "knockdown", "wild-type only", or "not stated". Many PSEN1 mice also carry mutant APP or mutant tau: name only the PSEN1 change here.

Be strict about `Supports` and `Contradicts`: the abstract must state the paper's own result for the comparison on a tau measure.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation.
