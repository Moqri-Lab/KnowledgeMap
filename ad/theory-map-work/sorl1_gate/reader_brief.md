# Reader brief: SORL1 (SORLA, LR11) and amyloid-β

The map asks: **how does loss of SORL1 lead to more amyloid-β (Aβ) in the brain?** The Alzheimer's variants of SORL1 lower or disable the SORLA protein. So the comparison judged is **reduced, absent or faulty SORL1 against normal SORL1**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which SORL1 affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on SORL1 and Aβ, but that is not the central aim. This includes: papers where SORL1 is one of several proteins with no SORL1-specific Aβ result; papers on what SORL1 does to other cargo, tau or endosomes that measure Aβ only in passing.
   - `people only`: a study of patients, genetics, imaging, biomarkers or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on SORL1 and Aβ.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (APP processing, secretase activity, Aβ42/Aβ40 ratio).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, Aβ is not measured, or the result is only about binding to Aβ.
4. **verdict** on the route's claim. The comparison is **reduced, absent or faulty SORL1 against normal SORL1**. These all count as that comparison: a SORL1 knockout, knockdown or loss of one copy against normal; a disease variant or engineered faulty SORL1 against normal SORL1; normal against extra (overexpressed) SORL1, read the same way round (the lower-SORL1 arm is the "less" arm). The claims are:
   - Production: with reduced, absent or faulty SORL1, more Aβ is produced: the precursor protein (APP) is made, trafficked or cut so that more Aβ results.
   - Aggregation in solution: with reduced, absent or faulty SORL1, Aβ aggregates faster in solution.
   - Deposit formation: with reduced, absent or faulty SORL1, Aβ deposits start earlier or build up more in tissue or vessel walls.
   - Breakdown by cells: with reduced, absent or faulty SORL1, cells take up or break down less Aβ.
   - Export to blood: with reduced, absent or faulty SORL1, less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly.
   - Clearance from brain: with reduced, absent or faulty SORL1, Aβ leaves the brain's fluid more slowly.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says: for example SORL1 knockout neurons secrete more Aβ; overexpressed SORL1 lowers Aβ), `Contradicts` (goes the other way: for example SORL1 knockout lowers Aβ), `No difference`, `Mixed` (depends on dose, the Aβ species, the place or the conditions), `Not compared` (no such comparison on that step: for example SORL1 only measured or located). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for SORL1 and Aβ. Example style: "SORL1 knockout neurons secreted more Aβ40 and Aβ42 than isogenic controls."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: how SORL1 was changed (for example "knockout", "one copy lost", "knockdown", "overexpression", a named variant such as "Y1816C" or "p.Gly511Arg", "engineered mutant lacking the tail"), or "not changed" when SORL1 was only measured.

Be strict about `Supports`: the abstract must state the paper's own result for the comparison on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
