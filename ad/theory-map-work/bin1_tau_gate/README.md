# BIN1

Added on 25 December 2026 with the shared rules (`../gate/rules.py`); nothing here is specific to BIN1 except the title words and the briefs.

1. `python3 ../gate/rules.py fetch BIN1`, `entry BIN1`, `journal BIN1`: 30 papers found (BIN1, bridging integrator 1 or amphiphysin 2 in the title and an amyloid term), 15 kept.
2. One batch (`abstracts_0.md`), first reader (`reader_brief.md`, `reader1_0.json`), sceptical second reader (`second_reader_brief.md`, `reader2_0.json`), whose call stands; it changed 1 of 15.
3. `python3 ../gate/build_layer.py BIN1`, `python3 ../gate/rules.py variants`, `python3 ../apoe4_gate/build_map.py`.

The comparison is reduced or absent BIN1 against normal BIN1. The risk variants near BIN1 do not change the protein and which way they move its level in the brain is not settled; the map follows the experiments, most of which lower BIN1. Result: 6 direct papers; on the map, 3 support more Aβ production; one direct paper found no difference in mice and one is mixed. The tau reading is in `../bin1_tau_gate/` (28 papers; 3 counted, all supporting). Abstracts only.
