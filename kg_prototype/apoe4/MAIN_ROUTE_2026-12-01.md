# The amyloid route is now the main path — Genetic Alzheimer disease graph

2026-12-01. Graph: `kg_prototype/apoe4/` — "Genetic Alzheimer disease (APOE4, APP, PSEN1/2)".
Change: 1 new edge, 23 new abstract-level evidence items (59 -> 82 on edges; 111 attachments).
Files written: `kg.json` only. Scored with `score.py` v0.7 and v0.8 (identical results).

## Result

Whole graph: **chain 0.84, not solved**, best path

    PSEN1 variants -> Abeta42/Abeta40 ratio -> Abeta imbalance -> neurodegeneration -> AD

Under v0.8 the rule-selected main path and the best-evidenced path **coincide** (`differs: false`,
convergence node `n_ab`, 6 variants converging). The APOE4 lipid arm no longer wins: 0.84 vs 0.83,
on score rather than on a tiebreak.

| variant (others removed) | before | after | best path | weakest step | solved |
| --- | --- | --- | --- | --- | --- |
| PSEN1 | 0.81 | **0.84** | eF4 eF6 e5 e6 | Abeta42/40 -> Abeta imbalance | no |
| PSEN2 | 0.74 | **0.84** | eF5 eF6 e5 e6 | Abeta42/40 -> Abeta imbalance | no |
| APOE4 | 0.83 | 0.83 | e1 e4 e5 e6 | APOE4 -> astrocyte lipid | no |
| APP duplication | 0.37 | **0.76** | eF1 eF2 e5 e6 | duplication -> APP level | **yes (artefact, see below)** |
| APP missense | 0.70 | 0.70 | eF3 e5 e6 | APP missense -> Abeta imbalance | no |

Edge support: eF2 0.37 -> 0.99, eF5 0.74 -> 0.99, eF6 0.81 -> 0.84, eF4 0.98 -> 1.00,
e5 0.97 -> 0.98, new eF12 (Abeta -> tau) 1.00 over 11 papers.

## What the new evidence is

- **New edge eF12, Abeta -> tau pathology**, 11 papers: the two 2001 Science amyloid-injection /
  double-transgenic experiments, Hurtado 2010, Kwak 2020 (Abeta42/40 ratio induces tangles in
  *human* neurons), Hanseeuw 2019 x2 incl. the PSEN1 E280A kindred, Pontecorvo 2017, Selkoe &
  Hardy 2016, Steward 2023, and the lecanemab/donanemab trials propagating from the Abeta node.
  `evT4` was deliberately **not** attached: its quote says tau spread scaled with ApoE4 dose
  *independent of amyloid*, so it does not support this step.
- **PSEN in human neurons**: Yagi 2011, Liu 2014 (patient iPSC, no overexpression), Arber 2020,
  and the isogenic CRISPR correction of PSEN2 N141I (Ortiz-Virumbrales 2017) normalising Abeta42/40.
- **APP gene dosage, both directions**: Ovchinnikov 2018 (deleting the supernumerary APP copy in
  trisomic iPSC, plus CRISPRa in euploid cells), Hung 2024 (APP ASO in patient iPSC neurons),
  Annus 2016 (PiB-PET in 49 adults with Down syndrome), Selkoe & Hardy 2016.
- **Ordering in people**: McDade 2018 (DIAN, 217 participants) and Villemagne 2013 (AIBL, 200).

## Two things to fix in the rule, not in the data

1. **APP duplication reads "solved" and should not.** The v0.7 clause accepts a rescue whose
   `system.species` is human; Hung 2024 is an ASO in *patient iPSC neurons*, a molecular correction
   in human cells, not a correction in a patient. v0.7 currently treats human cells as equivalent to
   patients. The whole-graph verdict is unaffected (eF2 is off the best path), but prune the APOE4
   and PSEN nodes and the graph would read solved. The same question decides PSEN2: the CRISPR
   correction was classified `cell_genetic` (SCHEMA lists isogenic iPSC there); called `rescue`, the
   PSEN2 route and the whole graph would flip to solved on the same cell-level evidence.
2. **The limiting step is limited by the scale-gap rule, not by papers.** eF6's raw support is 0.996
   over 10 papers; it is multiplied by 0.85 because Abeta42/40 is `molecular` and the Abeta node is
   `cell`. The anti-amyloid trials cannot relieve it because they act on the step's *target*. "0.84"
   is a 0.996 step carrying a scale penalty — SCHEMA lesson 4 again.

## Fragility (drop-one-paper, 74 papers, v0.7)

- Whole graph: **74 of 74 keep the call** (not solved); lowest chain after any single removal 0.84
  (Lewis 2001). The best path stays `eF4 eF6 e5 e6` in all 75 scenarios, so the amyloid route's win
  over the lipid arm no longer rests on one paper.
- Per variant, no verdict flips except APP duplication, whose "solved" disappears if either
  Sleegers 2006 or Hung 2024 is dropped — a second reason to read it as a rule artefact.

## Checks

All 23 quotes re-fetched from Europe PMC and asserted verbatim against `abstract + title`: 23/23.
All three Cell Ontology ids re-verified by label through OLS4 (CL:0000540 neuron, CL:0000108
cholinergic neuron, CL:0011020 neural progenitor cell). Every new item carries `perturbed_node`,
`system.cell_type` / `system.cell_type_ids` (empty for the 10 cohort, cell-free and review items)
and `added: "2026-12-01 amyloid main-route pass"`. Scores, quote checks and the drop-one-paper run
above were re-run independently after the build.
