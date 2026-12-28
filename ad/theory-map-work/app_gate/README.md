# APP to amyloid: entry rules and screen

One gene of the gene-to-amyloid map. The comparison judged is mutant APP against normal APP. Papers published up to 2020 (first run to 2000; extended on 23 December 2026 to 2005, 2010, 2015 and then 2020; the earlier lists are kept in `to2000/`, `to2005/`, `to2010/` and `to2015/`).

## Steps

1. `python3 ../gate/rules.py fetch APP` — PubMed search (the query, and any exception for this gene, is in `../gate/rules.py`); writes `raw.json`. A second search in the same file adds papers on Aβ peptide carrying a mutation inside Aβ (Dutch, Flemish and others by name or codon), whose titles name Aβ and not APP; `entry_first_search.json` is the entry list before it was added. Beyond the other genes' rules, the title or abstract must name a mutation (mutation, mutant, Swedish, London or familial): without that rule the first search, to 2000, returned 1,619 papers, because APP's own name contains "amyloid".
2. `python3 ../gate/rules.py entry APP` — applies the entry rules, including the country rule on first and last author; writes `entry.json` with the papers kept, those removed and the count after each rule (first run, to 2000: 401 found by the first search and 84 more by the second, 427 kept; to 2020: 1,535 and 307, 1,527 kept).
3. `python3 ../gate/rules.py journal APP` — the journal rule of the APOE4 list (still publishing, OpenAlex two-year citation rate below 2, h-index below 100); writes `excluded_journal.json`. It removed three papers in the first run, leaving 424; to 2020 it removes 21, leaving 1,506.
4. Reading, from titles and abstracts only. Seven first readers followed `reader_brief.md` on `abstracts_0.md` to `abstracts_6.md` (`reader1_*.json`); seven sceptical second readers followed `second_reader_brief.md` and their calls stand (`reader2_*.json`). They changed 26 of 344 papers. The 80 papers of the second search are batch 7 (`abstracts_7.md`), read after a paragraph on peptide studies was added to `reader_brief.md`; the second reader changed 3 of them. That second reader's session ended on a usage limit after it had written its complete file, so its own account of how it worked is missing.
   The extension to 2005 added 285 papers (806 found, 713 after the entry rules, 709 after the journal rule, 424 already read): batches 8 to 13, six first readers and six second readers, who changed 44 calls. No brief was changed for them.
   The extension to 2010 added 291 papers (1,151 found, 1,012 after the entry rules, 1,000 after the journal rule, 709 already read): batches 14 to 20, seven first readers and seven second readers, who changed 52 calls. No brief was changed for them. The second readers of batches 15 and 16 set a computer-simulation result to Not compared; the brief does not say whether a simulation counts as data.
   The extension to 2015 added 291 papers (1,520 found, 1,310 after the entry rules, 1,291 after the journal rule, 1,000 already read): batches 21 to 27, seven first readers and seven second readers, who changed 48 calls. No brief was changed for them.
   The extension to 2020 added 217 papers (1,842 found, 1,529 after the entry rules, 1,508 after the journal rule, 1,291 already read): batches 28 to 32, five first readers and five second readers, who changed 29 calls. No brief was changed for them.
5. `python3 ../gate/build_layer.py APP` — writes the gene's layer and screened list into `../apoe4_gate/map/`. Gene wording, claims, timeline headings and the prologue are in `cfg.json`, written by hand.
6. `python3 ../apoe4_gate/build_map.py` — rebuilds the page.

All steps were run on 23 December 2026. A new search would return a different list.

## Limits

Abstracts only; nothing was checked against the full paper. Studies of people only were identified by the readers, not by a rule. One line was added to `second_reader_brief.md` (normal-APP papers are `partial` only if they measure APP cleavage or Aβ) after the second readers of batches 0, 3 and 6 had started, so those three batches were checked without it; the line moves papers between `partial` and `not relevant` only, neither of which is drawn on the map.

## Two rows on the page

On 23 December 2026 the lab head asked for APP to be shown as two rows. The rule is `SPLIT` in `../gate/rules.py`: a paper that names any mutation inside the Aβ sequence (Flemish, Dutch, Arctic, Italian, Iowa, Osaka, or a change at APP codon 672 to 713 or in Aβ numbering) is in the row APP-Aβ; every other APP paper is in the row APP. The search, reading, layer file and data table are shared; the split is made when the page is assembled, with each row's headings in `cfg.json` under `split`.

## Country rule rerun (25 December 2026)

When the list was extended past 2000, the saved author lookup (`authors_openalex.json`) still covered only the first run's 805 papers, so 509 kept papers with no affiliation in PubMed had not been checked against the country list. `../gate/rules.py entry` now looks up any paper missing from the saved file and adds it, without replacing saved answers. Rerun for APP, it left out two more papers (1,529 to 1,527 after the entry rules; 1,506 after the journal rule). Neither was on the map. Their reader calls stay in the reader files and are not used.

## Extended to the present

On 25 December 2026 the upper year was removed (the to-2020 lists are kept in `to2020/`): 2,208 found, 1,750 after the entry and journal rules. The 244 added papers are in batch 33 to 38, read by first and second readers under the same briefs; the second readers changed 34 entries. Calls now: 964 partial, 236 people only, 214 not relevant, 209 direct, 127 review. Where the text above says the list stops at 2020, that was true until this date.
