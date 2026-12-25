# SORL1 to amyloid: evidence gate and screen

A second gene for the gene-to-amyloid map, screened with the same entry rules, routes and reader rules as the APOE4 project (`../apoe4_gate`). Nothing here reads that project's files.

## Steps

1. `python3 gate.py` — PubMed search for SORL1, SORLA or LR11 in the title with an amyloid term, then the entry rules (amyloid-β in the title or three times in the abstract; not people-only; English, peer reviewed; first author not in China; journal not low-rated). Writes `data/candidates.csv`, `data/candidates_abstracts.json`, `data/run_log.json`. Run on 2026-12-22: 143 found, 59 passed (51 research papers, 8 reviews).
2. Reading, from titles and abstracts only. First reader: `screening/01_reader.md` (call, system, route, verdict, result, finding; input `data/batches/reader_in_1.json`, calls `data/reader_calls/reader.json`). Sceptical second reader: `screening/02_second_reader.md` (calls `data/reader_calls/second_reader.json`); it changed 3 of 59 and its call stands. The claim judged for each route is in `screening/route_claims.json`: reduced, absent or faulty SORL1 against normal SORL1.
3. `python3 merge_calls.py` — writes `data/candidates_screened.csv`, the 59 papers with the second reader's calls.
4. `python3 build_data.py` — writes `map/data.json`, the SORL1 layer: direct papers whose verdict is supports or contradicts, with citation counts among the relevant papers (NIH iCite). `manual/key_phases.csv` holds the timeline headings, written by hand.

## Result

26 direct, 16 partly relevant, 9 reviews, 8 not relevant. Of the 26 direct papers, 23 are on production (20 support, 1 no difference, 2 not compared) and 3 on breakdown by cells (1 supports, 2 not compared). None contradicts, and none is on aggregation, deposits, exit to blood or exit via brain fluid. The map showed 21; with the specific-change rule added on 23 December 2026 it shows 17.

## Limits

Abstracts only. One route per paper. Two papers have no country resolved (23740096, 26980455) and were kept. The abstract rule counts mentions of amyloid-β, not of APP, which cut the list from 143 to 82.

## Where the page's data comes from now

The public page reads this gene's layer from `../apoe4_gate/map/layers/`, which carries a wider country rule applied after the steps above (see `../apoe4_gate/README.md`, "The map as it stands"). `build_data.py` here writes `map/data.json` from the list before that rule; the page does not read it.
