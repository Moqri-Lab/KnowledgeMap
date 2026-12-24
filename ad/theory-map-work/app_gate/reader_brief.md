# Reader brief: APP and amyloid-β

The map asks: **how do disease mutations in APP (the amyloid precursor protein gene) lead to more amyloid-β (Aβ) in the brain?** Judge every paper ONLY from the title and abstract given. Do not search the web and do not use memory of the full paper.

For each paper give:

1. **call**, exactly one of:
   - `direct`: the paper's central aim is a mechanism by which a disease mutation in APP affects Aβ, with its own experimental data (test tube, cells or animals).
   - `partial`: its own data bear on APP mutations and Aβ, but that is not the central aim. This includes: papers that use a mutant-APP mouse or cell line only as a disease model, to describe its pathology or behaviour or to test a drug or another gene; papers on normal APP processing or function that mention mutations only as background; papers where APP is one of several genes with no APP-mutation result.
   - `people only`: a study of patients, families, genetics, imaging, biomarkers or autopsy tissue with no experiment (a report of a new APP variant with no functional test belongs here; a report that also tests the variant in cells is `direct` or `partial`).
   - `review`: a review with no data of its own.
   - `not relevant`: nothing on APP mutations and Aβ (for example "APP" meaning something else, or a mutation word used only for another gene).
   **Peptide studies (added for batch 7).** A study of synthetic Aβ peptide carrying a disease mutation that lies inside Aβ (Dutch E22Q = E693Q, Flemish A21G = A692G, and others the abstract names) counts as a study of that APP mutation. It is `direct` when its central aim is how the mutant peptide differs from normal Aβ. Its route is the step tested: aggregation or fibril formation in solution is `Aggregation in solution`; breakdown by an enzyme or by cells is `Breakdown by cells`; passage across the blood-brain barrier is `Export to blood`. Toxicity to cells, binding to other proteins, or structure alone, with no such step, is `No step tested`. The verdict needs the paper's own mutant-against-normal peptide comparison on that step. Other amyloid diseases (transthyretin, cystatin C, haemoglobin and so on) are `not relevant`.

2. **system**: Test tube, Cells, Animal, Human tissue, Living people, or Not stated (the system of the main Aβ result).
3. **route**: the ONE step in the life of Aβ that the paper's main Aβ result is about, exactly one of:
   - `Production`: how much Aβ is cut from its precursor APP, or what share of it is Aβ42 (γ-secretase activity, Aβ42/Aβ40 ratio, APP processing).
   - `Aggregation in solution`: Aβ clumping into oligomers or fibrils.
   - `Deposit formation`: plaques or vessel-wall amyloid in tissue, when the paper studies how or when deposits form.
   - `Breakdown by cells`: uptake or breakdown of Aβ by cells (neurons, astrocytes, microglia), including lysosomes and autophagy acting on Aβ.
   - `Export to blood`: Aβ crossing the blood-brain barrier.
   - `Clearance from brain`: Aβ leaving with interstitial or cerebrospinal fluid.
   - `No step tested`: Aβ or plaque load is only an outcome measure, or Aβ is not measured.
4. **verdict** on the route's claim. The comparison is **a disease-linked APP mutation against normal (wild-type) APP**. Disease-linked mutations include Swedish (K670N/M671L), London (V717I) and the other codon 717 mutations (V717F, V717G), Dutch (E693Q), Flemish (A692G) and others the abstract calls familial or pathogenic. The claims are:
   - Production: an APP mutation raises the amount of Aβ made, or the share of it that is Aβ42, compared with normal APP.
   - Aggregation in solution: Aβ carrying the mutation aggregates more or faster than normal Aβ (for mutations that lie inside the Aβ sequence, such as Dutch).
   - Deposit formation: deposits start earlier or build up more with mutant APP than with normal APP.
   - Breakdown by cells: cells take up or break down less Aβ with mutant APP.
   - Export to blood / Clearance from brain: Aβ leaves more slowly with mutant APP.
   Verdict is exactly one of: `Supports` (the paper's own data make the mutant-versus-normal comparison on that step and it goes the way the claim says), `Contradicts` (goes the other way), `No difference`, `Mixed` (depends on the mutation, the Aβ species or the conditions), `Not compared` (no mutant-versus-normal APP comparison on that step: for example normal APP only, more or less normal APP, an APP knockout, an engineered mutation not linked to disease, or a mutant-APP mouse with no normal-APP control). For `people only`, `review` and `not relevant`, give `Not compared`.
5. **result**: one line, at most 20 words, plain and specific, on what the paper found for the APP mutation and Aβ. Example style: "Swedish APP raised secreted Aβ six-fold over normal APP in transfected cells."
6. **finding**: one sentence, at most 30 words, summarising the paper's main finding.
7. **mutation**: the APP mutation(s) studied (for example Swedish, V717I, V717F, E693Q, A692G), or "knockout", "wild-type only", or "not stated".

Be strict about `Supports`: the abstract must state the paper's own mutant-versus-normal APP result on that step.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation.
