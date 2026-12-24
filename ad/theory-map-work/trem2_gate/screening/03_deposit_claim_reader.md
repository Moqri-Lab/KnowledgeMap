# Deposit claim reader

**Why.** The claim for the deposits route was shortened so that it means the same for every gene: it no longer says anything about how dense or compact deposits are. This pass re-judges every direct paper on that route against the new claim.

**The claim.** With reduced, absent or faulty TREM2, Aβ deposits start earlier or build up more, in tissue or in the walls of brain vessels.

**Input.** A JSON list; each item has `pmid`, `title`, `system`, `abstract`. Judge from the title and abstract only. No web access, no outside knowledge of the paper.

**For each paper give:**

- `verdict` — exactly one of:
  - `Supports` — the paper makes the comparison the claim names (reduced, absent or faulty TREM2 against normal TREM2) and deposits start earlier or build up more, as the claim says. The reverse experiment counts.
  - `Contradicts` — the same comparison, and deposits start later or build up less.
  - `No difference` — the comparison was made and neither timing nor amount differed.
  - `Mixed` — timing and amount point in opposite directions, or the direction depends on conditions (age, site, sex).
  - `Not compared` — the abstract does not report that comparison for the timing or amount of deposits. Use this when the only difference reported is in the form of deposits (compact or diffuse, fibrillar or not, plaque type), since the claim does not cover form.
- `result` — at most 15 words: what the paper found on the timing or amount of deposits, with the direction; if only form was reported, say so.

**Output.** A JSON list in input order with keys `pmid`, `verdict`, `result`.

# Second reader

Read the above. The input also has `first_reader`. For each paper form your own answer from the title and abstract before looking at `first_reader`; change a value only when the abstract supports a different value better. Output keys: `pmid`, `verdict`, `result`, `agree` (true if nothing changed), `reason` (one sentence when changed, else empty).
