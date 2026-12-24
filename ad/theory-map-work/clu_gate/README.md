# Clusterin (CLU) to amyloid: entry rules and screen

One gene of the gene-to-amyloid map. The risk variants of CLU do not change the protein and are thought to lower how much is made, so the comparison judged is less or no clusterin against normal clusterin (knockout, knockdown, Aβ without against with added clusterin, or normal against extra clusterin read the same way round).

## Steps

1. `python3 ../gate/rules.py fetch CLU` — PubMed search (the query, and any exception for this gene, is in `../gate/rules.py`); writes `raw.json` (164 papers, all years).
2. `python3 ../gate/rules.py entry CLU` — applies the entry rules, including the country rule on first and last author; writes `entry.json` (89 kept).
3. `python3 ../gate/rules.py journal CLU` — the journal rule of the APOE4 list; writes `excluded_journal.json`. It removed one paper, leaving 88.
4. Reading, from titles and abstracts only. Two first readers followed `reader_brief.md` on `abstracts_0.md` and `abstracts_1.md` (`reader1_*.json`); two sceptical second readers followed `second_reader_brief.md` and their calls stand (`reader2_*.json`). They changed 2 of 88 papers.
5. `python3 ../gate/build_layer.py CLU` — writes the gene's layer and screened list into `../apoe4_gate/map/`. Gene wording, claims, timeline headings and the prologue are in `cfg.json`, written by hand.
6. `python3 ../apoe4_gate/build_map.py` — rebuilds the page.

All steps were run on 23 December 2026. A new search would return a different list.

## Limits

Abstracts only; nothing was checked against the full paper. Studies of people only were identified by the readers, not by a rule. Almost no paper tests the risk variant itself: the comparison rests on the assumption that the variant lowers clusterin.
