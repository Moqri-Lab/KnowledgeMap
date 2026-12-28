# Reader brief: BIN1 (bridging integrator 1, amphiphysin 2) and amyloid-β

The map asks: **how does less BIN1 lead to more amyloid-β (Aβ) in the brain?** The Alzheimer's risk variants near BIN1 lie outside the coding sequence and do not change the protein; which way they move BIN1 levels in the brain is not settled. The map follows the experiments, most of which lower BIN1, so the comparison judged is **reduced or absent BIN1 against normal BIN1**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which BIN1 affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on BIN1 and Aβ, but that is not the central aim. This includes: papers where BIN1 is one of several genes with no BIN1-specific Aβ result; papers on what BIN1 does to lipids, phagocytosis of other cargo, or inflammation that measure Aβ only in passing; papers that use Aβ only as a treatment to change BIN1 levels.
   - `people only`: a study of patients, genetics, imaging, biomarkers or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on BIN1 and Aβ.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (γ-secretase activity, Aβ42/Aβ40 ratio, APP processing).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, or Aβ is not measured.
4. **verdict** on the route's claim. The comparison is **reduced or absent BIN1 against normal BIN1**. These all count: a knockout, one-copy loss or knockdown against normal; a variant shown to lower BIN1 against the normal form; normal against extra (overexpressed) BIN1, read the same way round (the lower-BIN1 arm is the "less" arm). The claims are:
   - Production: with less BIN1, more Aβ is produced (APP is made, trafficked or cut so that more Aβ results).
   - Aggregation in solution: with less BIN1, Aβ aggregates more or faster.
   - Deposit formation: with less BIN1, deposits start earlier or build up more, in tissue or in the walls of brain vessels.
   - Breakdown by cells: with less BIN1, cells take up or break down less Aβ.
   - Export to blood: with less BIN1, less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly.
   - Clearance from brain: with less BIN1, Aβ leaves the brain's fluid more slowly.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says), `Contradicts` (goes the other way), `No difference`, `Mixed` (depends on the Aβ species, the cell type, age or the conditions), `Not compared` (no less-against-normal BIN1 comparison on that step: for example BIN1 only measured or located). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for BIN1 and Aβ. Example style: "Abca7 knockout microglia took up less oligomeric Aβ than normal microglia."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: how BIN1 was changed (for example "knockout", "one-copy loss", "knockdown", "overexpression", "loss-of-function variant"), or "not changed" when BIN1 was only measured.

Be strict about `Supports`: the abstract must state the paper's own less-versus-normal BIN1 result on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
