# Disease mechanism graph: schema v0.2

2026-12-01. This replaces the MecCog-shaped v0.1 used in sickle_cell_kg.json. It does not follow MecCog's format.
Evidence is cited at the paper level, and taken only from the title and abstract (Europe PMC or PubMed). Each item keeps one quoted sentence from the title or abstract as its basis. Full text and figure panels are optional and left out for now.

## Five design choices

1. **Nodes are biological states, not bare entities.** A node is "what changed", for example "HbS polymer, increased, in deoxygenated red cells". This gives edges one plain meaning: a change in the source causes a change in the target. It also lets solved and unsolved diseases share motifs such as loss of a lysosomal enzyme leading to substrate build-up.
2. **Variants and drugs are both perturbations.** A therapy is a counter-perturbation acting on a node in the same graph. "Where can this chain be reversed, and with what modality?" then becomes a graph query.
3. **Scale is an attribute, not a fixed lane.** The graph is a DAG that can branch, take modifiers and contain loops (for example GBA1 and alpha-synuclein). The layout ranks nodes by scale, but the model never forces a single linear chain.
4. **"Solved" is defined by evidence.** A disease counts as solved when it has a variant-to-disease path in which every step scores at least 0.6 support under the v0.4 rule below, with at least one rescue and at least one human item on that path. Association edges never count as a path. This replaces MecCog's per-step ratings.
5. **Evidence is typed by experiment design, not by a class number.** Each evidence item records what was perturbed, how, in which system, and what was read out. Support is computed from these fields.

## JSON layout

```json
{
  "schema_version": "0.2",
  "disease": {"id": "MONDO:0011382", "label": "Sickle cell disease", "inheritance": "AR"},
  "nodes": [
    {"id": "n_var", "kind": "variant", "label": "HBB c.20A>T (p.Glu7Val)",
     "xref": ["HGNC:4827", "dbSNP:rs334"], "scale": "dna",
     "state": {"property": "sequence", "change": "altered"}, "context": {}},
    {"id": "n_poly", "kind": "process", "label": "HbS polymerisation",
     "xref": [], "scale": "molecular",
     "state": {"property": "aggregation", "change": "increased"},
     "context": {"cell_type": "CL:0000232", "condition": "deoxygenated"}}
  ],
  "edges": [
    {"id": "e1", "source": "n_hbs", "target": "n_poly", "sign": "+",
     "relation": "causes", "necessary": "unknown", "sufficient": true,
     "status": "established", "evidence": ["ev3"], "support": null}
  ],
  "interventions": [
    {"id": "t_exa", "label": "Exa-cel (Casgevy)", "modality": "gene_editing",
     "acts_on": "n_bcl11a", "sign": "-", "status": "approved", "approval_ref": "FDA 2023"}
  ],
  "evidence": [
    {"id": "ev3", "pmid": "4531026", "cite": "Hofrichter 1974 PNAS",
     "design": "biochemical", "perturbation": "none", "system": {"species": "human", "model": "purified protein"},
     "readout": "gelation delay time", "agrees": true,
     "summary": "One sentence on what was shown.",
     "source_text": "abstract", "quote": "sentence copied from the title or abstract",
     "figure_panel": null}
  ]
}
```

### Controlled values

- **node.kind:** variant, gene, transcript, protein, complex, metabolite, process, organelle, cell, tissue, phenotype, disease
- **node.scale** (layout rank): dna, rna, protein, molecular, organelle, cell, tissue, organism
- **state.property:** sequence, amount, activity, localization, aggregation, structure, survival, function
- **state.change:** increased, decreased, altered, gained, lost
- **edge.sign:** + (raises or causes the target state), - (prevents or lowers it)
- **edge.status:** established, supported, proposed, contested, refuted (set by hand at first, later from support)
- **evidence.design:** review (a review or textbook stating the step as consensus; at most one counted per step), human_genetics, patient_observation, model_genetic (knock-out, knock-in, transgenic), cell_genetic (CRISPR, siRNA, isogenic iPSC), pharmacological, rescue, biochemical, clinical_trial
- **intervention.modality:** enzyme_replacement, protein_replacement, gene_addition, gene_editing, aso, sirna, splice_modifier, corrector_potentiator, chaperone, small_molecule_inhibitor, small_molecule_activator, antibody, substrate_reduction, scavenger_chelator, cofactor_product_replacement, cell_therapy
- **evidence.source_text:** title, abstract (default), full_text. The quote must appear verbatim in that text, so a script can check it against the Europe PMC abstract.
- **intervention.status:** approved, withdrawn, contested, trial

### Scoring v0.7 (current rule): the corrective rescue has to be in the disease's own system

v0.7 keeps v0.6 and tightens one clause, again because of the APOE4 control. When the APOE4 graph gained its
blood-brain-barrier arm (pericyte CypA-NF-kB-MMP9), that arm scored 0.76 with a mouse rescue marked corrective
(CypA ablation in APOE4 knock-in mice restores barrier integrity), so APOE4 came out solved. A rescue in a model
organism is evidence that the step is causal; it is not evidence that the chain is the one running in patients.

v0.7 therefore counts a corrective rescue towards "solved" only when it is in the disease's own system:
- a rescue or trial item with `effect` other than `attenuates` whose `system.species` is human, or
- a human allele that spares the phenotype — a `human_genetics` item marked `effect: "corrects"` whose
  `perturbed_node` lies on the path and is not the variant node itself (nature's own corrective experiment:
  in-frame Becker alleles for DMD, where exon skipping is the engineered version of the same thing).
Model rescues still raise step support; they just no longer license the label on their own.

### Generalisation test (2026-12-01): 10 new diseases, rule untouched

