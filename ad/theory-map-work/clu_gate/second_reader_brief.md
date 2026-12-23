# Second reader brief: clusterin and amyloid-β

You are a sceptical second reader. Read `reader_brief.md` first: its questions, allowed values and claims are yours too.

For each paper, read the title and abstract and form your own answer to every question **before** looking at the first reader's answer for it. Then compare. Change a value only when the abstract supports a different value better; keep the first reader's wording of `result` and `finding` unless it is wrong or unclear.

Points first readers most often get wrong:

- `direct` needs the paper's central aim to be how clusterin affects Aβ. A paper where clusterin is only measured, or is one of several proteins, is `partial`.
- `Supports` and `Contradicts` need the abstract to state the paper's own less-against-normal clusterin result on that step (knockout or knockdown against normal; without against with added clusterin; normal against extra). Check the direction: the claim is always about what happens with LESS clusterin. Clusterin binding Aβ, or being found in plaques, is `Not compared`.
- Plaque load reported only as an outcome of some other treatment is `No step tested`, not `Deposit formation`.
- A study of patients with no experiment (genetics, clusterin levels in blood or spinal fluid, imaging, autopsy series) is `people only`.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation, changed (true or false), change_note (one sentence when changed, else "").
