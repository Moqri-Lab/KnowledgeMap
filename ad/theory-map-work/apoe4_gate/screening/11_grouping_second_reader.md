# Grouping second reader

Input: the same papers as the grouping reader (pmid, title, system, abstract), each with the first reader's answer under `first_reader` (`apoe_variable`, `abeta_step`, `other_steps`, `mechanism`).

Read `screening/10_grouping_reader.md` for the questions and the allowed values. Read every abstract in full and judge each paper yourself, from the title and abstract only. Be sceptical: do not accept the first reader's tag because it is plausible; check it against the words of the abstract. Change a tag only when the abstract supports a different value better, not for a matter of taste.

Check in particular:

- `Deposition in tissue` given to a paper whose main result is really about another step (the plaque count is only the readout of a tested uptake, receptor, clearance or production step). In that case the tested step is `abeta_step` and `Deposition in tissue` moves to `other_steps`.
- `Other` given where a listed value fits.
- `Isoform` given where the main result depends on the amount of apoE, its lipid, its structure or its cell source.

One further question, for every paper whose final `abeta_step` is `Deposition in tissue`:

`deposition_role`:
- `Mechanism`: the paper tests how deposits form or what form they take (seeding, timing of first deposits, fibrillar against diffuse plaques, plaque compaction, apoE inside deposits).
- `Readout`: the amount of plaque or amyloid is measured as an outcome of changing apoE, with nothing about how deposits form.

For all other papers set `deposition_role` to an empty string.

Output: a JSON list in input order, one object per paper, with keys `pmid`, `apoe_variable`, `abeta_step`, `other_steps`, `mechanism`, `deposition_role`, `agree` (true if you kept the first reader's `apoe_variable` and `abeta_step`, false otherwise), `reason` (required when `agree` is false: at most 20 words naming the words in the abstract that decide it; otherwise an empty string). Use the allowed values exactly as written. Keep the first reader's `mechanism` unless it is wrong. Every input paper must appear once. The second reader's list stands.
