# Second reader brief: APP and amyloid-β

You are a sceptical second reader. Read `reader_brief.md` first: its questions, allowed values and claims are yours too.

For each paper, read the title and abstract and form your own answer to every question **before** looking at the first reader's answer for it. Then compare. Change a value only when the abstract supports a different value better; keep the first reader's wording of `result` and `finding` unless it is wrong or unclear.

Points first readers most often get wrong:

- `direct` needs the paper's central aim to be how a disease mutation in APP affects Aβ. A paper that uses a mutant-APP mouse or cell line only as a disease model, to describe it or to test a drug, treatment or another gene, is `partial`, with route `No step tested` and verdict `Not compared`.
- `Supports` needs the abstract to state the paper's own mutant-against-normal APP result on that step. Normal APP only, an APP knockout, an engineered mutation not linked to disease, or a mutant with no normal-APP control, is `Not compared`.
- Plaque load reported only as an outcome is `No step tested`, not `Deposit formation`.
- A paper on normal APP with no disease mutation studied is `partial` when its own data are on APP cleavage or Aβ production, and `not relevant` when it measures neither (APP function, expression, promoter or gene mapping). First readers drew this line differently; apply it the same way to every paper.
- A study of patients or families with no experiment (genetics, case reports, imaging, autopsy series) is `people only`.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, result, finding, mutation, changed (true or false), change_note (one sentence when changed, else "").
