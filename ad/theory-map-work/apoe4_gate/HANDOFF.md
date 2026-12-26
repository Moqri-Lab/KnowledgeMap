# Handoff: APOE4 and amyloid evidence set

> **25 December 2026:** `gate.py`, this gene's own gate script, has been deleted, and so have the helper scripts the shared builder replaced (`merge_calls.py`, and `build_data.py` for SORL1 and TREM2). The list is made by `../gate/rules.py` (see README.md). Where this file mentions those scripts it describes how the earlier list was made; the scripts themselves are in the history of the public repository.

Status on 18 December 2026. Everything needed is in this folder. Read `README.md` for the full method; this page says where things stand and what comes next.

## The map as it stands (23 December 2026)

The page in `map/` is the same, byte for byte, as the public page at https://moqri-lab.org/KnowledgeMap/ad/apoe4-amyloid-theory-map/ and covers five genes: APOE4, SORL1, TREM2, PSEN1 (papers from 1996 to 1999) and PSEN2.

- `map/template.html` is the page without data. `map/layers/<GENE>.json` is one gene's data; `map/layers/order.json` sets the order of the gene switch. `map/data/` holds the tables the page links to: each gene's screened list, the full-text check of the APOE4 map papers, and the papers removed by the country rule. `map/data/README.md` describes them.
- `python3 build_map.py` puts template and layers together into `map/index.html`.
- `python3 import_site.py <checkout of Moqri-Lab/KnowledgeMap>` refreshes template, layers and `map/data/` from the site. Run it after pulling the site and before any change here, so that work done on the site elsewhere is not overwritten.
- To change the page: edit `map/template.html` (layout, the side-by-side gene table) or a layer, run `build_map.py`, and copy `map/index.html` and `map/data/` to the site folder.

**What is rebuilt here and what is only kept.** The PSEN1 and PSEN2 layers are built here from their readers' calls: `../psen1_gate` and `../psen2_gate`, each with `build_layer.py`. The APOE4, SORL1 and TREM2 layers are not: they were changed on the page itself by a chain of patch scripts (the wider country rule, first or last author in one of eight countries; the reading of the APOE4 map papers in full; display changes), and those scripts cannot be run again on today's page. The scripts, the affiliation data behind the country rule and the full-text readings with their evidence are kept in `../site_work` as a record; `../site_work/README.md` lists them. For these three genes the layer in `map/layers/` is the source: edit it there. The scripts described below (`gate.py`, `merge_calls.py`, and the reader passes in `screening/`) reproduce the APOE4 list as it stood before those steps: 845 papers, verdicts from abstracts. The map builder for that state is kept as `superseded/build_map_abstracts_only.py` and is not used. The same holds for `../sorl1_gate` and `../trem2_gate`, whose `build_data.py` writes a layer from abstracts that the page no longer reads.

## The goal

Find and rank the competing explanations for one observation: **APOE4 carriers have more amyloid-β in the brain.** The plan has four steps:

1. A person fixes the two anchor points every explanation must pass through: apoE and amyloid-β.
2. A person sets the gate: the rule for which papers enter.
3. AI finds the theories in the gated papers.
4. AI ranks the theories by the evidence for and against each.

**Steps 1 and 2 are done. Steps 3 and 4 have not started.**

## What exists

- **A gate that runs from scratch.** `python3 gate.py --fresh` searches PubMed and OpenAlex, applies 11 rules and writes the paper list. Run on 18 December 2026 it gave 845 papers.
- **A screen of all 845 papers**, done by Claude readers from titles and abstracts: a first reader on every paper, a skeptical second reader on every relevant call, and a third reader on disagreements.
- **The result:** `data/candidates_screened.csv`.

| | Papers |
|---|---|
| Direct evidence | 162 |
| Partly relevant | 265 |
| Not relevant | 305 |
| Reviews (theory statements, not evidence): central / partial / not relevant | 20 / 38 / 55 |

Each relevant paper also carries the study system, the comparison made, whether a cause was manipulated, whether amyloid was measured, a one-line finding, and a first-pass theory tag.

## What the screen already suggests

These are tags from abstracts, not conclusions.

