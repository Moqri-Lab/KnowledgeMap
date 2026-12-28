# TREM2 to amyloid: evidence gate and screen

> **25 December 2026:** `gate.py`, this gene's own gate script, has been deleted, and so have the helper scripts the shared builder replaced (`merge_calls.py`, and `build_data.py` for SORL1 and TREM2). The list is made by `../gate/rules.py` (see the last section). Where this file mentions those scripts it describes how the earlier list was made; the scripts themselves are in the history of the public repository.

A third gene for the gene-to-amyloid map, screened with the same entry rules, routes and reader rules as the APOE4 and SORL1 projects. Nothing here reads those projects' files.

## Steps

1. `python3 gate.py` — PubMed search for TREM2 in the title with an amyloid term, then the entry rules. Run on 2026-12-22: 355 found, 119 passed (100 research papers, 19 reviews). The rule that removes first authors in China takes 47 papers here.
2. Reading, from titles and abstracts only. First reader: `screening/01_reader.md` (call, system, route, whether the main result is the microglial response to plaques, verdict, result, finding; two batches in `data/batches/`, calls `data/reader_calls/reader.json`). Sceptical second reader: `screening/02_second_reader.md` (calls `second_reader.json`); it changed 8 of 119 and its call stands. Claims are in `screening/route_claims.json`: reduced, absent or faulty TREM2 against normal TREM2.
3. Deposits claim. The claim covers when deposits start and how much builds up, not how compact they are. The 9 direct papers on deposits were re-judged against it by two readers (`screening/03_deposit_claim_reader.md`, calls `deposit_claim_reader.json`, `deposit_claim_second_reader.json`; no call changed by the second).
4. `python3 merge_calls.py` — writes `data/candidates_screened.csv`.
5. `python3 build_data.py` — writes `map/data.json`, the TREM2 layer. `manual/key_phases.csv` holds the timeline headings, written by hand.

## Result

30 direct, 55 partly relevant, 21 reviews, 13 not relevant. Direct papers by route: breakdown by cells 15 (14 support, 1 contradicts); deposits 9 (3 support, 1 no difference, 2 mixed, 3 not compared); aggregation 2 (both support); clearance with brain fluid 1 (contradicts); no step tested 3. The map showed 21; with the specific-change rule added on 23 December 2026 it shows 15. Twenty-three direct or partly relevant papers have the microglial response to plaques as their main result; no route covers it.

## Limits

Abstracts only. One route per paper. Four papers have no country resolved and were kept (33090700, 25904803, 31980586, 36637116). Two papers were judged from the title alone (24744699, 27710785; the second duplicates the title of 27196974).

## Where the page's data comes from now

The public page reads this gene's layer from `../apoe4_gate/map/layers/`, which carries a wider country rule applied after the steps above (see `../apoe4_gate/README.md`, "The map as it stands"). `build_data.py` here writes `map/data.json` from the list before that rule; the page does not read it.

## Rebuilt from the shared rules (25 December 2026)

This gene's list and layer are now made by `../gate/rules.py` and `../gate/build_layer.py`, like every other gene:

```
python3 ../gate/rules.py fetch TREM2 && python3 ../gate/rules.py entry TREM2 && python3 ../gate/rules.py journal TREM2
python3 ../gate/build_layer.py TREM2 && python3 ../gate/rules.py variants && python3 ../apoe4_gate/build_map.py
```

- `reader2_carried.json`: the calls already made for the 106 papers that are on both the earlier list and the new one, carried over as they stood. They were not made again.
- `abstracts_N.md`, `reader1_N.json`, `reader2_N.json`: the 22 papers new under the shared rules, read by two readers on 25 December 2026 (`reader_brief.md`, `second_reader_brief.md`). Most are studies of people only, which the earlier list removed by PubMed index terms and the shared rules leave to the readers.
- `change_N.md`, `change1_N.json`, `change2_N.json`: for the papers already called direct, two readers recorded from the abstract what about the gene was changed (`change_brief.md`). The specific-change rule reads that field.
- `cfg.json`: wording, phases and prologue for the page, and the description of how the carried-over calls were made.

Sections above that describe `gate.py` are the record of the earlier list. The scores before and after: aggregation +2 to +1, breakdown +10 to +11, clearance -1 to -1 (15 scored papers before and after).
