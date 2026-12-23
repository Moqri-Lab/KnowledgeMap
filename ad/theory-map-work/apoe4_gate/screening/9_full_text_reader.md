# Full-text reader instructions (timeline papers)

The timeline of the map shows a small set of key papers. Each entry was written from the abstract only. Your job is to read each paper in full and check its entry.

The map asks one question: **by what route does the APOE4 variant lead to more amyloid-β (Aβ) in the brain?** Routes: Binding (apoE4 binds soluble Aβ less well); Fibril and plaque formation; Receptor or HSPG (clearance through receptors); ApoE dose (amount of apoE); Peripheral or vascular (vessel clearance, vessel amyloid); Abeta production; Microglial or lysosomal (breakdown by glia and enzymes); Lipidation; None or unclear (effect shown, route not tested).

Your input file lists papers with: pmid, citation, file (the full text as plain text), and the current entry (`story`, `finding`, `route`, `apoe4_result`, `system`). Read the whole text of each paper: introduction, methods, every results section and figure legend, and the discussion. Do not rely on the abstract, on memory of the paper, or on the web. Do not delegate and do not use keyword scripts in place of reading.

For each paper write one object with these keys:
- `pmid`
- `read`: "full" if the file held the full paper, "partial" if sections were missing (say which in `notes`)
- `finding`: one or two plain sentences giving the main result on apoE and Aβ as the full text shows it, with the key numbers (fold changes, ages, n per group, doses) and the model or preparation used. Must be supported by the results, not only the discussion.
- `entry_accurate`: "yes", "minor" (imprecise or missing an important qualifier) or "no" (the current story or finding states something the paper does not show)
- `corrections`: what exactly is wrong or missing in the current `story` or `finding`, quoting the paper's own numbers. Empty string if none.
- `route`: the route the paper's own data test (one from the list above), and `route_agrees` true/false against the current one
- `apoe4_result`: for the route's claim, `E4 more`, `E4 less`, `No difference`, `Mixed` or `Not compared`, judged from the results
- `not_in_abstract`: up to three things that matter for the question and are only visible in the full text: a result that cuts against the headline, a control that failed, a limit the authors state, an isoform comparison that was or was not made, which species of apoE or Aβ was used, the age at which an effect appears or reverses
- `links`: papers this one says it builds on, confirms or contradicts, on apoE and Aβ specifically (first author and year, one clause each, at most four)
- `story`: a proposed timeline line of at most 45 words, plain language for a general reader, opening with a short phrase that says what this paper adds, then the result with its main number. Only claims the full text supports.
- `notes`: anything else worth knowing, or ""

Write the JSON list, in input order, to the output path you are given. Edit no other file. Your final message: for each paper one line with pmid, entry_accurate, and the correction if any.
