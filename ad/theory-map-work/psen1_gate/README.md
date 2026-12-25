# PSEN1 to amyloid: entry rules and screen

One gene of the gene-to-amyloid map. The comparison judged is mutant PSEN1 against normal PSEN1.

## Steps

1. `python3 ../gate/rules.py fetch PSEN1` — PubMed search (the query, and any exception for this gene, is in `../gate/rules.py`); writes `raw.json`.
2. `python3 ../gate/rules.py entry PSEN1` — applies the entry rules, including the country rule on first and last author (PubMed affiliations, OpenAlex where PubMed gives none); writes `entry.json` with the papers kept, those removed and the count after each rule.
3. `python3 ../gate/rules.py journal PSEN1` — the journal rule of the APOE4 list (still publishing, OpenAlex two-year citation rate below 2, h-index below 100); writes `excluded_journal.json`. It was added on 23 December 2026, after the reading, and removed no paper.
4. Reading, from titles and abstracts only, following `reader_brief.md`. The papers are in `abstracts_0.md` to `abstracts_15.md`; the first reader's calls are `reader1_*.json`, the sceptical second reader's are `reader2_*.json` and stand.
5. `python3 ../gate/build_layer.py PSEN1` — writes the gene's layer and screened list into `../apoe4_gate/map/`. Gene wording, claims, timeline headings and the prologue are in `cfg.json`, written by hand.
6. `python3 ../apoe4_gate/build_map.py` — rebuilds the page.

Steps 3, 5 and 6, run on 23 December 2026, give the layer and the page that are on the site. Steps 1, 2 and 4 were first run on another computer on 22 December 2026 for 1996 to 1999, and run here on 23 December 2026 for the two extensions; a new search would return a different list.

## Limits

Abstracts only; nothing was checked against the full paper. Studies of people only were identified by the readers, not by a rule. The list covers papers published from 1996 to 2020 only.

## Two runs

The list was first made for 1996 to 1999 (22 December 2026; its files are kept in `run_1996_1999/`) and extended to 1996 to 2010 on 23 December 2026. The 69 papers of the first run were not read again: their calls are `reader1_0`, `reader1_1`, `reader2_0`, `reader2_1`. The 281 added papers are in `abstracts_2.md` to `abstracts_7.md` (pmids in `batch_*_pmids.json`), with calls in `reader1_2` to `reader1_7` and `reader2_2` to `reader2_7`; the second readers followed `second_reader_brief.md` and changed 11 of 281. The journal rule left out four of the added papers before the reading. On 23 December 2026 the list was extended again, to 2020 (the to-2010 lists are kept in `to2010/`): 1,444 found, 704 after the entry rules, 695 after the journal rule, 350 already read. The 345 added papers are in batches 8 to 15, with eight first readers and eight second readers, who changed 41 calls; no brief was changed for them. Result to 2010: 302 papers listed (113 direct, 177 partly relevant, 6 reviews, 6 not relevant) and 48 studies of people only, not listed. Result to 2020: 623 papers listed (171 direct, 434 partly relevant, 9 reviews, 9 not relevant) and 72 studies of people only, not listed.

## Extended to the present

On 25 December 2026 the upper year was removed (the to-2020 lists are kept in `to2020/`): 2,206 found, 858 after the entry and journal rules. The 163 added papers are in batch 16 to 19, read by first and second readers under the same briefs; the second readers changed 16 entries. Calls now: 556 partial, 187 direct, 91 people only, 15 not relevant, 9 review. Where the text above says the list stops at 2020, that was true until this date.
