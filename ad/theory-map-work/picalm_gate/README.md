# PICALM to amyloid: entry rules and screen

One gene of the gene-to-amyloid map. The comparison judged is reduced or absent PICALM against normal PICALM (knockout, one-copy loss, knockdown, or normal against extra PICALM read the same way round).

## Steps

1. `python3 fetch.py` — PubMed search (the query is at the top of the file); writes `raw.json` (31 papers, all years).
2. `python3 rules.py` — applies the entry rules, including the country rule on first and last author; writes `entry.json` (14 kept).
3. `python3 journal_rule.py` — the journal rule of the APOE4 list; writes `excluded_journal.json`. It removed no paper.
4. Reading, from titles and abstracts only. One first reader followed `reader_brief.md` on `abstracts_0.md` (`reader1_0.json`); a sceptical second reader followed `second_reader_brief.md` and its calls stand (`reader2_0.json`). It changed 5 of the 14.
5. `python3 build_layer.py` — writes the gene's layer and screened list into `../apoe4_gate/map/`. Gene wording, claims, timeline headings and the prologue are in `cfg.json`, written by hand.
6. `python3 ../apoe4_gate/build_map.py` — rebuilds the page.

All steps were run on 23 December 2026. A new search would return a different list.

## Limits

Abstracts only; nothing was checked against the full paper. Whether the risk variant lowers or raises PICALM is not settled, so the row shows what losing PICALM does, not what the risk variant does. The second reader's rule that PICALM itself must have been changed was given to it in its task and written into `second_reader_brief.md` afterwards.
