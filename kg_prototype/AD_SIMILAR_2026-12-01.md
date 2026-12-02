# Five solved diseases closest to genetic AD (2026-12-01)

Built in parallel by five agents from one brief, abstract level only, every quote verified verbatim
against Europe PMC, codes looked up from MONDO through the EBI OLS4 API, cell types tagged with
Cell Ontology IDs on every node and every evidence item. Scored with v0.7. Median build time 15 minutes
(range 11.0 to 19.9). Graphs: `npc/`, `mld/`, `cln2/`, `ald/`, `ctx/`.

## Why these five

Ranked by how closely they match an arm of the genetic AD graph: lysosomal lipid storage (the H5 arm),
oligodendrocyte cholesterol and myelin, glial lipid handling, and barrier failure. All five are
neurodegenerative, lipid or lysosomal, glial, and have an approved therapy.

| Disease | Gene | Matches which AD arm | Best path (v0.7) | Solved | Weakest step | Papers |
| --- | --- | --- | --- | --- | --- | --- |
| Niemann-Pick C | NPC1/NPC2 | H5 lysosomal cholesterol | **0.82** | yes | lysosomal cholesterol to lysosomal function (0.82) | 25 |
| Cerebrotendinous xanthomatosis | CYP27A1 | cholesterol handling, myelin | **0.81** | yes | axon loss to neurological dysfunction (0.81) | 28 |
| Cerebral adrenoleukodystrophy | ABCD1 | lipid plus glia, and BBB | **0.79** | yes | mitochondrial/redox failure to microglial death (0.79) | 39 |
| Metachromatic leukodystrophy | ARSA | oligodendrocyte myelin | **0.75** | yes | oligodendrocyte injury to demyelination (0.75) | 22 |
| CLN2 Batten | TPP1 | lysosome to neurodegeneration | **0.70** | yes | storage-laden lysosome to neuron loss (0.70) | 23 |

Genetic AD for comparison: whole graph 0.83, **not solved**; per variant APOE4 0.83, PSEN1 0.81,
PSEN2 0.74, APP missense 0.70, APP duplication 0.37.

Left out on purpose: SOD1-ALS. Tofersen slows decline rather than correcting the chain, so under v0.7 it
would fail exactly as APOE4 does. It is a candidate second negative control, not a solved comparator.

## Shared nodes: where the solved graphs touch the AD arms

| State | Genetic AD node | Solved-disease counterparts |
| --- | --- | --- |
| Undegraded lipid inside a glial cell | `n_lip` (astrocyte cholesterol), `n_ochol` (oligodendrocyte cholesterol) | NPC `n_chol`, MLD `n_sulf`, ALD `n_vlcfa`, CTX `n_brst` |
| Endolysosomal function failing under that load | `n_lys` (0.53, `proposed`) | NPC `n_lyso` (0.82), CLN2 `n_incl` (0.70), MLD `n_lyso` (0.82), ALD `n_mito` (0.79, organelle failure at the same position) |
| Microglial and astrocyte activation | `n_glio` | NPC `n_glia`, MLD `n_micro`, ALD `n_mg`, CLN2 glial component |
| Myelination lost | `n_myel` (0.33 to neurodegeneration) | MLD `n_dem`, ALD `n_cald`, NPC `n_myel`, CTX `n_axon` |
| Blood-brain barrier integrity | `n_bbb` | ALD `n_bbb` (identical state, and the one corrected in patients) |
| Tau hyperphosphorylation | `n_tau` | CTX `n_tau` (cholestanol worsens tau pathology in P301S mice) |
| Neurodegeneration and cognitive decline | `n_nd` | all five |

## The one difference that separates them from H5

Every one of the five has a **human** experiment that changes the disease node itself and watches the
state come back:

- NPC: wild-type NPC1 cDNA into patient fibroblasts corrects the cholesterol storage (Carstea 1997), and
  lowering the stored lipid restores lysosomal proteolysis (Elrick 2012).
- MLD: restoring the enzyme in presymptomatic children prevents demyelination and decline (Biffi 2013,
  Sessa 2016, Fumagalli 2022).
- CLN2: AAV9-TPP1 in patient-derived retinal organoids prevents the storage accumulating (Corti 2025).
- Cerebral ALD: donor myeloid cells carrying the transporter normalise barrier permeability in patients
  (Orchard 2019, Lauer 2023).
- CTX: chenodeoxycholic acid normalises the toxic sterol branch, and in patient iPSC neurons it rescues
  axonal degeneration (PMID 37024986).

The genetic AD graph has no such item. Its lipid arm rests on genotype comparisons that read out lipid and
lysosome together, and its only corrective rescues are in mice. That, not a missing idea, is the gap.

## Honest notes from the five builds

- Each graph carries contradicting papers: ASA-null mice store sulfatide but do not demyelinate (MLD);
  axons survive chronic demyelination (the same paper that holds the AD myelin arm at 0.33); cholestanol
  was not toxic to cultured neurons (CTX); Abcd1-null mitochondria measured normal (ALD); CLN2's own
  review says the damage is unrelated to the storage material.
- Three graphs rest on a single paper for the *label*: NPC on Carstea 1997, CLN2 on Corti 2025, and in ALD
  seven removals flip the label only by handing the best-path slot to a branch no therapy acts on, which is
  a path-selection artefact worth fixing in the scorer rather than a fragility in the evidence.
- Cerebral ALD shows SCHEMA failure mode 3 cleanly: the barrier state is corrected in patients while the
  demyelination is only arrested, so the verdict depends on which readout you score.
- Hand-filled codes, flagged in each `by_hand`: ICD-10 for CLN2 (E75.4, covers all NCL), ALD (E71.520,
  ICD-10-CM only) and CTX (E75.5); OMIM for NPC, MLD and ALD, which MONDO does not xref.
