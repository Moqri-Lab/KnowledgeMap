# Reader brief: ABCA7 and amyloid-β

The map asks: **how does less or faulty ABCA7 lead to more amyloid-β (Aβ) in the brain?** The Alzheimer's risk variants of ABCA7 include rare variants that stop the protein being made, so the comparison judged is **reduced, absent or faulty ABCA7 against normal ABCA7**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which ABCA7 affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on ABCA7 and Aβ, but that is not the central aim. This includes: papers where ABCA7 is one of several genes with no ABCA7-specific Aβ result; papers on what ABCA7 does to lipids, phagocytosis of other cargo, or inflammation that measure Aβ only in passing; papers that use Aβ only as a treatment to change ABCA7 levels.
   - `people only`: a study of patients, genetics, imaging, biomarkers or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on ABCA7 and Aβ.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (γ-secretase activity, Aβ42/Aβ40 ratio, APP processing).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, or Aβ is not measured.
4. **verdict** on the route's claim. The comparison is **reduced, absent or faulty ABCA7 against normal ABCA7**. These all count: a knockout, one-copy loss or knockdown against normal; a risk or loss-of-function variant against the normal form; normal against extra (overexpressed) ABCA7, read the same way round (the lower-ABCA7 arm is the "less" arm). The claims are:
   - Production: with less or faulty ABCA7, more Aβ is produced (APP is made, trafficked or cut so that more Aβ results).
   - Aggregation in solution: with less or faulty ABCA7, Aβ aggregates more or faster.
   - Deposit formation: with less or faulty ABCA7, deposits start earlier or build up more, in tissue or in the walls of brain vessels.
   - Breakdown by cells: with less or faulty ABCA7, cells take up or break down less Aβ.
   - Export to blood: with less or faulty ABCA7, less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly.
   - Clearance from brain: with less or faulty ABCA7, Aβ leaves the brain's fluid more slowly.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says), `Contradicts` (goes the other way), `No difference`, `Mixed` (depends on the Aβ species, the cell type, age or the conditions), `Not compared` (no less-against-normal ABCA7 comparison on that step: for example ABCA7 only measured or located). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for ABCA7 and Aβ. Example style: "Abca7 knockout microglia took up less oligomeric Aβ than normal microglia."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: how ABCA7 was changed (for example "knockout", "one-copy loss", "knockdown", "overexpression", "loss-of-function variant"), or "not changed" when ABCA7 was only measured.

Be strict about `Supports`: the abstract must state the paper's own less-versus-normal ABCA7 result on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
