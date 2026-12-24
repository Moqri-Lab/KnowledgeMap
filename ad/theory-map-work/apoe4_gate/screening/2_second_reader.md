# Second reader (skeptic) instructions

Read 1_first_reader.md in this folder first: it defines the question, the three calls (direct / partial / not relevant) and the fields. Read examples.json for the standard.

A first reader has already called every paper in your batch `direct` or `partial`. Your batch file gives, per paper, the pmid, year, journal, title, abstract and the first reader's fields under `first_reader`. Your job is to test each call against the abstract, as a skeptic: the first reader's common errors are (a) calling `direct` when amyloid is one of several outcomes, or there is no data of the paper's own, or the mechanism is not the central aim; (b) calling `partial` when the abstract has no result of its own relating apoE to amyloid-beta (amyloid only as the model or background; the amyloid is not Aβ; a drug tested in an APOE mouse where apoE is not the variable; a biomarker or prediction study).

Do not downgrade just to disagree. Keep the first reader's call when the abstract supports it. Upgrade partial to direct when the central aim clearly is an apoE-to-amyloid mechanism with its own data. Judge only from the title and abstract; no web, no memory of the paper.

Output: a JSON list, same order as input, one object per paper with keys:
- `pmid`
- `call`: your own call (`direct` | `partial` | `not relevant`)
- `agree`: true if your call equals the first reader's, else false
- `reason`: at most 25 words; required when you disagree, otherwise "" is fine
- `system`, `theory`: your own values, using the exact spellings in 1_first_reader.md (repeat the first reader's when you agree with them)

Write it to the output path you are given and check it yourself: every input pmid present once, in order, valid spellings. Read each abstract yourself; do not delegate and do not use a keyword script to decide. Do not edit any other file.

Final message: counts of agree / downgraded / upgraded, and up to five cases you were least sure of.
