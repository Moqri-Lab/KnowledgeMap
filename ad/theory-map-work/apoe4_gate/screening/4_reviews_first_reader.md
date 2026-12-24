# Screening instructions: reviews on APOE4 and amyloid

## The question
Why do APOE4 carriers have more amyloid-beta (Aβ) in the brain? Reviews are NOT evidence here. We read them only as statements of theory: which account of how apoE (and APOE4) changes brain amyloid does the review put forward?

## Your job
You get one batch file of review papers (JSON list: pmid, year, journal, title, abstract). For EVERY paper read the title and abstract and record the fields below. Judge only from the title and abstract given: no web, no memory of the paper.

## Fields (use exactly these spellings)

`call`: one of
- `central`: explaining how apoE or APOE4 affects amyloid-beta (deposition, aggregation, clearance, production, vascular amyloid) is the review's main subject, and the abstract names at least one mechanism.
- `partial`: the abstract states a mechanism linking apoE to amyloid-beta, but it is one topic among several (e.g. a general APOE-in-AD review covering tau, lipids, inflammation and amyloid), or the review's main subject is something else (a receptor, microglia, cholesterol, therapy) and apoE-to-amyloid is a stated part.
- `not relevant`: the abstract states no mechanism linking apoE to amyloid-beta. Typical cases: amyloid named only as an AD hallmark; subject is tau, cognition, diagnosis, biomarkers, genetics of risk, drug delivery, trial safety (ARIA), atherosclerosis or non-brain amyloid; a comment with no theory content.
When torn between central and partial choose partial. When torn between partial and not relevant, choose partial only if you can quote the mechanism from the abstract.

`theories`: a list of EVERY account the abstract itself names as a way apoE affects amyloid (empty list for `not relevant`), from:
`Aggregation state` (direct apoE-Aβ binding, apoE as chaperone/seed for fibrils, apoE self-aggregation or structure) | `Lipidation` (lipid loading of apoE, ABCA1, HDL-like particles, cholesterol transport) | `Receptor or HSPG` (LDLR, LRP1, VLDLR, heparan sulfate, receptor-mediated clearance or uptake) | `ApoE dose` (amount of apoE) | `Microglial or lysosomal` (microglia, TREM2, astrocyte or endolysosomal uptake and degradation) | `Peripheral or vascular` (liver or plasma apoE, blood-brain barrier, perivascular drainage, CAA) | `Abeta production` (APP processing, secretases) | `Clearance, unspecified` (the abstract says apoE affects Aβ clearance but names no route) | `Other`
`main_theory`: the single account the review most favours, same spellings, or `None or unclear` (use this when it lists several without favouring one, and for `not relevant`).
`stance`: `Argues for one account` | `Surveys several` | `Not stated`
`claim`: ONE sentence, at most 30 words, giving the review's own statement about how apoE affects amyloid, in plain words. For `not relevant` give the reason in at most 15 words.
`basis`: `abstract` or `title only` (abstract empty; then call `not relevant` unless the title itself states a mechanism)

## Output
Write a JSON list to the output path you are given, one object per paper, same order as the input, with keys: pmid, call, theories, main_theory, stance, claim, basis. Then run:

    python3 -I validate_reviews.py <input path> <output path>

and fix the output until it prints OK. Do not edit any other file. Read each paper yourself, in order; do not delegate and do not use a keyword script to make the calls.

Final message: the count of each call, and up to five papers you found hard to call (pmid and one line why).
