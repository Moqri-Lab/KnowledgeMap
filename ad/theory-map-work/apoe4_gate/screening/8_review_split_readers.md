# Review split, first and second reader

Input: the relevant reviews whose stated theories include `Aggregation state` (pmid, title, abstract). Read every abstract in full.

A first reader tagged each review as stating the broad theory that apoE acts on amyloid-β (Aβ) by direct binding or by changing its aggregation. Decide which of two specific claims the review itself states or discusses. A review may state both.

- `Binding`: apoE binds Aβ (affinity, apoE-Aβ complexes, isoform differences in binding, apoE as a carrier of soluble Aβ).
- `Fibril and plaque formation`: apoE changes the conversion of Aβ into fibrils, oligomers or plaques (chaperone or seed, fibrillogenesis, deposition, plaque type, apoE co-deposited in plaques, apoE's own aggregation).

`claims`: a list holding `Binding`, `Fibril and plaque formation`, or both. Use an empty list only if the abstract names neither specifically (for example it says only that apoE "interacts with" or "affects" Aβ).

First reader output: JSON list in input order, keys `pmid`, `claims`, `note` (at most 20 words naming the words in the abstract that decide it).

Second reader: given the first reader's output as well, judge each review yourself; output `pmid`, `claims`, `agree`, `reason` (required when you disagree). The second reader's list stands.
