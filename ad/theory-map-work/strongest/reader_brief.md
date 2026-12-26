# Reader brief: the strongest supporting paper of each route

The map sorts experimental papers on Alzheimer's genes by the step ("route") they test. For each GROUP in your input (one gene row and one route) you are given the claim judged and every paper on the map that supports it, with title and abstract. Pick the ONE paper whose abstract gives the strongest evidence for the claim. Judge ONLY from the titles and abstracts given. Do not search the web and do not use memory of the full papers, of how famous a paper is, or of how often it is cited.

Weigh, in this order:

1. **How directly the claim is tested.** The comparison the claim names is made cleanly, and the change to the gene is the only thing that differs between the arms.
2. **How close the system is to the brain.** A living animal or human neurons count for more than cell lines, and cell lines for more than a test tube, when the comparison is equally clean.
3. **How clear the result is in the abstract.** A stated size or a plainly stated direction counts for more than a hedged or indirect result.
4. **Whether the abstract gives more than one line of evidence** for the same claim (for example two systems, or the effect reversed when the change is undone).

Do not weigh the journal, the year, or the number of mutations tested as such.

Return a JSON array ONLY, one object per GROUP in the order given, with keys: group (the id after "# GROUP", copied exactly), pmid (your pick, as a string), runner_up (the next strongest, as a string), why (one sentence, at most 30 words, plain and specific: what in the abstract makes this the strongest support).