Ten diseases were picked from `solved_diseases/solved_with_drug.xlsx` across tiers and modalities and built in
parallel by three agents from the same brief, each at abstract level with verbatim quotes: haemophilia B, Fabry,
Pompe, hereditary ATTR amyloidosis, alpha-1 antitrypsin deficiency, hereditary angioedema, Duchenne, Wilson,
primary hyperoxaluria type 1 and tuberous sclerosis. Median build time was about 7 minutes per disease
(range 3.7-22). Result under v0.7, with no change to the rule for the new diseases:

| Disease | Best path score | Solved | Weakest step |
| --- | --- | --- | --- |
| HAE | 0.88 | yes | permeability to attacks |
| ATTR | 0.87 | yes | nerve fibre loss to polyneuropathy |
| PH1 | 0.86 | yes | crystals to kidney failure |
| Fabry | 0.85 | yes | podocyte injury to nephropathy |
| Pompe | 0.84 | yes | glycogen to engorged lysosome |
| Haemophilia B | 0.81 | yes | thrombin generation to plug |
| Wilson | 0.79 | yes | export failure to copper accumulation |
| Alpha-1 antitrypsin | 0.67 | yes | elastin loss to emphysema |
| Duchenne | 0.92 | yes, on the Becker allele | DGC loss to fragile sarcolemma |
| Tuberous sclerosis | 0.73 | **no** | lesion growth to hamartomas |

Eight of ten passed outright, Duchenne passed only once the human protective allele was curated, and tuberous
sclerosis honestly fails: its mechanism is well evidenced, but everolimus shrinks lesions in a minority of
patients (`attenuates`) and the only corrective rescue is in mice. Fourteen of the sixteen real diseases in the
set are now solved, APOE4 is not, and no single paper flips any verdict except in three graphs where one paper
each still carries the label (Fabry 12427118, PH1 36449101, Pompe 17151339).

Failure modes the agents hit, worth fixing before scaling to 87:
1. **Therapy propagation is too generous.** A trial item acting on a node counts as direct evidence for every step
   leaving that node, including steps in another organ arm with an unrelated readout (a cardiac antibody trial
   firing on the nerve-fibre step in ATTR). `perturbed_node` needs a `readout_node` partner.
2. **Downstream organ steps are where every graph thins out.** In almost every disease the weakest step is the last
   mechanistic one before the phenotype, because nothing perturbs that node directly.
3. **Gain-of-function diseases hinge on which readout you score**, the molecular one (serum TTR, plasma AAT) or the
   clinical one. Scored honestly, alpha-1 antitrypsin's approved lung therapy is not corrective at all.
4. **Scale resolution decides graph shape**, not evidence: a disease whose literature happens to describe an
   organelle-level state avoids the black-box penalty; haemophilia B has no honest node between thrombin
   generation and the haemostatic plug, so it keeps one.
5. Abstract-only curation loses results sections, and Europe PMC text carries invisible characters that break
   verbatim quote checks.

### Scoring v0.6 (previous rule): a rescue must correct, not merely slow

v0.6 keeps every v0.5 weight and adds one requirement, because of what the APOE4 control did once it was curated honestly. Each rescue or trial item may carry `effect: "corrects" | "attenuates"` (missing counts as corrects). A disease is called solved only if some item on the path is a rescue, or a therapy acting on a node of the path, whose effect is not `attenuates`. v0.6 also prefers the longer of two paths whose best path scores are within 0.05, so a coarse two-step route does not displace a resolved one that scores the same.

Why this was needed: after adding the established amyloid-arm evidence to APOE4 (two anti-amyloid trials, the APP locus duplication, the protective A673T variant), the APOE4 chain reached **0.75** with human evidence on it, and lecanemab and donanemab are real approved therapies acting on a node of that path. Under v0.5 that made APOE4 "solved" — a false positive for the one disease in the set nobody considers solved. The discriminating fact is not that evidence is missing but that both therapies *slow* decline (about 0.45 CDR-SB points over 18 months) rather than correcting the state, whereas PKU gene transfer, LDL receptor gene transfer, enzyme replacement and SMN restoration each return the perturbed state to near normal. v0.6 encodes exactly that difference.

APOE4 after honest curation (12 papers, v0.6): chain 0.75, **not solved**, weakest step amyloid imbalance to neurodegeneration (0.75), and the H5-specific step, lipid build-up to endolysosome function, sits at 0.53 with two papers and `status: proposed`. So the negative control now fails for the right reason: the causal arm is well evidenced, but nothing corrects it and the lipid-to-lysosome step the hypothesis rests on is the thinnest link in the graph.

### Scoring v0.5: what each paper changed (previous rule)

Updated 2026-12-01. v0.5 keeps v0.4 and replaces the text heuristics for directness with a hand-assigned field, `evidence.perturbed_node`: the node id the experiment changed, or `"none"` if nothing was changed. It is stored in each disease's `kg_additions.json` (`perturbed` map) until kg.json files are consolidated. For a step A -> B, a paper is:

- **direct** (full weight) if it changed A, a state equivalent to A, or it is a therapy's rescue or trial acting on A. Equivalent means the variant and the protein it directly encodes, or pairs listed in `same_entity` (for example the LDL receptor and its clearance activity);
- **upstream** (x0.5) if it changed a state earlier in the chain, so A and B moved together (MecCog class 2);
- **indirect** (x0.5) if it changed some other state, including B itself;
- **correlative** (x0.5) if nothing was changed.

Reviews keep their own weight. The viewer no longer recomputes scores: `build_viewer_v2.py` embeds `score.py`'s v0.5 output, and each paper in the side panel is tagged direct, upstream, indirect or correlative.

