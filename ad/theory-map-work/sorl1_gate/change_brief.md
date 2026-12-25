# Change brief: what was changed about SORL1

These papers were already read and called `direct`; their calls stand and you do not judge them again. Your one task: for each paper, from the title and abstract ONLY, record under **mutation** how SORL1 was changed (for example "knockout", "one copy lost", "knockdown", "overexpression", a named variant such as "Y1816C" or "p.Gly511Arg", "engineered mutant lacking the tail"), or "not changed" when SORL1 was only measured.

Name every change the abstract names, separated by semicolons, in the abstract's own terms (variant names such as R47H or p.Gly511Arg exactly as written). Do not infer a change the abstract does not state. Do not search the web and do not use memory of the full paper.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, mutation.

If you are the second reader: form your own answer before looking at the first reader's, then compare; change it only when the abstract supports a different answer better, and add the keys changed (true or false) and change_note (one sentence when changed, else "").
