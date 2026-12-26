# Change brief: what was changed about apoE

These papers were already read and called `direct`; their calls stand and you do not judge them again. Your one task: for each paper, from the title and abstract ONLY, record under **mutation** what about apoE was varied. Write exactly "ε4 against ε3 or ε2" when forms of apoE are compared (add other changes after a semicolon). Otherwise name it: "knockout", "one copy lost", "knockdown", "overexpression", "added apoE", a named rare variant (for example "Christchurch R136S"), "fragment", "lipid loading", or "not changed" when apoE was only measured.

Name every change the abstract names, separated by semicolons, in the abstract's own terms (variant names such as R47H or p.Gly511Arg exactly as written). Do not infer a change the abstract does not state. Do not search the web and do not use memory of the full paper.

Return a JSON array ONLY, one object per paper in the order given, with keys: pmid, mutation.

If you are the second reader: form your own answer before looking at the first reader's, then compare; change it only when the abstract supports a different answer better, and add the keys changed (true or false) and change_note (one sentence when changed, else "").
