# Reader brief: PICALM and amyloid-β

The map asks: **how does less PICALM lead to more amyloid-β (Aβ) in the brain?** The Alzheimer's risk variants of PICALM do not change the protein and are thought to act through how much PICALM is made, so the comparison judged is **reduced or absent PICALM against normal PICALM**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which PICALM affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on PICALM and Aβ, but that is not the central aim. This includes: papers where PICALM is one of several genes with no PICALM-specific Aβ result; papers on what PICALM does to tau, autophagy, endocytosis of other cargo, or iron that measure Aβ only in passing; papers that use Aβ only as a treatment to change PICALM levels.
   - `people only`: a study of patients, genetics, imaging, biomarkers or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on PICALM and Aβ.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (γ-secretase activity, Aβ42/Aβ40 ratio, APP processing).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, or Aβ is not measured.
4. **verdict** on the route's claim. The comparison is **reduced or absent PICALM against normal PICALM**. These all count: a knockout, one-copy loss or knockdown against normal; a variant shown to lower PICALM against the normal form; normal against extra (overexpressed) PICALM, read the same way round (the lower-PICALM arm is the "less" arm). The claims are:
   - Production: with less PICALM, more Aβ is produced (APP is made, trafficked or cut so that more Aβ results).
   - Aggregation in solution: with less PICALM, Aβ aggregates more or faster.
   - Deposit formation: with less PICALM, deposits start earlier or build up more, in tissue or in the walls of brain vessels.
   - Breakdown by cells: with less PICALM, cells take up or break down less Aβ.
   - Export to blood: with less PICALM, less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly.
   - Clearance from brain: with less PICALM, Aβ leaves the brain's fluid more slowly.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says), `Contradicts` (goes the other way), `No difference`, `Mixed` (depends on the Aβ species, the cell type, age or the conditions), `Not compared` (no less-against-normal PICALM comparison on that step: for example PICALM only measured or located). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for PICALM and Aβ. Example style: "Picalm one-copy loss slowed Aβ clearance across the blood-brain barrier in mice."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: how PICALM was changed (for example "knockout", "one-copy loss", "knockdown", "overexpression", "risk variant"), or "not changed" when PICALM was only measured.

Be strict about `Supports`: the abstract must state the paper's own less-versus-normal PICALM result on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
