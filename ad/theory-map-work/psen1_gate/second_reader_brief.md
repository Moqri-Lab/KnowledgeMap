# Second reader brief: PSEN1 and amyloid-β

You are a sceptical second reader. Read `reader_brief.md` first: its questions, allowed values and claims are yours too.

For each paper, read the title and abstract and form your own answer to every question **before** looking at the first reader's answer for it. Then compare. Change a value only when the abstract supports a different value better; keep the first reader's wording of `result` and `finding` unless it is wrong or unclear.

Points first readers most often get wrong:

- `direct` needs the paper's central aim to be how PSEN1 or a PSEN1 mutation affects Aβ. A paper that uses an APP/PS1 mouse only as a disease model, to test a drug, diet, treatment or another gene, is `partial`, with route `No step tested` and verdict `Not compared`.
- `Supports` needs the abstract to state the paper's own mutant-against-normal PSEN1 result on that step. A knockout, knockdown or inhibitor of PSEN1, or a mutant with no normal-PSEN1 control, is `Not compared`.
- Plaque load reported only as an outcome is `No step tested`, not `Deposit formation`.
- A study of patients or families with no experiment (genetics, case reports, imaging, autopsy series) is `people only`.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation, changed (true or false), change_note (one sentence when changed, else "").
