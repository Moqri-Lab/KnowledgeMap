# TREM2 and tau: the first tau column

A separate question from the amyloid routes: does reduced, absent or faulty TREM2 lead to more tau pathology? Made on 25 December 2026 as a pilot for a tau column on the map; the other genes' tau papers have not been read.

## Steps

1. `python3 ../gate/rules.py fetch TREM2 tau` — PubMed search: TREM2 in the title and a tau term (tau, tauopathy, neurofibrillary) in the title or abstract; writes `raw.json` (151 papers).
2. `python3 ../gate/rules.py entry TREM2 tau` — the entry rules of the amyloid lists with tau in place of amyloid-β (tau in the title or at least three times in the abstract; English, not a preprint; not a comment, editorial, news item, erratum or letter; not retracted; country rule on first and last author); writes `entry.json` (37 kept).
3. `python3 ../gate/rules.py journal TREM2 tau` — the journal rule; writes `excluded_journal.json` (none left out).
4. Reading from titles and abstracts only: `abstracts_0.md` (pmids in `batch_0_pmids.json`), first reader following `reader_brief.md` (`reader1_0.json`), sceptical second reader following `second_reader_brief.md` (`reader2_0.json`), whose call stands. The second reader changed 1 of 37 calls.
5. `python3 ../gate/build_tau.py TREM2` — writes `../apoe4_gate/map/layers/tau_TREM2.json` and `../apoe4_gate/map/data/trem2_tau_candidates_screened.csv`. The claim's wording is in `cfg.json`.
6. `python3 ../apoe4_gate/build_map.py` — rebuilds the page; the column shows "not read" for genes with no tau layer.

## What counts

One claim: with reduced, absent or faulty TREM2 there is more tau pathology (more phosphorylated tau, more aggregated tau or tangles, or wider seeding or spread). A paper is counted if it is direct, measures tau itself, supports or contradicts the claim, and examines a specific change to the gene. A drug or antibody that activates TREM2 is not a change to the gene; such papers are in the table and not counted.

## Result

37 read: 12 direct, 6 partly relevant, 17 studies of people only, 1 review, 1 not relevant. Of the 12 direct: 6 support, 2 contradict, 3 mixed, 1 no difference. Counted: 6 (5 support, 1 contradicts), score +4. Not counted though direct with a verdict: the two activating-antibody papers (one supports, one contradicts).

## Limits

Abstracts only. One reading by each reader. Three mixed papers and one that found no difference are not in the score. 20 of the 37 papers are also in the TREM2 amyloid list.