- **Evidence by system:** of the 427 relevant articles, 173 are in animals, 89 in cells, 86 in the test tube, 41 in living people and 33 in human tissue.
- **Papers by route (direct in brackets):** binding 54 (30), deposit formation 49 (20), production 37 (14), breakdown by cells 34 (13), aggregation in solution 34 (27), vessel-wall amyloid 22 (8), receptor transport 20 (12), clearance from brain 15 (6). The routes are steps in the life of Aβ, set by two readers who read every relevant paper for that purpose.
- **What about apoE was studied:** isoform 212, amount 61, structure or fragment 31, presence only 27, lipid loading 24, blocking the apoE–Aβ contact 19, cell source 17, rare variant 6, other 30.
- **Binding and aggregation point opposite ways.** Among the papers first tagged as binding or aggregation, where variants were compared, apoE4 bound Aβ less in 12 papers and more in 7, but promoted fibrils or plaques more in 21 and less in 1.
- **No route:** 162 relevant papers (32 direct) test no step: 76 measure plaque load as an outcome, 45 the level of Aβ only, 30 the damage Aβ causes, and 11 apoE itself. The map keeps them as a separate group, not a route.
- **Reviews:** of 58 relevant reviews, counted by the broader theory names the reviews were tagged with, 25 name fibril or plaque formation, 10 name binding, 23 name clearance with no route, 16 receptors, 13 lipidation.
- **A paper to read first:** Verghese 2013 (PMID 23620513) reports that apoE barely binds soluble amyloid-β yet still changes its clearance through a receptor. It cuts against the most-cited account.

## Decisions already made by the project lead

Do not change these without asking.

- ApoE must be named in the title. Amyloid-β must be in the title or at least three times in the abstract.
- Studies of people only are out, unless PubMed also gives them a laboratory-method tag. Reviews are in, as theory statements only.
- No filter on year or citation count.
- Papers whose first author is in China are out.
- Low-rated journals are out, by the three-part test in rule 10.
- Conference abstracts, proceedings chapters, replies and newsletters are out.
- Papers on apoE's own structure, aggregation, lipidation or breakdown count as partly relevant even with no amyloid result.

## Next steps

1. **Define the theories.** The six routes on the map (steps in the life of Aβ, in three groups) are a starting list, not a settled one. Step 3 should derive the theories from the 162 direct papers and the 20 central reviews, then state for each theory what result would count against it.
2. **Read full text for the direct papers.** The calls so far rest on abstracts.
3. **Score each direct paper against each theory** as supporting, contradicting or silent, with the result quoted.
4. **Rank the theories** and show which experiments separate them.

## Known weak points

- **Not-relevant calls had one reader.** A second reader on a sample of the 305 would show how many relevant papers were excluded.
- **The gate misses relevant work by design:** papers where apoE is not in the title (for example on its receptors or on TREM2) and studies of people only.
- **Direct versus partial is a soft line.** The second readers moved 16 calls across it.
- **Three small tables were made by hand** (`manual/`): 13 countries, 13 items judged not peer reviewed, and one review's theory list. Treating symposium chapters as not peer reviewed is an assumption.
- **PubMed and OpenAlex change daily.** A fresh run later will add papers and may move a journal across the cut-off. `data/cache/` holds the answers this run used.
- **The reading step has no script.** It was done by Claude readers given the files in `screening/` and the batches in `data/batches/`; `README.md` says which model did which step.

## Files

| File | What it is |
|---|---|
| `README.md` | The method: every rule with its reason and count, and how the screen works |
| `gate.py` | Builds the paper list |
| `make_batches.py` | Splits abstracts into reading batches |
| `merge_calls.py` | Turns the readers' calls into the final call |
| `screening/` | Reader instructions, validators and worked examples |
| `manual/` | The hand-made tables |
| `data/candidates_screened.csv` | The result |
| `build_map.py`, `map/index.html` | The interactive map of the 42 direct papers that support or contradict their route's claim about apoE4 (six routes; binding is not one), plus six landmark papers on the timeline: routes, papers over time, the key studies, and what reviews say |
| `data/reader_calls/`, `data/batches/` | What each reader was given and returned |
| `data/excluded_*.csv` | Papers removed by the country, journal and peer-review rules |
