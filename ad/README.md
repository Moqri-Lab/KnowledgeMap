# Alzheimer disease mechanism map

`ad/` holds a causal map of Alzheimer disease. It covers every leading mechanism, not only the genetic forms that
`kg_prototype/apoe4` models. The map runs from upstream causes (variants and non-genetic exposures) through
molecular, organelle, cell and tissue states to cognitive decline and AD. Every arrow is backed by verbatim
title or abstract quotes. Open `index.html` next to `kg.json`; the live page is at https://moqri-lab.org/KnowledgeMap/ad/.

Built 2026-12-02: **96 states, 182 causal steps, 291 evidence items from
227 papers, 31 therapies**. All
291 quotes were re-checked word for word against Europe PMC by `build_ad.py` (`QUOTE_CHECK.md`).

## Anchor review

The scope comes from **Knopman DS, Amieva H, Petersen RC, Chetelat G, Holtzman DM, et al. "Alzheimer disease",
Nat Rev Dis Primers 2021** (PMID 33986301, PMC8574196), the most-cited whole-disease AD review since 2021.
Its *Risk factors*, *Mechanisms/pathophysiology* and *Pharmacological approaches* sections were extracted for curation (that text is not included in this public copy;
read the review at https://pmc.ncbi.nlm.nih.gov/articles/PMC8574196/). Each arm's curator started from the named
review lines and used the review's citations as first-choice evidence (77 items are
`cited_by_review`). They then added newer primary papers (trials, human genetics, isogenic iPSC, 2021-2026).
Mechanisms the review explicitly leaves out (BBB, metabolic/mitochondrial, infection, senescence) are included
and tagged `review_section: "beyond_review"`. 68 of 182 steps carry that tag.

## Arms

| Arm | Steps | Papers | Steps from review |
| --- | --- | --- | --- |
| Amyloid | 12 | 23 | 12 |
| APOE and lipids | 32 | 62 | 14 |
| Sleep, clearance, vascular | 22 | 23 | 12 |
| Endolysosome and autophagy | 26 | 21 | 16 |
| Metabolism, infection, ageing | 23 | 19 | 7 |
| Microglia and inflammation | 29 | 20 | 23 |
| Synapse, circuits, cholinergic | 18 | 28 | 10 |
| Tau and networks | 21 | 28 | 20 |

Twelve shared **hub** nodes (`h_*`) join the arms: Abeta oligomers, plaques, tau, neuroinflammation, endolysosome,
lipids, BBB, mitochondria, synapses, neuronal loss, cognitive decline and AD. The H5 step (APOE4 lipid build-up
-> endolysosome dysfunction) is edge `g_e2`.

## Files

- `arms/*.json`: one curated arm each, written by a curator following `sources/ARM_SPEC.md`.
- `build_ad.py`: merges the arms with the APOE4 lipid/H5, tau, BBB and myelin arms of `kg_prototype/apoe4`,
  re-verifies every quote (cache in `sources/abstracts.json`), applies the integration decisions below and the
  curation rules, and writes `kg.json` and `QUOTE_CHECK.md`. Run `python3 ad/build_ad.py`, or add `--offline` to use only the cache.
- `index.html`: the viewer. Columns are biological scales, wires are coloured by arm, dark boxes are hubs, and tags show therapies.
  Click a box to see its evidence or an arm to trace it. It must be served next to `kg.json` (`python3 -m http.server`).

## Curation rules (same as kg_prototype, plus two)

- Only causal paths. There are no direct cause -> AD or cause -> cognition arrows; the build drops them (2 were dropped).
- Non-genetic causes are `kind: "exposure"` nodes: sleep loss, age, midlife hypertension, T2D, infection, periodontitis.
- Node labels name the changed state, and `sign: "+"` means the source state promotes the target state.
- Evidence is title or abstract only, one verbatim quote per item, re-verified at build. `agrees: false` keeps
  contradicting papers (25 items, mostly failed trials).
- `h_cog -> h_ad` is the only definitional link (`relation: "defines"`).
- The map carries **no scores**. The scoring method stays in `kg_prototype/` and is not applied here,
  so this folder can be shared once the provisional is filed.

## Integration decisions (in `build_ad.py`)

- Merged duplicates: `mx_apoe4` and `ap_e4hom` became `ap_e4`, `el_v_psen1` became `am_psen1`, `mx_age` became `cv_age`, and `mx_t2d` became `cv_dm`.
- Sign fixes, all of the form "decreased X -> Y" that had been entered as "-": `ap_edg3`, `el_e9`, `el_e10` and `el_e20`.
- The FAD arm of `kg_prototype/apoe4` was not imported because the amyloid curator owns those variants.
  Two items whose PMIDs failed lookup there were re-fetched and verified.

## Issue #8: making `am_syn_act` reachable

