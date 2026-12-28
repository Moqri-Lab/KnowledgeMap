# Full-text reading of papers on a route that is not the gene's majority route

Each paper in the input counts on the map for a route other than the one most papers of its gene row support. Its call was made from the abstract. Read the whole paper and reconsider the call.

For each paper:
1. Read the gene's reader brief in full (path given). It defines the comparison, the routes, the allowed values and the verdict rules. Apply it exactly; do not invent a rule.
2. Read the full text file in full (path given; read it in parts until you reach the end). Use only what the paper's own data show: results, figures and tables as described in the text. The introduction and the discussion's speculation are not evidence.
3. Decide the route and the verdict the brief gives when the whole paper is known. The fact that the paper sits on a minority route is a reason to look carefully, not a reason to move it: keep the standing call unless the full text clearly requires another under the brief. A paper may stay where it is, change verdict, move to another route (the majority route included), or become "No step tested".

Do not search the web and do not use memory of the paper.

Output: a JSON list, one object per paper in the input's order:
- `pmid`
- `route`, `verdict`: the call from the full text, in the brief's allowed values
- `agree`: "yes" if route and verdict are the standing ones, else "no"
- `evidence`: the deciding evidence, with the figure, table or section it comes from and the numbers given (two or three sentences)
- `result`: a one-line result for the page, in plain words, at most 25 words; give it only if the standing one is wrong or misleading, else ""
- `system`: one phrase on the system used and anything that limits it
- `abstract_leaves_out`: what matters for the call that the abstract does not say, or ""
- `other_steps`: results the paper reports on other routes, or ""
- `confidence`: high, medium or low
- `note`: if agree is "no", one sentence naming the rule of the brief that requires the change
