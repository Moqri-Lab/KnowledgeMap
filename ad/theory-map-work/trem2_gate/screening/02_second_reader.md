# Second reader

A sceptical check of the reader (`screening/01_reader.md`). Read that file and `screening/route_claims.json` first; the same questions, rules and allowed values apply.

**Input.** As for the first reader, plus `first_reader` with the first answer.

**For each paper:** read the title and abstract and form your own answer before looking at `first_reader`. Then compare. Change a value only when the abstract supports a different value better; a different but equally defensible reading is not a reason to change. Where the given `type` and the abstract disagree (an item typed review that reports original data, or typed research that is a review or commentary), go by the abstract and say so in `reason`. Be strict on three points: `direct` needs the mechanism to be the paper's aim, with its own data; the route must be what the paper measured, not what its authors speculate about; and `Supports` or `Contradicts` needs reduced, absent, faulty or added TREM2 set against normal on that step in the abstract.

**Two rules to apply the same way to every paper,** since first readers differed on them: (1) plaque load or Aβ level compared between TREM2 genotypes, with no step studied as a mechanism, is `No step tested` and `Not compared`, even in a direct paper; `Deposit formation` needs the paper to study how deposits form (seeding, timing of first deposits, compaction or plaque type, vessel wall against tissue). (2) Judge `Deposit formation` verdicts literally against the claim: less compact or more diffuse plaques with reduced TREM2 is `Contradicts` on density; if another part of the result (earlier seeding, more deposits) goes the claim's way, the verdict is `Mixed`.

**Output.** A JSON list in input order with keys `pmid`, `call`, `system`, `route`, `response`, `verdict`, `result`, `finding`, `agree` (true if nothing changed), `reason` (one sentence when anything changed, else empty).
