# ABCA7 to amyloid: entry rules and screen

One gene of the gene-to-amyloid map. The comparison judged is reduced, absent or faulty ABCA7 against normal ABCA7 (knockout, one-copy loss, knockdown, loss-of-function variant, or normal against extra ABCA7 read the same way round).

## Steps

1. `python3 ../gate/rules.py fetch ABCA7` — PubMed search (the query, and any exception for this gene, is in `../gate/rules.py`); writes `raw.json` (48 papers, all years).
2. `python3 ../gate/rules.py entry ABCA7` — applies the entry rules, including the country rule on first and last author; writes `entry.json` (19 kept: 22 lacked amyloid in the title or three times in the abstract, 7 fell to the country rule).
3. `python3 ../gate/rules.py journal ABCA7` — the journal rule of the APOE4 list; writes `excluded_journal.json`. It removed no paper.
4. Reading, from titles and abstracts only. One first reader followed `reader_brief.md` on `abstracts_0.md` (`reader1_0.json`); a sceptical second reader followed `second_reader_brief.md` and its calls stand (`reader2_0.json`). It changed none of the 19.
5. `python3 ../gate/build_layer.py ABCA7` — writes the gene's layer and screened list into `../apoe4_gate/map/`. Gene wording, claims, timeline headings and the prologue are in `cfg.json`, written by hand.
6. `python3 ../apoe4_gate/build_map.py` — rebuilds the page.

All steps were run on 23 December 2026. A new search would return a different list.

## Limits

Abstracts only; nothing was checked against the full paper. Studies of people only were identified by the readers, not by a rule. PMID 30400101 has no abstract and the same title as 27314524; it is probably a correction notice and is listed with no verdict.
