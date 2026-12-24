# Second reader

A sceptical check of the reader (`screening/01_reader.md`). Read that file and `screening/route_claims.json` first; the same questions, rules and allowed values apply.

**Input.** As for the first reader, plus `first_reader` with the first answer.

**For each paper:** read the title and abstract and form your own answer before looking at `first_reader`. Then compare. Change a value only when the abstract supports a different value better; a different but equally defensible reading is not a reason to change. Be strict on three points: `direct` needs the mechanism to be the paper's aim, with its own data; the route must be what the paper measured, not what its authors speculate about; and `Supports` or `Contradicts` needs reduced, absent, faulty or added SORL1 set against normal on that step in the abstract.

**Output.** A JSON list in input order with keys `pmid`, `call`, `system`, `route`, `verdict`, `result`, `finding`, `agree` (true if nothing changed), `reason` (one sentence when anything changed, else empty).
