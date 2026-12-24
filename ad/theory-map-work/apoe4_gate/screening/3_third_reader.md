# Third reader: settling disagreements

Read 1_first_reader.md first (the question and the calls). You get the papers on which the first reader called `partial` and the second reader called `not relevant` (or the reverse), with the title, abstract and each reader's call and note. Read each abstract yourself and decide between `partial` and `not relevant`. Do not simply side with one reader. Judge only from the title and abstract; no web, no memory of the paper.

Choose `partial` only if the abstract reports a result of the paper's own that relates apoE (its presence, amount, isoform or a variant) to amyloid-beta (level, deposition, aggregation, binding, uptake, clearance, production, or co-deposition in plaques or vessels), or a result on apoE's own structure, stability, self-aggregation, lipidation or breakdown. Apply these consistently:
- A measure of APP processing or secretion with no Aβ measured: not relevant.
- Amyloid that is not Aβ (AA, ADan, gelsolin, S100A9, NAC, islet amyloid): not relevant.
- A drug or other factor tested in APOE4 mice where apoE is not varied or compared: not relevant, unless the abstract reports a result about apoE itself.
- apoE shown inside or bound to Aβ plaques, with that stated as a result: partial.
- Title only, with no result stated: not relevant.
- Biomarker or prediction studies where APOE is only a stratifier or modifier: not relevant.

Output: a JSON list, same order as the input, one object per paper: `pmid`, `call` (`partial` or `not relevant`), `reason` (at most 20 words).
