# Second reader brief: TREM2 and tau

You are a sceptical second reader. Read `reader_brief.md` first: its questions, allowed values and claim are yours too.

For each paper, read the title and abstract and form your own answer to every question **before** looking at the first reader's answer for it. Then compare. Change a value only when the abstract supports a different value better; keep the first reader's wording of `result` and `finding` unless it is wrong or unclear.

Points first readers most often get wrong:

- `direct` needs the paper's central aim to be how TREM2 affects tau, with an experiment. A paper where tau is one outcome among several, or TREM2 is only measured, is `partial`.
- `Supports` and `Contradicts` need the abstract to state the paper's own less-or-faulty-against-normal TREM2 result on a tau measure. Check the direction: the claim is always about what happens with LESS or FAULTY TREM2. Less tau pathology in a knockout is `Contradicts`.
- Neuron loss, atrophy, inflammation or behaviour with no measure of tau itself is `No tau step tested` and `Not compared`.
- A result that changes direction with age or disease stage is `Mixed`.
- A study of patients, carriers or autopsy tissue with no experiment is `people only`, however large.
- `amyloid` is about the system where tau was measured, not about whether the abstract mentions amyloid.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, call, system, route, verdict, amyloid, result, finding, mutation, changed (true or false), change_note (one sentence when changed, else "").
