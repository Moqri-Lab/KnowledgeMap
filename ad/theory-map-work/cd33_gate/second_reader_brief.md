# Second reader brief: CD33 and amyloid-β

You are a sceptical second reader. Read `reader_brief.md` first: its questions, allowed values and claims are yours too.

For each paper, read the title and abstract and form your own answer to every question **before** looking at the first reader's answer for it. Then compare. Change a value only when the abstract supports a different value better; keep the first reader's wording of `result` and `finding` unless it is wrong or unclear.

Points first readers most often get wrong:

- `direct` needs the paper's central aim to be how CD33 affects Aβ. A paper where CD33 is only measured, or is one of several proteins, is `partial`.
- `Supports` and `Contradicts` need the abstract to state the paper's own more-against-less CD33 result on that step (normal against knockout, one-copy loss or knockdown; extra against normal; risk allele or full-length form against the protective allele or the short form). Check the direction: the claim is always about what happens with MORE or full-length CD33, so a knockout that helps SUPPORTS. An antibody or drug acting on CD33 is not a change to the gene: say so under mutation.
- Plaque load reported only as an outcome of some other treatment is `No step tested`, not `Deposit formation`.
- A study of patients with no experiment (genetics, biomarkers, imaging, autopsy series) is `people only`.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation, changed (true or false), change_note (one sentence when changed, else "").
