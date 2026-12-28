# Reader brief: apolipoprotein E (APOE) and amyloid-β

The map asks: **how does APOE4 lead to more amyloid-β (Aβ) in the brain?** APOE4 is one of three common forms of the APOE gene (ε2, ε3, ε4). So the comparison judged is **APOE4 against APOE3 or APOE2**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which apoE affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on apoE and Aβ, but that is not the central aim. This includes: papers where apoE is one of several proteins with no apoE-specific Aβ result; papers on what apoE does to tau, lipids, inflammation or cell death that measure Aβ only in passing; papers that study apoE's own behaviour without measuring Aβ.
   - `people only`: a study of patients, carriers, genetics, imaging, biomarkers (apoE or Aβ in blood or spinal fluid) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on apoE and Aβ (for example another amyloid disease with no Aβ, or lipid disorders).

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (APP processing, secretase activity, Aβ42/Aβ40 ratio).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, Aβ is not measured, or the result is only about binding to Aβ.
4. **verdict** on the route's claim. The comparison is **APOE4 against APOE3 or APOE2**. These all count as that comparison: apoE4 protein against apoE3 or apoE2 protein in a test tube or on cells; cells or animals carrying human APOE4 against those carrying APOE3 or APOE2. A comparison of apoE against no apoE (knockout, or apoE added to Aβ), or of more against less apoE, is NOT that comparison. The claims are:
   - Production: apoE4 raises the production of Aβ from its precursor more than apoE3 or apoE2.
   - Aggregation in solution: with apoE4, Aβ aggregates into oligomers or fibrils more, or faster, than with apoE3 or apoE2 (or apoE4 holds aggregation back less).
   - Deposit formation: Aβ deposits start earlier or build up more, in tissue or in the walls of brain vessels, with apoE4 than with apoE3 or apoE2.
   - Breakdown by cells: cells take up or break down less Aβ with apoE4 than with apoE3 or apoE2.
   - Export to blood: less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly, with apoE4 than with apoE3 or apoE2.
   - Clearance from brain: Aβ leaves the brain's interstitial fluid, drains along vessels or reaches the cerebrospinal fluid more slowly with apoE4 than with apoE3 or apoE2.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says: for example apoE4 mice clear Aβ from interstitial fluid more slowly than apoE3 mice), `Contradicts` (goes the other way: for example apoE4 cells take up more Aβ than apoE3 cells), `No difference`, `Mixed` (depends on dose, the Aβ species, the place or the conditions), `Not compared` (no such comparison on that step: for example apoE only measured, located in plaques or shown to bind Aβ; apoE knockout against normal with no comparison of forms). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for apoE and Aβ. Example style: "ApoE4 mice cleared Aβ from interstitial fluid more slowly than apoE3 mice."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: what about apoE was varied. Write exactly "ε4 against ε3 or ε2" when forms of apoE are compared (add other changes after a semicolon). Otherwise name it: "knockout", "one copy lost", "knockdown", "overexpression", "added apoE", a named rare variant (for example "Christchurch R136S"), "fragment", "lipid loading", or "not changed" when apoE was only measured.

Be strict about `Supports`: the abstract must state the paper's own result for the comparison on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