The amyloid-arm node `am_syn_act` ("Activity-dependent Abeta release") was silently dropped on every
build: no edge fed into it, so it was not forward-reachable from a root (roots are only
variant/exposure nodes). Fix (issue #8): added a minimal upstream exposure node `am_syn_up`
("Synaptic/neural activity, increased") and edge `am_e10` (`am_syn_up -> am_syn_act`, sign "+",
relation "causes") in `ad/arms/amyloid.json`, with evidence item `am_ev_synact` (Cirrito 2005,
Neuron, PMID 16364896; abstract quote verified against the Europe PMC cache in
`ad/sources/abstracts.json` — the abstract states the synaptic-activity -> interstitial-Abeta link
directly). The pre-existing edge `am_syn_act -> h_abo` was renumbered `am_e14` so `am_e10` is free
for the new edge; it keeps its verified evidence (`am_ev_cirrito`). No direct variant/exposure ->
AD or cognition arrow was created, and the `el_e23`/`el_e28` direct-arrow drops remain listed in
`QUOTE_CHECK.md` unchanged.

## Weakest links (29 steps marked proposed or contested)

- Brain cholesterol and lipid dysregulation -> Endolysosomal and autophagy dysfunction (proposed, 2 items)
- Abeta aggregation and plaque deposition -> Neuronal loss and brain atrophy (proposed, 8 items)
- Myelination of axons -> Neuronal loss and brain atrophy (proposed, 4 items)
- Neuronal endosomal-exosomal dysfunction (ELN) -> Endolysosomal and autophagy dysfunction (proposed, 2 items)
- Interstitial fluid / CSF tau, increased -> Tau hyperphosphorylation, aggregation and spread (proposed, 1 items)
- Advanced age -> Meningeal lymphatic drainage, decreased (proposed, 1 items)
- Meningeal lymphatic drainage, decreased -> Abeta aggregation and plaque deposition (proposed, 1 items)
- Cerebral small vessel disease (WMH, lacunes, infarcts), increased -> Blood-brain barrier and cerebrovascular dysfunction (proposed, 1 items)
- Midlife hypertension -> Abeta aggregation and plaque deposition (contested, 3 items)
- APP betaCTF (C99) accumulation -> Lysosomal membrane permeabilization, cathepsin release (proposed, 1 items)
- Type 2 diabetes / insulin resistance -> Brain insulin/IGF-1 resistance (IRS-1 serine phosphorylation) (contested, 4 items)
- Brain insulin/IGF-1 resistance (IRS-1 serine phosphorylation) -> Synaptic dysfunction and synapse loss (contested, 3 items)
- Brain insulin/IGF-1 resistance (IRS-1 serine phosphorylation) -> Mitochondrial dysfunction, glucose hypometabolism (proposed, 1 items)
- Mitochondrial dysfunction, glucose hypometabolism -> Neuronal oxidative damage (RNA/nucleic-acid oxidation) (proposed, 1 items)
- Neuronal oxidative damage (RNA/nucleic-acid oxidation) -> Neuronal loss and brain atrophy (proposed, 1 items)
- APOE e4 allele (rs429358), risk rises with dose; e4/e4 near-penetrant -> Brain herpesvirus/microbial infection or reactivation (proposed, 1 items)
- Brain gingipain (P. gingivalis protease) load -> Abeta aggregation and plaque deposition (proposed, 1 items)
- Brain gingipain (P. gingivalis protease) load -> Tau hyperphosphorylation, aggregation and spread (proposed, 1 items)
- Brain gingipain (P. gingivalis protease) load -> Microglial and astrocyte activation (neuroinflammation) (proposed, 1 items)
- PLCG2 P522R (rs72824905), protective -> Plaque-associated DAM microglial response, decreased (proposed, 2 items)
- ABI3 S209F (rs616338) -> Microglial plaque barrier and compaction, decreased (proposed, 2 items)
- Microglial Abeta uptake and clearance, decreased -> Abeta aggregation and plaque deposition (contested, 3 items)
- Endolysosomal and autophagy dysfunction -> Microglial NLRP3 inflammasome/caspase-1 activation (proposed, 1 items)
- Microglial reactivity to tau pathology, increased -> Tau hyperphosphorylation, aggregation and spread (contested, 2 items)
- Abeta aggregation and plaque deposition -> Basal forebrain cholinergic neuron degeneration (proposed, 1 items)
- Basal forebrain cholinergic neuron degeneration -> Neuronal loss and brain atrophy (proposed, 1 items)
- Cortical cholinergic deficit (ChAT/acetylcholine loss) -> Cognitive decline and dementia (contested, 2 items)
- Default mode network failure / cascading network failure -> Neocortical tau spread beyond medial temporal lobe (proposed, 2 items)
- Abeta aggregation and plaque deposition -> Default mode network failure / cascading network failure (proposed, 1 items)

## Open next steps

1. Have a human verify the sign and direction on the 23 proposed steps, and on the microglia arm's
   stage-dependent TREM2 edges.
2. Look up gnomAD frequencies for the variant nodes. Most say "not looked up" or quote the abstract.
3. Add the missing mechanisms: TDP-43 and Lewy co-pathology, sex and hormonal effects, and the gut microbiome.
4. Once the provisional is filed, decide whether to run the scorer on this map. That needs a definition
   of "solved" for a multi-cause disease.
