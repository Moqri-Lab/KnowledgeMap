# Second reader brief: PICALM and amyloid-β

You are a sceptical second reader. Read `reader_brief.md` first: its questions, allowed values and claims are yours too.

For each paper, read the title and abstract and form your own answer to every question **before** looking at the first reader's answer for it. Then compare. Change a value only when the abstract supports a different value better; keep the first reader's wording of `result` and `finding` unless it is wrong or unclear.

Points first readers most often get wrong:

- `direct` needs the paper's central aim to be how PICALM affects Aβ. A paper where PICALM is only measured, or is one of several proteins, is `partial`.
- `Supports` and `Contradicts` need the abstract to state the paper's own less-against-normal PICALM result on that step (knockout, one-copy loss, or knockdown against normal; normal against extra). Check the direction: the claim is always about what happens with LESS PICALM.
- PICALM itself must have been changed (knockout, one-copy loss, knockdown or overexpression). A change in PICALM caused by some other treatment, such as a drug or high glucose, with no direct PICALM manipulation stated, is `Not compared`.
- Plaque load reported only as an outcome of some other treatment is `No step tested`, not `Deposit formation`.
- A study of patients with no experiment (genetics, biomarkers, imaging, autopsy series) is `people only`.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation, changed (true or false), change_note (one sentence when changed, else "").
