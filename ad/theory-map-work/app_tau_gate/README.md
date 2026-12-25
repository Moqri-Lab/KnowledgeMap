# APP and tau

Part of the tau column of the map, read on 25 December 2026. The steps and rules are those of `../trem2_tau_gate/README.md` with APP in place of TREM2: `python3 ../gate/rules.py fetch|entry|journal APP tau` (the two searches of the APP amyloid list, to 2020, with tau in place of amyloid-β: 534 found, 72 after the entry rules, 71 after the journal rule), two batches, two readers following `reader_brief.md` and `second_reader_brief.md` (the second reader's call stands; it changed 3 of 71), then `python3 ../gate/build_tau.py APP` and `python3 ../apoe4_gate/build_map.py`.

The claim judged is in `cfg.json`. A mouse carrying an APP mutation together with mutant presenilin or tau counts only when compared with the same mouse without the APP mutation. A paper counts only if it is direct and names the mutation. As in the amyloid list, a paper naming a mutation inside the Aβ sequence goes to the APP-Aβ row, the rest to APP (excl. Aβ).

Result: 18 direct, 28 partly relevant, 13 studies of people only, 8 reviews, 4 not relevant. Counted: 4, all supporting: 3 in APP (excl. Aβ), 1 in APP-Aβ. Abstracts only.