Result (2026-12-01, after adding 9 direct-perturbation papers: transfusion trials for sickling to vaso-occlusion, motor-neuron-specific SMN rescue, liver PAH gene therapy, bicarbonate rescue of CF mucus): CFTR 0.65, FH 0.85, Gaucher 0.75, HBB 0.78, PKU 0.81, SMA 0.71, all solved; APOE4 H5 0.00, not solved. Before those papers, v0.5 failed CFTR, HBB and PKU, because their downstream steps rested only on upstream perturbations such as knockouts.

Lesson: most published support for downstream steps comes from changing the gene and watching everything downstream move together. That shows the chain holds as a whole, not that each step does. Direct tests of a downstream step usually come from therapies or cell-specific rescues, so curation for the 87 diseases should look for those first.

### Scoring v0.4 (previous rule, kept for comparison)

Updated 2026-12-01 after a calibration pass on the six prototypes (all known to be solved with an approved drug) plus one negative control (`apoe4/`, the APOE4 H5 route, known unsolved). `score.py` implements v02, v03 and v04 side by side; the viewer uses v04 and matches `score.py` on every edge.

**Evidence weight w** = design weight × modifiers.

- Design weight: rescue 0.8; model_genetic, cell_genetic 0.7; human_genetics, clinical_trial 0.6; pharmacological 0.5; review 0.5 (at most one per step); biochemical 0.4; patient_observation 0.3.
- x0.8 if the system is not human.
- x0.5 if correlative: nothing was perturbed. Comparing genotypes (variant, allele, deletion, knock-out, transgene, heterozygous vs homozygous) counts as a perturbation, following MecCog's rule that observing a genotype counts like manipulating it.
- x0.5 if indirect: a clinical trial on a step its therapy does not act on, an item listed in the edge's optional `indirect` list, or `evidence.directness = "indirect"`.
- A therapy's rescue and clinical-trial items count as **direct** evidence for every step leaving the node the therapy acts on. Restoring that node and seeing the disease reverse is the strongest test of what lies downstream of it.

**Step support** = 1 - product of (1 - w) over agreeing items, minus half the same over disagreeing items. Then:

- Capped at 0.50 with one independent paper and 0.75 with two.
- x0.85 for each scale rank the step skips beyond one (DNA or RNA to protein is not a skip), unless a human rescue or a therapy acting on the source spans the step. Either way, a skipping step is flagged as a **black-box step**: causally supported, mechanism not in the graph. The viewer counts black-box steps on the main chain.
- `part_of` edges (a phenotype inside the disease definition) score 1.
- Association edges (`increases_risk`, `associated_with`) are shown but never used as a mechanism path.

