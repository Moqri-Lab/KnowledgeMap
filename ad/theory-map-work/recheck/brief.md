# Re-check brief

Ten papers on the map had their standing call questioned in a review of the page on 25 December 2026. Each is in `input_0.md` with its abstract, the call now standing, the question raised, and the path of the gene's own reader brief.

For each paper:
1. Read that paper's gene brief in full (the path is given). It defines the comparison, the routes or tau measures, the allowed values and the verdict rules. Apply it exactly; do not invent a rule.
2. Judge the paper from its title and abstract, as the brief says. For three APOE papers a full-text check is also given: a reader read the whole paper on 22 December 2026. For those, the full-text evidence counts as well as the abstract.
3. The question raised is a prompt to look, not an answer. Form your own call first. Keep the standing call unless the brief clearly requires a different one; when it is a close call, keep it and say so.

Do not search the web and do not use memory of the paper.

Output: a JSON list, one object per paper in the input's order, with exactly the keys of the "Call now standing" object for that paper (same allowed values as its gene brief), plus `changed` (true or false) and `change_note` (if changed: one sentence saying which rule of the brief requires it and what in the abstract or full-text evidence shows it; if not changed: one sentence on why the standing call holds).
