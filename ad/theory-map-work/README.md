# Working files behind the gene-to-amyloid map

Everything needed to rebuild the page in `../apoe4-amyloid-theory-map/`: one folder per gene with its search, entry rules, reader instructions and reader calls, and the page builder.

| Folder | What it is |
|---|---|
| `apoe4_gate/` | The APOE4 list, and the page itself: `map/template.html`, `map/layers/<GENE>.json`, `map/data/`, and `build_map.py`, which puts them together into `map/index.html`. Start with its `README.md`. |
| `sorl1_gate/`, `trem2_gate/` | The SORL1 and TREM2 lists. |
| `gate/` | **The rules.** `rules.py` holds every rule for every gene, with per-gene exceptions and their reasons; `build_layer.py` turns a gene's reader calls into its layer. |
| `app_gate/`, `clu_gate/`, `abca7_gate/`, `psen1_gate/`, `psen2_gate/` | The APP, clusterin, ABCA7, PSEN1 and PSEN2 lists; `../gate/build_layer.py` writes that gene's layer. |
| `site_work/` | A record of the changes made on 22 December 2026 by patch scripts: the wider country rule, the full-text reading of the APOE4 map papers, page changes. |

## Working from more than one computer

1. `git pull` before any change.
2. Change a layer or `apoe4_gate/map/template.html`, then `python3 apoe4_gate/build_map.py`.
3. Copy `apoe4_gate/map/index.html` and `apoe4_gate/map/data/` to `../apoe4-amyloid-theory-map/`, commit both folders together, and push.

The page folder and `apoe4_gate/map/` must hold the same `index.html` and `data/`.

## What is left out

Not free to redistribute, so not here: the PDFs supplied for the full-text reading and the page images and text taken from them; full texts from PubMed Central that carry no Creative Commons licence; and an earlier batch of full texts fetched for the APOE4 list. The seven full texts under a Creative Commons licence are in `apoe4_gate/map/data/fulltext/`. The folders do hold PubMed titles and abstracts, as fetched, because the readers' calls were made from them.
