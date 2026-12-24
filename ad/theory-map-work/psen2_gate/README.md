# PSEN2 to amyloid: entry rules and screen

One gene of the gene-to-amyloid map. The comparison judged is mutant PSEN2 against normal PSEN2.

## Steps

1. `python3 ../gate/rules.py fetch PSEN2` — PubMed search (the query, and any exception for this gene, is in `../gate/rules.py`); writes `raw.json`.
2. `python3 ../gate/rules.py entry PSEN2` — applies the entry rules, including the country rule on first and last author (PubMed affiliations, OpenAlex where PubMed gives none); writes `entry.json` with the papers kept, those removed and the count after each rule.
3. `python3 ../gate/rules.py journal PSEN2` — the journal rule of the APOE4 list (still publishing, OpenAlex two-year citation rate below 2, h-index below 100); writes `excluded_journal.json`. It was added on 23 December 2026, after the reading, and removed one paper (Tanaka 2018, Exp Anim; partly relevant, not on the map).
4. Reading, from titles and abstracts only, following `reader_brief.md`. The papers are in `abstracts_0.md` and `abstracts_1.md`; the first reader's calls are `reader1_*.json`, the sceptical second reader's are `reader2_*.json` and stand.
5. `python3 ../gate/build_layer.py PSEN2` — writes the gene's layer and screened list into `../apoe4_gate/map/`. Gene wording, claims, timeline headings and the prologue are in `cfg.json`, written by hand.
6. `python3 ../apoe4_gate/build_map.py` — rebuilds the page.

Steps 3, 5 and 6, run on 23 December 2026, give the layer and the page that are on the site. Steps 1, 2 and 4 were run on another computer on 22 December 2026 and have not been run again here; a new search would return a different list.

## Limits

Abstracts only; nothing was checked against the full paper. Studies of people only were identified by the readers, not by a rule.
