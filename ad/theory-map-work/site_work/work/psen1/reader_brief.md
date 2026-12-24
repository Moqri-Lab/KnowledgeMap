# Reader brief: PSEN1 and amyloid-β

The map asks: **how do disease mutations in PSEN1 (presenilin 1) lead to more amyloid-β (Aβ) in the brain?** Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which PSEN1, or a PSEN1 mutation, affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on PSEN1 and Aβ, but that is not the central aim. This includes: papers that use a PSEN1-mutant mouse (for example PS1/APP mice) only as a disease model to test a drug, diet or another gene; papers where PSEN1 is one of several genes with no PSEN1-specific Aβ result; papers on what PSEN1 does to calcium, mitochondria, autophagy or cell death that measure Aβ only in passing.
   - `people only`: a study of patients, families, genetics, imaging, biomarkers or autopsy tissue with no experiment (a case report of a new PSEN1 variant with no functional test belongs here; a case report that also tests the variant in cells is `direct` or `partial`).
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on PSEN1 and Aβ (for example "PS1" meaning something else).
2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (γ-secretase activity, Aβ42/Aβ40 ratio, APP processing).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, or Aβ is not measured.
4. **verdict** on the route's claim. The comparison is **a disease-linked PSEN1 mutation against normal (wild-type) PSEN1**. The claims are:
   - Production: a PSEN1 mutation raises the amount of Aβ made, or the share of it that is Aβ42, compared with normal PSEN1.
   - Aggregation in solution: Aβ aggregates more or faster with mutant PSEN1.
   - Deposit formation: deposits start earlier or build up more with mutant PSEN1.
   - Breakdown by cells: cells take up or break down less Aβ with mutant PSEN1.
   - Export to blood / Clearance from brain: Aβ leaves more slowly with mutant PSEN1.
   Verdict is exactly one of: `Supports` (the paper's own data make the mutant-versus-normal comparison on that step and it goes the way the claim says), `Contradicts` (goes the other way), `No difference`, `Mixed` (depends on the mutation, the Aβ species or the conditions), `Not compared` (no mutant-versus-normal PSEN1 comparison on that step: for example a knockout or knockdown of PSEN1, PSEN1 compared only with PSEN2, or a mutant mouse with no normal-PSEN1 control). For `people only`, `review`, `not relevant` and `No step tested`, use `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for PSEN1 and Aβ. Example style: "M146L PSEN1 raised the Aβ42/40 ratio in transfected cells; total Aβ unchanged."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: the PSEN1 mutation(s) studied (for example M146L, L286V, A246E, ΔE9), or "knockout", "wild-type only", or "not stated".

Be strict about `Supports`: the abstract must state the paper's own mutant-versus-normal result on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
