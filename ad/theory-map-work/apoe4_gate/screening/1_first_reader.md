# Screening instructions: APOE4 and amyloid

## The question
Why do APOE4 carriers have more amyloid-beta (Aβ) in the brain? We are collecting papers whose own data bear on HOW apoE (and APOE4 in particular) changes brain amyloid: its deposition, aggregation, seeding, clearance, degradation, production, or vascular amyloid (CAA).

## Your job
You get one batch file of papers (JSON list: pmid, year, journal, title, abstract). For EVERY paper, read the title and abstract and record the fields below. Judge only from the title and abstract given. Do not look papers up, do not use the web, and do not fill in facts from memory of the paper: if the abstract does not say it, record "Not stated" or the most cautious option.

## Fields (use exactly these spellings)

`call`: one of
- `direct`: the paper's CENTRAL aim is a mechanism by which apoE or an APOE isoform/variant affects amyloid-beta, and it reports its own data on it (e.g. apoE isoforms compared for Aβ binding, fibril formation, clearance, plaque load; apoE manipulated and amyloid measured as a main outcome).
- `partial`: the paper has its own data bearing on apoE's effect on amyloid, but it is not the central aim, or amyloid is one of several outcomes, or apoE is studied with no isoform comparison, or it is an observation in people or human tissue relating APOE genotype/apoE to amyloid. Also `partial`: a paper on apoE's own behaviour (its structure, stability, self-aggregation, lipidation or breakdown, by isoform or variant) even when no amyloid is measured; set `amyloid_measured` to `No`.
- `not relevant`: no data of its own on apoE's effect on amyloid. Typical cases: outcome is cognition, tau, atrophy, synapses, inflammation, lipids or behaviour with amyloid only as background or as a model the experiment is run in; apoE used as a drug-delivery ligand or nanoparticle coating; atherosclerosis or non-brain amyloid (serum amyloid A, islet amyloid, systemic amyloidosis); diagnostic or biomarker prediction; clinical trial safety (e.g. ARIA) by genotype; genetics of disease risk without an amyloid measure.
When torn between direct and partial, choose partial. A paper read from its title only is never `direct`. When torn between partial and not relevant, choose partial only if you can name the amyloid measurement and how apoE relates to it.

`design`: `Experiment` | `Observation` | `Not stated`
`system`: `Test tube` (purified proteins, cell-free, simulation) | `Cells` | `Animal` | `Human tissue` (autopsy/biopsy tissue) | `Living people` (imaging, CSF, plasma, cohorts) | `Not stated`. If several, pick the one the main amyloid result comes from.
`comparison`: `APOE4 vs another isoform` | `Another APOE variant` (e.g. Christchurch, E2 only) | `ApoE changed` (knockout, knockdown, overexpression, antibody, dose; no isoform comparison) | `None`
`cause`: was a proposed cause (a mechanism step between apoE and amyloid) `Manipulated` | `Measured alongside` | `Not examined`
`amyloid_measured`: `Yes` | `No`
`theory`: which account the paper's data speak to, one of: `Aggregation state` (apoE self-aggregation, seeding, direct apoE-Aβ binding and fibril formation) | `Lipidation` (lipid loading of apoE, ABCA1, HDL-like particles) | `Receptor or HSPG` (LDLR, LRP1, VLDLR, heparan sulfate, receptor-mediated clearance or uptake) | `ApoE dose` (amount of apoE regardless of isoform) | `Microglial or lysosomal` (microglia, TREM2, endolysosomal handling, astrocyte uptake and degradation) | `Peripheral or vascular` (liver apoE, blood-brain barrier, perivascular drainage, CAA) | `Abeta production` (APP processing, BACE1, secretases) | `None or unclear`
`key_finding`: ONE sentence, at most 30 words, stating the paper's own result about apoE and amyloid in plain words. For `not relevant` papers give the reason in at most 15 words instead.
`basis`: `abstract` or `title only` (when the abstract is empty)

For `not relevant` papers you may set design/system/comparison/cause/amyloid_measured/theory to the cautious values (`Not stated`, `None`, `Not examined`, `No`, `None or unclear`) without further thought.

## Calibration
`examples.json` in the same folder lists papers already judged, with their call. Read it first to match the standard. About one relevant paper in three is `direct`.

## Output
Write a JSON list to the output path you are given, one object per paper, in the same order as the input, with keys: pmid, call, design, system, comparison, cause, amyloid_measured, theory, key_finding, basis. Then run:

    python3 -I validate.py <input path> <output path>

and fix the output until it prints OK. Do not edit any other file. Work through the batch yourself in order; do not delegate to other agents and do not write a keyword script to make the calls: each paper must be read.

Your final message: the count of each call, and up to five papers you found hard to call (pmid and one line why).
