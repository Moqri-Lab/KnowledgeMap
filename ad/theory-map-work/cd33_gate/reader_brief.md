# Reader brief: CD33 and amyloid-β

The map asks: **how does more or full-length CD33 lead to more amyloid-β (Aβ) in the brain?** CD33 is a receptor that restrains microglia. The common risk allele gives more full-length CD33; the protective allele favours a short form that lacks exon 2 and the sialic-acid-binding domain. So here the harmful direction is MORE CD33, and the comparison judged is **more or full-length CD33 against reduced, absent or short-form (exon 2 skipped) CD33**. Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which CD33 affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on CD33 and Aβ, but that is not the central aim. This includes: papers where CD33 is one of several genes with no CD33-specific Aβ result; papers on what CD33 does to microglial signalling, phagocytosis of other cargo, or inflammation that measure Aβ only in passing; papers that use Aβ only as a treatment to change CD33 levels.
   - `people only`: a study of patients, genetics, imaging, biomarkers or autopsy tissue with no experiment.
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on CD33 and Aβ.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (γ-secretase activity, Aβ42/Aβ40 ratio, APP processing).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, or Aβ is not measured.
4. **verdict** on the route's claim. The comparison is **more or full-length CD33 against reduced, absent or short-form (exon 2 skipped) CD33**. These all count: normal CD33 against a knockout, one-copy loss or knockdown (normal is the "more" arm); extra (overexpressed) CD33 against normal; the risk allele or full-length form against the protective allele or the short form without exon 2. An antibody or small molecule that acts on CD33 is NOT a change to the gene: give the verdict the abstract supports, and say "antibody" or "drug" under mutation. The claims are:
   - Production: with more or full-length CD33, more Aβ is produced (APP is made, trafficked or cut so that more Aβ results).
   - Aggregation in solution: with more or full-length CD33, Aβ aggregates more or faster.
   - Deposit formation: with more or full-length CD33, deposits start earlier or build up more, in tissue or in the walls of brain vessels.
   - Breakdown by cells: with more or full-length CD33, cells take up or break down less Aβ.
   - Export to blood: with more or full-length CD33, less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly.
   - Clearance from brain: with more or full-length CD33, Aβ leaves the brain's fluid more slowly.
   Verdict is exactly one of: `Supports` (the paper's own data make the comparison on that step and it goes the way the claim says), `Contradicts` (goes the other way), `No difference`, `Mixed` (depends on the Aβ species, the cell type, age or the conditions), `Not compared` (no more-against-less CD33 comparison on that step: for example CD33 only measured or located). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for CD33 and Aβ. Example style: "Microglia with normal CD33 took up less Aβ42 than CD33 knockout microglia."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: how CD33 was changed (for example "knockout", "knockdown", "overexpression", "short form without exon 2", a named variant such as rs12459419), or "not changed" when CD33 was only measured.

Be strict about `Supports`: the abstract must state the paper's own more-versus-less CD33 result on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
