# Reader

**Purpose.** Sort papers on the gene SORL1 (protein: SORLA, also LR11) by whether and how they explain an effect of SORL1 on amyloid-β (Aβ) in the brain. Reduced, absent or faulty SORL1 raises the risk of Alzheimer's disease; the question is by which step in the life of Aβ.

**Input.** A JSON list; each item has `pmid`, `title`, `type` (research or review), `abstract`. Judge from the title and abstract only. No web access, no outside knowledge of the paper. If the abstract is empty, judge from the title and say so in `finding`.

**For each paper answer:**

1. `call` — exactly one of:
   - `direct` — a research paper whose central aim is a mechanism by which SORL1 affects Aβ or its precursor protein APP, with its own data.
   - `partial` — a research paper whose own data bear on SORL1 and Aβ, but the mechanism is not its aim (for example it reports that SORL1 levels are low where amyloid is high).
   - `not relevant` — no data on SORL1 and Aβ or APP: genetics of risk alone, SORL1 in other diseases or tissues, methods, biomarkers.
   - `review` — the paper is a review (use this for every item of type review that discusses SORL1 and Aβ; otherwise `not relevant`).
2. `system` — `Test tube`, `Cells`, `Animal`, `Human tissue`, `Living people` or `Not stated`: where the main result was obtained.
3. `route` — the one step in the life of Aβ that the main result is about. Exactly one of:
   - `Production` — how much Aβ is made: APP made, trafficked, recycled or cut by secretases.
   - `Aggregation in solution` — how fast free Aβ forms oligomers or fibrils in a test tube or cell medium.
   - `Deposit formation` — when deposits appear and how much builds up in tissue or vessel walls, studied as a mechanism (not just plaque load reported as an outcome).
   - `Breakdown by cells` — Aβ taken into cells or broken down inside them, including delivery to lysosomes.
   - `Export to blood` — Aβ carried across the blood-brain barrier to blood.
   - `Clearance from brain` — Aβ leaving interstitial fluid, draining along vessels or passing to cerebrospinal fluid.
   - `No step tested` — the paper measures an Aβ level or plaque load only, the damage Aβ causes, or SORL1 itself, without testing one of the steps above.
   For `not relevant` papers give `No step tested`.
4. `verdict` — the paper's own result against the claim for its route in `screening/route_claims.json`. Exactly one of:
   - `Supports` — the paper compares reduced, absent or faulty SORL1 with normal SORL1 on that step, and the difference goes the way the claim says. The reverse experiment counts: added or raised SORL1 giving the opposite change also supports.
   - `Contradicts` — the same comparison, and the difference goes the other way.
   - `No difference` — the comparison was made and no difference was found.
   - `Mixed` — the direction depends on conditions, or parts of the result point in opposite directions.
   - `Not compared` — the abstract does not report such a comparison on that step. Use this for `No step tested`, for reviews and for `not relevant` papers.
5. `result` — at most 15 words: what the paper found on that step, with the direction.
6. `finding` — one sentence: the paper's main finding in plain words.

**Output.** A JSON list in input order with keys `pmid`, `call`, `system`, `route`, `verdict`, `result`, `finding`, values spelled exactly as above.
