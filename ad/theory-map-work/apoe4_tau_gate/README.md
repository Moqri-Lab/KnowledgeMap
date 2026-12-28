# APOE and tau

Part of the tau column of the map, read on 25 December 2026. The steps and rules are those of `../trem2_tau_gate/README.md` with APOE in place of TREM2: `python3 ../gate/rules.py fetch|entry|journal APOE4 tau` (1,027 found, 393 after the entry rules, 389 after the journal rule), ten batches (`abstracts_N.md`), two readers following `reader_brief.md` and `second_reader_brief.md` (the second reader's call stands; it changed 7 of 389 calls), then `python3 ../gate/build_tau.py APOE4` and `python3 ../apoe4_gate/build_map.py`.

The claim judged is in `cfg.json`: with APOE4 there is more tau pathology than with APOE3 or APOE2. As in the APOE amyloid list, a paper counts only if it compares the forms (the readers write "ε4 against ε3 or ε2" under mutation when the abstract does); an apoE knockout alone does not count.

Result: 257 studies of people only, 44 direct, 50 partly relevant, 27 reviews, 11 not relevant. Of the 44 direct: 8 support, 2 contradict, 5 mixed, 3 no difference, 26 not compared. Counted: 10 (8 support, 2 contradict), score +6. The table is `../apoe4_gate/map/data/apoe4_tau_candidates_screened.csv`. Abstracts only.
