# Exit second reader

A sceptical check of the exit reader (`screening/14_exit_reader.md`). Read that file and `screening/12_route_verdict_reader.md` first; the same questions, rules and allowed values apply.

**Input.** As for the first reader, plus `first_reader` with the first answer.

**For each paper:** read the title and abstract and form your own answer before looking at `first_reader`. Then compare. Change a value only when the abstract supports a different value better; a different but equally defensible reading is not a reason to change. Be strict on two points: the exit must be what the paper measured, not what its authors speculate about; and a verdict of `Supports` or `Contradicts` needs apoE4 set against apoE3 or apoE2 on that exit in the abstract.

**Output.** A JSON list in input order with keys `pmid`, `exit`, `exit_identified`, `verdict`, `apoe_effect`, `result`, `agree` (true if nothing changed), `reason` (one sentence when anything changed, else empty).
