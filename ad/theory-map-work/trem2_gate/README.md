# TREM2 to amyloid: evidence gate and screen

A third gene for the gene-to-amyloid map, screened with the same entry rules, routes and reader rules as the APOE4 and SORL1 projects. Nothing here reads those projects' files; the APOE4 project's map builder reads this project's `map/data.json`.

## Steps

1. `python3 gate.py` — PubMed search for TREM2 in the title with an amyloid term, then the entry rules. Run on 2026-12-22: 355 found, 119 passed (100 research papers, 19 reviews). The rule that removes first authors in China takes 47 papers here.
2. Reading, from titles and abstracts only. First reader: `screening/01_reader.md` (call, system, route, whether the main result is the microglial response to plaques, verdict, result, finding; two batches in `data/batches/`, calls `data/reader_calls/reader.json`). Sceptical second reader: `screening/02_second_reader.md` (calls `second_reader.json`); it changed 8 of 119 and its call stands. Claims are in `screening/route_claims.json`: reduced, absent or faulty TREM2 against normal TREM2.
3. Deposits claim. The claim covers when deposits start and how much builds up, not how compact they are. The 9 direct papers on deposits were re-judged against it by two readers (`screening/03_deposit_claim_reader.md`, calls `deposit_claim_reader.json`, `deposit_claim_second_reader.json`; no call changed by the second).
4. `python3 merge_calls.py` — writes `data/candidates_screened.csv`.
5. `python3 build_data.py` — writes `map/data.json`, the TREM2 layer. `manual/key_phases.csv` holds the timeline headings, written by hand.

## Result

30 direct, 55 partly relevant, 21 reviews, 13 not relevant. Direct papers by route: breakdown by cells 15 (14 support, 1 contradicts); deposits 9 (3 support, 1 no difference, 2 mixed, 3 not compared); aggregation 2 (both support); clearance with brain fluid 1 (contradicts); no step tested 3. The map shows 21. Twenty-three direct or partly relevant papers have the microglial response to plaques as their main result; no route covers it.

## Limits

Abstracts only. One route per paper. Four papers have no country resolved and were kept (33090700, 25904803, 31980586, 36637116). Two papers were judged from the title alone (24744699, 27710785; the second duplicates the title of 27196974).

## Where the page's data comes from now

The public page reads this gene's layer from `../apoe4_gate/map/layers/`, which carries a wider country rule applied after the steps above (see `../apoe4_gate/README.md`, "The map as it stands"). `build_data.py` here writes `map/data.json` from the list before that rule; the page does not read it.
