# PSEN1 and tau

Part of the tau column of the map, read on 25 December 2026. The steps and rules are those of `../trem2_tau_gate/README.md` with PSEN1 in place of TREM2: `python3 ../gate/rules.py fetch|entry|journal PSEN1 tau` (285 found for 1996 to 2020, the years of the PSEN1 amyloid list; 54 after the entry rules, 53 after the journal rule), two batches, two readers following `reader_brief.md` and `second_reader_brief.md` (the second reader's call stands; it changed none of 53), then `python3 ../gate/build_tau.py PSEN1` and `python3 ../apoe4_gate/build_map.py`.

The claim judged is in `cfg.json`. A mouse carrying a PSEN1 mutation together with mutant APP or tau counts only when compared with the same mouse without the PSEN1 mutation. A paper counts only if it is direct and names the mutation.

Result: 25 studies of people only, 8 direct, 12 partly relevant, 8 not relevant. Counted: 2 (both support), score +2. Two more direct papers support the claim but do not name the mutation in the abstract, and four partly relevant papers support it. Abstracts only.

## Extended to the present

On 25 December 2026 the upper year was removed (the to-2020 lists are kept in `to2020/`): 485 found, 75 after the entry and journal rules. The 22 added papers are in batch 2, read by first and second readers under the same briefs; the second readers changed 1 entries. Calls now: 32 people only, 22 partial, 13 not relevant, 8 direct. Where the text above says the list stops at 2020, that was true until this date.
