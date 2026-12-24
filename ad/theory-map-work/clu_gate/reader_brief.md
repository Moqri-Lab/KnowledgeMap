# Reader brief: clusterin (CLU, apolipoprotein J) and amyloid-β

The map asks: **how does less clusterin lead to more amyloid-β (Aβ) in the brain?** The Alzheimer's risk variants of the CLU gene do not change the protein; they are thought to lower how much clusterin is made. So the comparison judged is **less or no clusterin against normal clusterin**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which clusterin affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on clusterin and Aβ, but that is not the central aim. This includes: papers where clusterin is one of several proteins with no clusterin-specific Aβ result; papers on what clusterin does to cell death, tau, complement or lipids that measure Aβ only in passing; papers that use Aβ only as a treatment to change clusterin levels.
   - `people only`: a study of patients, genetics, imaging, biomarkers (clusterin levels in blood or spinal fluid) or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on clusterin and Aβ (for example "CLU" meaning something else, or another amyloid disease with no Aβ).

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (γ-secretase activity, Aβ42/Aβ40 ratio, APP processing).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, or Aβ is not measured.
4. **verdict** on the route's claim. The comparison is **less or no clusterin against normal clusterin**. These all count as that comparison: a clusterin knockout or knockdown against normal; Aβ without clusterin against Aβ with clusterin added in a test tube; normal clusterin against extra (overexpressed or supplied) clusterin, read the same way round (the lower-clusterin arm is the "less" arm); a risk variant shown to lower clusterin against the normal variant. The claims are:
   - Production: with less clusterin, more Aβ is produced.
   - Aggregation in solution: with less clusterin, Aβ aggregates more or faster.
   - Deposit formation: with less clusterin, deposits start earlier or build up more, in tissue or in the walls of brain vessels.
   - Breakdown by cells: with less clusterin, cells take up or break down less Aβ.
   - Export to blood: with less clusterin, less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly.
   - Clearance from brain: with less clusterin, Aβ leaves the brain's fluid more slowly.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says: for example added clusterin slows aggregation, or knockout mice clear Aβ more slowly), `Contradicts` (goes the other way: for example added clusterin speeds aggregation, or knockout mice have fewer deposits), `No difference`, `Mixed` (depends on dose, the Aβ species, the place or the conditions), `Not compared` (no less-against-normal clusterin comparison on that step: for example clusterin only measured, located or shown to bind Aβ). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for clusterin and Aβ. Example style: "Added clusterin slowed Aβ42 fibril formation in a test tube at a 1:10 ratio."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: how clusterin was changed (for example "knockout", "knockdown", "added clusterin", "overexpression", "risk variant rs11136000"), or "not changed" when clusterin was only measured.

Be strict about `Supports`: the abstract must state the paper's own less-versus-normal clusterin result on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
