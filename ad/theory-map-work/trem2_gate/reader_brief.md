# Reader brief: TREM2 and amyloid-β

The map asks: **how does loss of TREM2 function lead to more amyloid-β (Aβ) in the brain?** The Alzheimer's variants of TREM2 (for example R47H) weaken the receptor. So the comparison judged is **reduced, absent or faulty TREM2 against normal TREM2**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which TREM2 affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on TREM2 and Aβ, but that is not the central aim. This includes: papers on how microglia respond to plaques (clustering, gene expression, metabolism) or on tau, with Aβ only an outcome or not the aim.
   - `people only`: a study of patients, genetics, imaging, biomarkers (soluble TREM2 in spinal fluid) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on TREM2 and Aβ.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (APP processing, secretase activity, Aβ42/Aβ40 ratio).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, Aβ is not measured, or the result is only about binding to Aβ.
4. **verdict** on the route's claim. The comparison is **reduced, absent or faulty TREM2 against normal TREM2**. These all count as that comparison: a TREM2 knockout, knockdown or loss of one copy against normal; a disease variant (R47H, R62H and others) against normal TREM2; normal against extra TREM2 (overexpression), read the same way round. A drug or antibody that activates TREM2 is NOT a change to the gene: give the verdict the abstract supports, and say "activating antibody" or "agonist" under mutation. The claims are:
   - Production: with reduced, absent or faulty TREM2, more Aβ is produced.
   - Aggregation in solution: with reduced, absent or faulty TREM2, Aβ aggregates faster in solution.
   - Deposit formation: with reduced, absent or faulty TREM2, Aβ deposits start earlier or build up more, in tissue or in the walls of brain vessels.
   - Breakdown by cells: with reduced, absent or faulty TREM2, cells take up or break down less Aβ.
   - Export to blood: with reduced, absent or faulty TREM2, less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly.
   - Clearance from brain: with reduced, absent or faulty TREM2, Aβ leaves the brain's fluid more slowly.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says: for example TREM2 knockout microglia take up less Aβ), `Contradicts` (goes the other way: for example TREM2 knockout mice have fewer deposits), `No difference`, `Mixed` (depends on dose, the Aβ species, the place or the conditions), `Not compared` (no such comparison on that step: for example TREM2 only measured; how microglia cluster round plaques with no Aβ step measured). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for TREM2 and Aβ. Example style: "TREM2 knockout microglia took up less Aβ42 than wild-type microglia."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: how TREM2 was changed (for example "knockout", "one copy lost", "knockdown", "overexpression", a named variant such as "R47H", "activating antibody"), or "not changed" when TREM2 was only measured.

Be strict about `Supports`: the abstract must state the paper's own result for the comparison on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
