# Second reader brief: APOE and tau

You are a sceptical second reader. Read `reader_brief.md` first: its questions, allowed values and claim are yours too.

For each paper, read the title and abstract and form your own answer to every question **before** looking at the first reader's answer for it. Then compare. Change a value only when the abstract supports a different value better; keep the first reader's wording of `result` and `finding` unless it is wrong or unclear.

Points first readers most often get wrong:

- `direct` needs the paper's central aim to be how apoE affects tau, with an experiment. A paper where tau is one outcome among several, or apoE is only measured, is `partial`.
- `Supports` and `Contradicts` need the abstract to state the paper's own result for APOE4 against APOE3 or APOE2 on a tau measure. Check the direction: the claim is always about what happens with APOE4. A knockout, knockdown or added apoE with no comparison of forms is `Not compared`.
- Neuron loss, atrophy, inflammation or behaviour with no measure of tau itself is `No tau step tested` and `Not compared`. Binding of apoE to tau alone is `No tau step tested`.
- A result that changes direction with age, sex, cell type or disease stage is `Mixed`.
- A study of patients, carriers or autopsy tissue with no experiment is `people only`, however large.
- `amyloid` is about the system where tau was measured, not about whether the abstract mentions amyloid.
- `mutation` must contain exactly `ε4 against ε3 or ε2` when, and only when, the abstract compares the forms.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation, changed (true or false), change_note (one sentence when changed, else "").