**Best path score** (called `chain` in score.py's output) = the best variant-to-disease path, scored by its weakest step. **Solved** = best path score >= 0.6, a rescue on the path (a rescue item, or a therapy on a path node backed by rescue or trial evidence), and human genetics or trial evidence on the path.

### Calibration result (2026-12-01, v0.6 rule, after the full evidence pass)

| Disease | v0.2 | v0.3 | v0.4 | v0.5 | Solved v0.2/v0.3/v0.4/v0.5 | Drop-one-paper check (v0.5) |
| --- | --- | --- | --- | --- | --- | --- |
| CFTR | 0.90 | 0.75 | 0.86 | 0.81 | Y/Y/Y/Y | 14 of 14, lowest chain 0.65 |
| FH | 0.96 | 0.70 | 0.87 | 0.85 | Y/Y/Y/Y | 11 of 11, lowest 0.66 |
| Gaucher | 0.98 | 0.74 | 0.96 | 0.96 | Y/Y/Y/Y | 5 of 5, lowest 0.86 |
| Sickle cell (HBB) | 0.60 | 0.79 | 0.81 | 0.78 | n/Y/Y/Y | 14 of 14, lowest 0.64 |
| PKU | 0.80 | 0.57 | 0.94 | 0.94 | Y/n/Y/Y | 14 of 14, lowest 0.86 |
| SMA | 0.96 | 0.72 | 0.94 | 0.90 | Y/Y/Y/Y | 17 of 17, lowest 0.74 |
| APOE4 H5 (negative control) | 0.80 | 0.26 | 0.00 | 0.75 (v0.6) | n/n/n/**n** | 9 of 9 keep the label, lowest 0.50; solved under v0.5 once curated, which is why v0.6 exists |

All six solved diseases now carry at least three independent papers on every main-chain step, and no single paper's removal changes any solved/not-solved call. Before the second evidence pass, five of the six hinged on one paper somewhere (CFTR on Gabriel 1993 / Rogers 2008 / Kopelman 1988, FH on Hobbs 1993, Gaucher on Tsuji 1987/1988, PKU on Harding 2006, SMA on Monani 2000 / Lefebvre 1995).

Evidence added across the curation passes (50 papers, abstract-level, every quote checked verbatim against Europe PMC, all stored in each `kg_additions.json` with `kg.json` untouched): FH 6, PKU 10, HBB 10, SMA 6, Gaucher 9, CFTR 17. Totals per graph now: CFTR 63, PKU 29, FH 26, HBB 25, Gaucher 25, SMA 24, APOE4 8 (200 evidence items in all). After the side-branch pass the weakest remaining steps are CFTR's class II surface-stability branches (0.40) and sickle-cell adhesion (0.41); nothing on a main chain is below 0.56. The v0.2 rule scored APOE4 at 0.80 through its genetic association edge alone, which is the failure the later rules fix.

### Lessons for scaling to all 87 diseases

1. **"Solved" mixes two questions; keep them apart.** Causal support (does restoring A reverse B) and mechanistic resolution (do we know how) are different. SMN loss to motor-neuron death and blood Phe to intellectual disability are causally proven in humans by therapies but mechanistically open. Score the first; flag the second as black-box steps rather than failing the disease.
2. **Coverage is the main cause of false "unsolved".** FH, PKU and HBB failed v0.3 because their weakest steps had one or two abstracts in the graph, not because the science is weak. Budget at least three independent papers per main-chain step, including one perturbation in the source node and one review for textbook steps.
3. **Single papers carry too much weight.** Drop-one-paper flips the label for 4 of 6 diseases on one or two papers. Aim for two independent perturbation papers on every main-chain step; report this check with every score.
4. **Therapies are the best evidence and must be wired to edges.** Trial and rescue items were attached to therapies but not to the steps they test. The scorer now propagates them; curators should still attach them explicitly.
5. **Record what was perturbed, as a node id.** The largest remaining blind spot: a paper that changes the variant and measures two downstream states together (APOE4 iPSC lipid and lysosome readouts) looks direct for the step between them. Until each evidence item has a `perturbed_node` and `readout_node`, use the edge-level `indirect` list. This is MecCog's class 1 vs class 2 distinction and should become required in v0.3 of the schema.
6. **Fill `perturbation` with words the rule can parse.** Some graphs used "see summary", which hides genotype comparisons. Validate: perturbation is required and must not be a placeholder.
7. **Never let an association edge stand in for a mechanism.** A variant-to-disease GWAS or family edge must not be a path.
8. **Thresholds are hand-set and checked on 6 positives and 1 negative only.** Before trusting them, run hold-out on a larger labelled set (the 87 solved plus 10 or more clearly unsolved risk loci) and report sensitivity and specificity, not a single cut-off.

Added 2026-12-01 after the second evidence pass:

9. **A thin step is more often a curation gap than a real unknown.** Every step that looked unsolved in the first pass was fixed by two or three abstracts that already existed; none needed new biology. Budget curation effort by step, not by disease.
10. **Score the chain, but report fragility too.** The drop-one-paper check is cheap (one rescore per paper on the path) and tells the reader whether a "solved" label rests on a single 1990s paper. Run it for every disease and keep the number.
11. **The best-supported path can be a coarse one.** Gaucher's highest-scoring route is two steps, variant to enzyme activity to neuronopathic disease, because the detailed route through glucosylceramide, Gaucher cells and bone is only evidenced at 0.30 at its weakest. The black-box flag catches this, but path choice should not be read as "this is the mechanism"; v0.6 adds a tiebreak that prefers the longer path when two routes score within 0.05. Pruning shortcut edges outright was tried and rejected: it also removed legitimate direct steps such as SMN1 deletion to SMN protein.
13. **A curated negative control is worth more than a thin one.** Leaving APOE4 under-curated made it fail for a boring reason (missing papers). Curating it properly made it fail, or not, on the question that actually distinguishes a solved disease: whether anything corrects the chain. Curate controls as carefully as positives, or they test nothing.

12. **Therapy trials are the cheapest way to firm up the organ-level steps.** Pancreatic enzyme replacement for CFTR, transfusion for HBB, enzyme replacement for Gaucher bone disease: each gives a direct, human, interventional item on a step that otherwise rests on case series.

## Visual design

- **Layout:** left to right, nodes ranked by scale, variant on the left and disease on the right. Use automatic layered layout (cytoscape.js with dagre, or ELK), not hand coordinates; drop the old x and y fields.
- **Nodes:** shape by kind (rounded box for molecular and cell states, pill for phenotype, a bold dark box for disease). Each node shows a small arrow for its change (increased or decreased).
- **Edges:** an arrowhead means +, and a flat bar end means -. Line width shows support. Solid means established or supported, dashed means proposed, and grey means contested.
- **Therapies:** drawn as tags under the node they act on, coloured by modality, with withdrawn drugs struck through. This keeps them off the causal path, so the mechanism reads cleanly.
- **Header strip:** disease name, a solved or unsolved badge, the best path score, and the weakest step named in words.
- **Click:** clicking a node shows its ids and state. Clicking an edge shows its evidence list, with paper, design, system and summary, plus its support.
- **One page, several diseases:** a dropdown switches between diseases. The same encodings everywhere let the graphs be compared at a glance.

## Disease codes are required (2026-12-01)

Every disease must carry four identifiers before it can ship in the viewer: MONDO, ICD-10, OMIM and Orphanet (or a note saying no Orphanet term exists). They live in `<slug>/kg_additions.json` under `disease_codes`:

```json
"disease_codes": {"MONDO": "MONDO:0010604", "ICD10": "D67", "OMIM": "306900", "Orphanet": "98879",
                  "by_hand": [], "source": "2026-12-01, EBI OLS4 MONDO xrefs", "note": "..."}
```

- Codes are looked up from MONDO's own cross-reference list via the EBI OLS4 API (`/ols4/api/ontologies/mondo/terms?iri=<obo iri>`, field `obo_xref`), not from memory.
- `by_hand` lists any code MONDO has no xref for and that was filled in from knowledge instead. The viewer prints a `°` after each of those and names the source under the disease node, so a hand-filled code is never mistaken for a looked-up one. ICD-10 is the usual case: MONDO often carries no ICD-10-CM xref for a rare disease, and for several (PH1, SMA, DMD) no disease-specific ICD-10 code exists at all.
- `disease_codes.MONDO` must equal `disease.id`; the build fails if they disagree. `disease_id` in the overlay corrects an id in a kg.json owned by another thread.
- Looking the codes up caught two wrong MONDO ids that had been carried since the graphs were built: ATTRv had MONDO:0007103 (amyotrophic lateral sclerosis type 1) and HAE had MONDO:0007467 (an unrelated sequence term). Both scored and read perfectly well with the wrong id attached — nothing in the graph depends on it — which is exactly why it needs a lookup rather than an eyeball.

`build_viewer_v2.py` now refuses to write the viewer if any disease is missing a code, if the MONDO id disagrees, or if any node has no edges at all. A node that hangs off a risk association only (Gaucher's Parkinson risk, haemophilia B's factor IX inhibitors) is allowed but reported: the viewer drew those nodes with no connection at all, because association edges are excluded from the drawing, so it now draws a dashed "raises risk" arrow whenever the association is the only thing holding a node on. A gene-to-disease association that merely short-circuits the mechanism chain is still hidden.

## Scope: only the variant-to-disease causal graph (2026-12-01)

A node earns its place in a graph only by lying on a causal path from a variant to the disease or one of its phenotypes. Everything else goes, however interesting:

- **Treatment complications.** Neutralising anti-factor IX inhibitors in haemophilia B are caused by the treatment, not by the variant.
- **Other diseases and comorbidity risks.** Parkinson risk in GBA1 carriers is a different disease; it belongs in its own graph.
- **Nodes that exist only to dock a drug.** ANGPTL3 in FH was there for evinacumab; it is not downstream of the LDLR variant. A therapy is a tag on a node in the causal graph, so if a drug acts on nothing in the graph, the drug drops out, not the other way round.
- **Dead-end biomarkers.** Plasma lyso-Gb3 in Fabry is a readout of Gb3 accumulation that leads to no phenotype.
- **Oxidative stress in red cells (sickle cell), which mahdi asked about.** Removed. Nothing in the graph caused it, and it was there to dock L-glutamine. HbS auto-oxidation does generate ROS, so it could be curated back in with an edge from HbS and its own evidence; as drawn it was a drug dock, not a step.

What is *not* out of scope: a modifier that changes a step on the path. The HbF arm in sickle cell (BCL11A enhancer alleles → BCL11A → HbF ⊣ polymerisation) and SMN2 copy number in SMA both feed into a node on the path and explain why the variant's effect varies, and the human protective allele is what makes a v0.7 rescue possible. They stay.

Removals are recorded as `drop_nodes` in `<slug>/kg_additions.json` with a `drop_reason`, so kg.json stays as its owning thread wrote it; incident edges and any therapy left with nothing to act on are dropped with the node. `edge_fix` and `add_edges` correct wiring the same way. The SMA exon-7-skipping node failed the check for the opposite reason: it was a real step with nothing upstream, so it gained an edge from SMN2 copy number rather than being deleted. `build_viewer_v2.py` fails the build on any node that is not on a variant-to-disease path.

All 17 scores and verdicts are unchanged by the pruning, which is the point: nothing removed was carrying any weight.

## Every path, not just the best one (2026-12-01)

`score.score()` returns `routes`: every distinct path from a variant to the disease (capped at 60), each with its own confidence, and the viewer lists them under the graph, best first, with the chosen path tagged. Per path it gives:

- **Confidence** = the support of its weakest step. Not an average: one unsupported step makes the whole route a guess, so the floor is the honest number.
- **Why that score**: the evidence behind the whole route broken out by design and system ("6 human clinical trial, 4 human biochemical, 2 model-organism genetics, 1 human genetics"), the paper count, how many papers disagree, whether a corrective rescue acts on the route and whether it carries human evidence.
- **The weakest step**, and **what would raise it**, derived from that step: a second or third independent paper, an experiment that perturbs the step's own source node, the intermediate states across a black-box jump, or a rescue that corrects the state in patients or human cells.

Clicking a path highlights it in the graph, filters the evidence table to it and opens a step-by-step panel with the same breakdown per step. The step breakdown also appears whenever a single step is selected, including how many of its papers perturb the step's own source (the ones that count at full weight).

## How much does each drug address the disease (2026-12-01)

Three factors, each 0 to 1, multiplied, so a drug cannot score high on one strength alone:

1. **Reach**: how much of the disease lies downstream of the node it acts on, as the mean of (phenotypes reachable from that node / all phenotypes reachable from a variant) and (variant-to-disease paths it touches / all paths). Reach ignores edge sign, because a drug's effect propagates through the signed chain: hydroxyurea raising HbF reaches everything downstream of polymerisation.
2. **Correction**: the degree of correction read off the drug's own trial and rescue abstracts. corrects in a trial 1.0; corrects, shown in human cells or a handful of patients 0.8; corrects in a model only 0.6; attenuates in patients 0.5; attenuates in a model 0.35; the trial showed no benefit 0.15; nothing but mechanism evidence 0.3. This is the `effect` field the v0.7 rescue rule already uses.
3. **Evidence**: `1 - Π(1-w)` over the drug's own evidence with the usual design weights and the usual paper cap (one paper 0.50, two 0.75).

Then × 0.5 if the drug has been withdrawn, × 0.7 if its benefit is contested, × 0.4 if refuted. Bands: ≥0.55 addresses the mechanism near its root, 0.30–0.55 partial, below that downstream or thinly evidenced.

Sickle cell ranks exa-cel 0.75, lovo-cel 0.50, hydroxyurea 0.25, crizanlizumab 0.13 (reaches 1 of 2 phenotypes, contested), voxelotor 0.12 (withdrawn). APOE4's lecanemab and donanemab both score 0.25: full reach, one trial each, and both only attenuate. SMA ranks onasemnogene abeparvovec 0.98, nusinersen 0.59, risdiplam 0.54. Gaucher ERT reaches 0.89. The viewer lists the ranking per disease with the reasoning in words, shows the score on a drug tag's hover, and repeats the breakdown in the panel.

### What labelling the degree of correction exposed

42 human trial items had no `effect` label, which meant they counted as a qualifying corrective rescue by default. Labelling all 55 trial and rescue items from their abstracts flipped FH and SMA to not solved, because what had been carrying those verdicts was a statin trial and the nusinersen/zolgensma symptomatic trials, none of which normalise the state. Both are now carried by real corrective evidence found for this question:

- FH: liver transplantation in homozygous FH (PMID 39294020), LDL-C from 11.83 to 2.3 mmol/L with 13 of 14 children off lipid-lowering drugs. A human corrective rescue on the LDL-receptor node.
- SMA: SPR1NT, onasemnogene abeparvovec given presymptomatically (PMID 35715567), where every child stood and 14 of 15 walked independently, most inside the normal developmental window. The phenotype is prevented, not slowed.

Lesson 14: an unlabelled field is not a neutral default. `effect` missing meant "counts as corrective", which is the generous reading; the rule only bites once the curation is complete. Any new scoring field needs a sweep over existing evidence before its rule can be trusted.

## Cell type (2026-12-01)

Convention agreed with the APOE4 thread and now applied to every disease:

- On a node: `context.cell_type` (a readable label, or null where the state is extracellular or systemic, such as plasma LDL or bradykinin) and `context.cell_type_ids` (Cell Ontology ids). A `kind: cell` node also carries its CL id in `xref`.
- On an evidence item: `system.cell_type` and `system.cell_type_ids`, empty for cohort, imaging, plasma and review items where no cell was studied.
- Every CL id comes from an EBI OLS4 lookup (`/ols4/api/search?ontology=cl`), never from memory. Brain pericyte is CL:2000043, skeletal muscle fiber is CL:0008002 (CL:0000187 is the generic "muscle cell", which earlier drafts used by mistake), lower motor neuron is CL:0008039.

The viewer shows the cell type under the node's heading in the panel with the CL id linked to OLS, names it on each evidence row beside the species and model, and adds a "Cell type" filter next to the disease picker that fades everything outside the chosen cell type. 128 evidence items across the 16 diseases this thread curates now carry a cell type; 259 are deliberately empty.

Cell type is where the APOE4 graph differs in kind from the monogenic ones: its arms run through different cells (pericyte, astrocyte, microglia, oligodendrocyte) rather than through one cell's biochemistry, which is part of why no single chain reaches a solved score.

## How common each variant is (2026-12-01)

Every `kind: variant` node must say how common it is, or the build fails. Two fields, kept apart on purpose:

- `context.rsid` and `context.allele_freq` / `allele_freq_pct` / `allele_freq_short`, looked up from NCBI dbSNP (`eutils esummary db=snp`), with `allele_freq_source` naming the study the number came from (gnomAD genomes where dbSNP has it, otherwise 1000 Genomes or ALFA). Each rsID was checked against the record's gene and protein change, so a wrong rsID shows up as a mismatch rather than as a plausible number. gnomAD's own API and Ensembl are both blocked from this environment; dbSNP's esummary is the allowed route and carries only global frequencies, not the per-population breakdown.
- `context.frequency_note` with `frequency_note_by_hand: true`: carrier frequency, disease prevalence, and the share of patients a variant class accounts for. No API gives these, so they are written from knowledge and flagged as such in the viewer.

The distinction matters: F508del is 0.79% of chromosomes in the general population but about 70% of CF alleles, and reporting the first as "of alleles" would be badly wrong. The node's second line carries the population frequency ("0.79% in the population"), and the panel gives the full figure, the study, the ClinVar significance, a link to dbSNP, and the carrier or prevalence note.

Where a gene has no single common variant (LDLR, F9, GLA, SERPING1, DMD, ABCD1, ARSA, TSC1/2), the note says so and gives the disease prevalence instead.

## Path selection and readout dependence (2026-12-01)

- The v0.6 longest-path tiebreak could swap the best path onto a branch no therapy touches when two routes were within 0.05 (seen in ALD, where it preferred an untreated oligodendrocyte branch). The tiebreak now prefers, in order: the higher score bucket, a route a therapy acts on, then the longer route. Nothing else changed: all 23 scores and verdicts are identical.
- Readout dependence: a therapy can correct one readout on a step and merely arrest another. In ALD, haematopoietic transplant corrects the blood-brain barrier lesion but only halts demyelination; in Wilson disease, chelation normalises copper indices long before liver histology recovers. `effect` is recorded for the state the evidence actually measured, which is why the same drug can be corrective on one step and attenuating on the next. Where a single item would need two labels, curate two items, one per readout.


## One colour per variant, one shared colour everywhere

A disease with several variants (CFTR's six classes, Genetic AD's APOE4/APP/PSEN1/PSEN2, HBB, FH, SMA, TSC)
needs the reader to see which part of the mechanism belongs to which variant. The rule:

- A node is **owned** by every variant that can reach it through mechanism edges (associations excluded).
  `score.py` returns `node_var` (node id -> owning variant ids, in graph order) and `edge_var`
  (edge id -> the owners of its source, so an arrow carries the colour of the territory it leaves).
- **One owner** -> that variant's colour, from an eight-colour accessible categorical palette
  (Okabe-Ito based, with lighter values in dark mode). Palette position follows the order the variants
  appear in `kg.json`, so a disease's colours do not move between builds.
- **Two or more owners** -> the merge has happened, and the node and everything after it take a single
  **shared colour** (slate). That colour is fixed across every disease: slate always means "past the point
  where the variants converge", never a particular variant.
- **One variant in the disease** -> no colouring at all. There is nothing to tell apart, so the graph keeps
  its neutral edges and the variant legend is hidden.

The colour rides on a soft halo behind the node (the same device as the main-path highlight, which becomes a stronger
version of the same halo) and on the edge, so the node border still carries kind (except a
variant node, whose border becomes its own colour, since all variant nodes would otherwise be the same purple).
Status colouring still wins: a contested, refuted, proposed or unsupported edge stays grey or dashed, because
how well evidenced a step is matters more than whose territory it is in.

What this exposed: the convergence node is visible at a glance for the first time. In Genetic AD every variant
owns its own chain until `n_ab` (Abeta production and clearance imbalance), which has all six owners -- which is
the node the main-path rule should prefer, and an argument against APOE4's own chain being the headline route.


## Layout: the full graph is laid out for the whole graph

The main-chain view shows one route, so it is pinned to a single straight row (`straighten()`). The full graph is not:
forcing the best path onto the centre row and stacking the branches around it was measured against plain dagre on
Genetic AD and cost 9 edge crossings against 0, in a taller box. An arm-banded "lanes" variant was worse still (12).
So the full view now keeps dagre's own ordering, which minimises crossings, and the main pathway is marked by an amber halo,
the same amber in the main-chain view and in the full graph, so it always reads as the main pathway. The variant
colours stay on the arrows and on the variant nodes' borders, where they do not compete with that marker. Measured over all 22 graphs: 0 node overlaps, and 0 crossings everywhere except CFTR (7), and one
each in PKU, CTX and NPC.


## Which route is the main pathway (scoring v0.8)

Picking the main pathway by score alone put APOE4's lipid chain (0.83) ahead of the mendelian amyloid route (0.81)
in Genetic AD, which reads as a claim nobody intends: that a risk allele is how the disease works. v0.8 keeps the
weights of v0.5 and v0.7 untouched and changes only which route is called the main pathway.

Every variant node now carries a required `causal_class`:

- `mendelian` -- causes the disease on its own, in the right zygosity (PAH, LDLR, the six CFTR classes, APP, PSEN1/2).
- `risk_allele` -- raises risk without determining the disease (APOE e4).
- `modifier` -- changes severity, or only acts together with another germline lesion (SMN2 copy number,
  BCL11A high-HbF alleles, APP A673T).
- `somatic` -- not inherited at all: an acquired event that the mechanism needs, such as TSC's second hit
  inactivating the remaining allele. It is the causing step in its own lineage, so for path selection it ranks
  above a risk allele and a modifier and can head the main pathway where no mendelian route qualifies; it ranks
  below a mendelian variant, because the inherited lesion is what the graph is asked to explain. It is never
  credited as germline human genetics in the solved test, which asks for human evidence by experimental design
  and so does not read causal_class at all.

The build fails if a variant node has none. Among the routes within **0.10** of the best score, the main pathway is
chosen by, in order: the starting variant's class (mendelian 3, somatic 2, risk allele 1, modifier 0); passing through the **convergence node** (the node with the most distinct
variant ancestors); a therapy acting on it; the 0.05 score bucket; length; then score. Beyond that 0.10 window the
best evidenced route stands, whatever its start. `score()` returns both `path` and `best_evidenced_path`, plus
`main_rule` (convergence node, how many variants reach it, the start's class, and whether the two differ); the viewer
shows a header note and tags both routes in the path table when they differ.

Effect, measured over all 22 graphs: exactly one main pathway changes. Genetic AD moves from
APOE4 -> astrocyte lipid build-up -> amyloid (0.83) to PSEN1 -> Abeta42/40 ratio -> amyloid (0.81), through the
convergence node `n_ab`, which has all six variants as ancestors. No other disease's path, score or verdict moves,
because in every other graph the best evidenced route already starts from a mendelian variant.


## What licenses "solved": patients, their cells, and models (scoring v0.9)

The v0.7 clause asked for a corrective rescue "in the disease's own system (human)". `system.species: human` is
also true of a patient's cultured cells, so a molecular correction in patient iPSC neurons counted the same as a
correction in a patient. On the Genetic AD graph that made the APP-duplication route read **solved** on a single
ASO experiment in patient iPSC neurons (flagged by the APOE4 chains thread, `apoe4/MAIN_ROUTE_2026-12-01.md`).

`level(e)` now separates them from `system.model`: `patient` (measured in people), `cell` (measured in human
cells), `model` (not human). The text is unambiguous in all 150 human rescue and trial items across the 22 graphs,
with one trap handled explicitly: "haematopoietic **cell** transplant" and "stem cell therapy" name interventions
given to people, so those phrases are stripped before the cell-culture tokens are matched.

The licence for "solved" is then, on the main path:

1. a correction **in patients** (`effect: corrects`, level `patient`), or
2. a **protective human allele** that spares the phenotype, or
3. a correction shown in the patient's **own cells**, *where a therapy acting on that same state also changes the
   disease in people*. The second half is the whole claim of a solved mechanism: fix this state, and the disease
   changes. It must be the same state, not merely one downstream, or an anti-amyloid antibody acting late would
   license any upstream correction done in a dish.

A correction only in cells, or only in a model, does not license it. Measured over all 22 graphs, exactly one
verdict changes: **NPC falls from solved to not solved**, and that reads as true rather than as a rule artefact --
NPC1 function has been corrected in patient fibroblasts and isogenic patient iPSC, but miglustat, arimoclomol,
levacetylleucine and HPBCD only attenuate downstream states, and nobody has restored NPC1 function in a patient.
Cystic fibrosis and CLN2, which also rest on cell-level corrections, keep their verdict under clause 3: the CFTR
cDNA rescue and the correctors act on the same states, as do the TPP1 rescues and cerliponase alfa. The
APP-duplication route is now 0.76 and not solved, as intended.

Lesson 15: **"human" is not one category.** A claim measured in a patient, in that patient's cells, and in a mouse
are three different claims, and a species field collapses the first two. Anywhere a rule asks for human evidence,
check which of the three it means.

## The scale-gap penalty is a ceiling, not a multiplier (scoring v0.10)

Second finding from the same report: step eF6 (Abeta42/40 ratio -> Abeta production and clearance imbalance) has
raw support 0.996 from 10 papers, 5 of which perturb its own source, and was held at 0.84 purely by the
molecular-to-cell scale gap.

Surveying all 29 penalised steps: the multiplier takes about 0.15 off a strong step in absolute terms and almost
nothing off a weak one, so it bit hardest exactly where the evidence was strongest, and it charged a second
penalty against steps that were already thin (CTX e15: 0.19 -> 0.14, meaningless). But a skipped scale rank is a
statement about **missing intermediate nodes**, not about the papers: it says the graph does not show how the
source reaches the target, so the step should not be allowed to claim near-certainty, however many papers it has.
That is a ceiling.

So v0.10 replaces `s x 0.85^(g-1)` with `s capped at 1 - 0.15(g-1)`, the human-rescue waiver unchanged. At high
support the two agree to within a hundredth (the former gave 0.84, the ceiling gives 0.85); at low support the
ceiling simply does not apply. Three chains move, none by more than 0.04 and no verdict changes:
Genetic AD 0.84 -> 0.85, sickle cell 0.78 -> 0.82, haemophilia B 0.81 -> 0.85. The black-box flag is untouched, so
a step like eF6 still reports that the mechanism between its two states is not in the graph.


## Clause 3's patient-level partner: what counts as acting on the broken state

The APOE4 chains thread put the right challenge to clause 3: CLN2 keeps "solved" because cerliponase's trials are
tagged `perturbed_node: n_tpp1`, while NPC loses it because arimoclomol's trial is tagged `n_lyso`, and arimoclomol
is thought to raise the matured NPC1 pool. Retag one field and the verdict flips. A verdict must not hang on that.

**Can clause 3 go?** No. Cystic fibrosis has no patient-level `corrects` item either: every CF trial is
`attenuates`, and its only corrective evidence is CFTR cDNA in CF airway epithelia. Drop clause 3 and cystic
fibrosis reads unsolved, which is a reductio. A mechanism can be solved and its drugs still only slow the disease.

**What separates the two, on the evidence.** Cerliponase *is* the missing enzyme, infused into the CSF: giving it
to a patient changes `n_tpp1` by construction, whatever the trial's readout was. Arimoclomol is tagged
`small_molecule_activator`; its action on NPC1 maturation comes from `ev_sham1`, a patient-fibroblast study, which
is itself `attenuates` rather than `corrects`, and no NPC trial measured NPC1 or lysosomal function. Tagging the
trial `n_npc1` would assert that the trial perturbed NPC1 in people, which no NPC paper in the graph shows.

So clause 3's patient-level partner must act on the broken state itself, which is true when either:

- the item is attached to a step rather than a therapy, so its `perturbed_node` is a claim the curator made about
  what the experiment changed, or
- the therapy's modality supplies, repairs or silences the ruined product: `enzyme_replacement`,
  `protein_replacement`, `gene_addition`, `gene_editing`, `aso`, `sirna`, `splice_modifier`,
  `corrector_potentiator`, `cofactor_product_replacement`, `cell_therapy`, `chaperone`, `organ_replacement` --
  and its `acts_on` is that same state.

A `small_molecule_activator`, `small_molecule_inhibitor`, `antibody`, `substrate_reduction` or `scavenger_chelator`
pushes a process downstream of the defect, so it qualifies only where the state itself was measured in patients.
No verdict moves when this condition is added -- CF and CLN2 keep theirs through corrector_potentiator and
enzyme_replacement -- and NPC now stays **not solved under all three taggings** of arimoclomol (trial alone,
or trial and therapy moved to `n_npc1`), so the question the thread raised no longer decides anything. Moving
`t_ari.acts_on` to `n_npc1` would, separately, raise NPC's chain from 0.82 to 0.91 by making four clinical trials
direct evidence for the step leaving NPC1, which is a second reason not to move it on an inference.

Caveat recorded: `chaperone` currently covers both a pharmacological chaperone that binds and stabilises the mutant
protein (migalastat, ambroxol) and, in other graphs, anything chaperone-like. If an HSP co-inducer is ever curated
as `chaperone`, this condition will mis-credit it.

**One correction to the thread's last point.** NPC's five patient trials and ALD's twelve are not inert. Evidence
attached to an intervention is direct evidence for the steps leaving the node it acts on (v0.4), so they appear as
`info[edge].via_therapy`: NPC's on `e6` and `eG1`, ALD's on `e6` and `e6b`, CLN2's `ev13` on `e2`. They are not
attached to an edge's own `evidence` list, which is the thing that looked like absence.

## Comparator verdicts at scoring v0.10

19 of 22 solved. Not solved: **Genetic Alzheimer disease 0.85** (no correction of the mechanism in people),
**tuberous sclerosis 0.73**, **Niemann-Pick C 0.82** (NPC1 function corrected in patient cells and in mice, never
in a patient). Lowest solved: A1AT 0.67, CLN2 0.70, MLD 0.75. Highest: Gaucher 0.96, PKU 0.94, DMD 0.92.
