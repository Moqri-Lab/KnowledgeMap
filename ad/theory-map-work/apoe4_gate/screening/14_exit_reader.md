# Exit reader

**Purpose.** The map groups papers on how apoE affects the removal of amyloid-β (Aβ) from the brain. This pass sorts each of those papers by *where the Aβ goes*, and judges the paper against the claim for that exit.

**Input.** A JSON list; each item has `pmid`, `title`, `system`, `abstract`. Judge from the title and abstract only. No web access, no outside knowledge of the paper.

**For each paper answer:**

1. `exit` — the one exit the paper's main result is about. Exactly one of:
   - `Cell uptake and breakdown` — Aβ is taken into cells (neurons, astrocytes, microglia, macrophages, pericytes, smooth muscle cells) or broken down inside them, including through a named receptor, lysosomes or autophagy. The Aβ does not leave to blood or fluid.
   - `Export to blood` — Aβ is carried across the blood-brain barrier or across vessel cells from the brain side to the blood side, in an animal or a barrier model.
   - `Clearance with brain fluid` — Aβ leaves the brain's interstitial fluid, drains along vessel walls (perivascular drainage) or passes to cerebrospinal fluid. Use this also when the paper measures how fast Aβ disappears from interstitial fluid without saying by which exit, and set `exit_identified` to `No`.
   - `Vessel-wall deposit` — the paper measures amyloid deposited in vessel walls (CAA) or held by vessel cells as a deposit, not Aβ moving out.
   - `None of these` — for example breakdown by enzymes outside cells, or no removal step measured.
2. `exit_identified` — `Yes` if the paper itself measures or names where the Aβ goes; `No` if the exit is your inference from what was measured.
3. `verdict`, `apoe_effect`, `result` — judged against the claim for the exit you chose (`screening/exit_claims.json`), by exactly the rules and allowed values of `screening/12_route_verdict_reader.md`. For `None of these`, give `Not compared` and `Not stated`.

**Output.** A JSON list in input order with keys `pmid`, `exit`, `exit_identified`, `verdict`, `apoe_effect`, `result`. `apoe_effect` is filled only when `verdict` is `Not compared`, otherwise an empty string.
