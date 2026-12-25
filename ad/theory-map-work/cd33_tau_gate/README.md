# CD33

Added on 25 December 2026 with the shared rules (`../gate/rules.py`); nothing here is specific to CD33 except the title words and the briefs.

1. `python3 ../gate/rules.py fetch CD33`, `entry CD33`, `journal CD33`: 31 papers found (CD33 or Siglec-3 in the title and an amyloid term), 15 kept.
2. One batch (`abstracts_0.md`), first reader (`reader_brief.md`, `reader1_0.json`), sceptical second reader (`second_reader_brief.md`, `reader2_0.json`), whose call stands; it changed 1 of 15 (a wording of how CD33 was changed).
3. `python3 ../gate/build_layer.py CD33`, `python3 ../gate/rules.py variants`, `python3 ../apoe4_gate/build_map.py`.

The direction is the reverse of the other risk genes: the risk allele gives more full-length CD33, so the comparison is more or full-length CD33 against reduced, absent or short-form (exon 2 skipped) CD33. Result: 5 direct papers support weaker Aβ breakdown by cells; 3 are counted (Griciuc 2013, Bradshaw 2013, Bhattacherjee 2021). Two rest on a drug or an antibody (Miles 2019, Wong 2024), which is not a change to the gene, so they are in the data table and not counted. The tau reading is in `../cd33_tau_gate/` (1 paper passed the rules; not relevant). Abstracts only.
