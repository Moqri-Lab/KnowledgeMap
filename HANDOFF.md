# Handoff: APOE4 / MecCog mechanism work

Last updated 2026-12-02. This repository is a snapshot of the shared project folder `meccog/`.
It is how a new person, or Claude Code running locally, picks up the work.

> **Public copy.** This is the public snapshot of the project. Cached full-text passages, publisher supplements and
> figure crops (`h5_work/sources/`, `h5_work/supplements/`, `h5_work/check_figs/`) and the scraped challenge site are
> left out for copyright reasons; paths below that point at them refer to the private working copy.

## Two workstreams

| Folder | What it is | Status |
| --- | --- | --- |
| `h5_work/` | MecCog challenge Step 1 for hypothesis **H5**: *in human brain cells, APOE4 disrupts lipid metabolism, which impairs late endosome/lysosome function*. Papers, findings and a validated submission workbook. | Workbook valid. Human check partly done. Not submitted. |
| `ad/` | A causal **map of all leading Alzheimer disease mechanisms**: 8 arms (amyloid, tau, APOE/lipid, synapse, endolysosome, microglia, sleep/clearance/vascular, metabolism/infection/ageing), anchored on Knopman et al. 2021 *Nat Rev Dis Primers*. Curation only, with no scores. See `ad/README.md`. | Draft v1, 2026-12-02. All quotes verified. Private viewer: https://claude.ai/artifact/9VJ9NtR811Wn7gmft82qCR |
| `kg_prototype/` | A general **gene → molecular state → cell process → phenotype → disease** mechanism graph. It covers 22 diseases solved with a drug, plus genetic Alzheimer disease as the unsolved control, and comes with a scorer and a viewer. | Prototype. Scoring rule v0.10. |

Other folders: `pipeline/` (Europe PMC retrieval, finding verification, workbook builder),
`viz/` (the earlier H5 evidence graph pages), `solved_diseases/solved_with_drug.xlsx` (87 inherited diseases
solved with a drug: 50 where the drug fixes the gene or protein, 37 where it acts on the pathway), `lit/`, `previous-challenge/`, `meccog-challenge-summary.md`.

## 1. H5 submission (`h5_work/`)

- **Seed paper:** Lee et al. 2023 *Cell Reports*, PMID 37777962 (paper P1). The scope is H5 only, so leave out OXPHOS and glycolysis.
- **Source of truth:** `findings.json`, built from `findings_src/p1.py … p13.py`. There are 13 papers and 79 findings, 15 of them contradicting. Full-text passages are cached in `sources/<PMID>.txt`.
- **Build and validate:**
  `python3 pipeline/build_submission.py h5_work/findings.json h5_work/method.json h5_work/h5_submission.xlsx`,
  then `python3 h5_work/official/validate_submission.py h5_work/h5_submission.xlsx`. The last run said SUBMISSION VALID.
- **Method sheet** points at the *public* repo `moqri/meccog-apoe4-h5` and a commit SHA held in `method.json`.
  After any new commit there, update the SHA and rebuild.
- **Rules learned:** keep every contradicting finding. Never estimate a P value from a figure. If a figure shows
  only stars, use the inequality from the paper's own legend. N/A needs an absent-provenance code. A lipid-only
  readout is directness class 3.
- **Panel maps:** `P1_Lee2023_panel_map.xlsx` (105 panels) and `H5_panel_maps_P2-P13.xlsx` (about 1,063 panels).
  Lee 2023 has known legend mismatches, such as Fig 6D cited but absent and the S6G/H labels swapped. These are recorded in `README.md`.
- **Still open:**
  - The human check is in `human_check.xlsx` (verdict columns M–O). Refresh it from `findings.json` before reading values out of it.
  - `panel_audit_proposals.xlsx` holds 120 proposed corrections (12 high priority). None are applied yet. They wait on Mahdi's verdicts.
  - A queued idea: split "Stalled lipophagy and mitophagy" into "Stalled mitophagy" (P1.F12) and "Stalled lipophagy" (P7.F2, P7.F3). Reassess it once Mahdi's other validation analyses are done.
  - Registering and submitting stay with Mahdi. Never submit or email externally.

## 2. Mechanism knowledge graph (`kg_prototype/`)

- **Schema:** `SCHEMA.md` (v0.2 format, with every later rule appended in date order). Each disease has a folder
  `<slug>/` holding `kg.json` (the base graph) and `kg_additions.json` (an overlay merged by `score.load()`: extra
  evidence, relabels, codes, `causal_class`, `perturbed`, `effect`, frequencies, …).
- **Diseases (22 plus the control):** a1at, ald, attr, cftr, cln2, ctx, dmd, fabry, fh, gaucher, hae, hbb, hemb,
  mld, npc, ph1, pku, pompe, sma, tsc, wilson, and `apoe4` = **Genetic Alzheimer disease (APOE4, APP, PSEN1/2)**.
  The `apoe4` slug was kept on purpose.
- **Scorer:** `python3 score.py`. Its printed table still shows only the rules up to v0.5. The v0.10 verdicts come from `score(kg, 'v10')`.
- **Viewer:** `python3 build_viewer_v2.py` → `viewer_v2.html`, published privately at
  https://claude.ai/artifact/A5TS1XThW5RmN7ozXBDg8f. Republish to the same URL after a rebuild.

### Curation rules (Mahdi)

1. **Scope:** a graph shows only how a variant causes the disease, as causal paths from variant to disease or phenotype.
   Leave out treatment complications, risks of other diseases, and nodes that exist only for a drug. Never draw a direct variant → disease association arrow.
2. **Evidence:** from the title or abstract only, with one verbatim quote per paper checked against Europe PMC or PubMed.
   No figure or panel parsing for now. The MecCog format is not required here.
3. Disease codes (MONDO, ICD-10, OMIM, Orphanet) come from MONDO xrefs through EBI OLS4. Never fill them from memory. Codes added by hand go in `by_hand`.
   Cell types are Cell Ontology IDs, also looked up through OLS4.
4. Every variant node has a `causal_class`: mendelian, somatic, risk_allele or modifier. A risk allele must never be shown as how the disease works.
5. Iterate fast and publish early drafts privately.

### Scoring v0.10 in brief (full text in SCHEMA.md)

- Each step's support comes from evidence design weights. One paper caps a step at 0.50 and two papers at 0.75.
- A skipped scale rank caps support at 1 − 0.15 per extra rank. It is a ceiling, not a multiplier.
- **Main path:** among routes within 0.10 of the best score, prefer the variant's causal class, then the convergence node, then a therapy, then length.
- **"Solved"** needs one of: a correction in patients; a protective human allele; or a correction in cells plus a
  therapy acting on that same state that changes the disease in people. That therapy must supply, repair or silence the broken product.
  A rescue that only *attenuates* never counts.
- **Verdicts:** 19 of 22 solved. Not solved: **Genetic AD 0.85**, which has no correction of the mechanism in people and is the negative control.
  Tuberous sclerosis 0.73 is not solved either, nor is Niemann-Pick C 0.82, where NPC1 function was corrected only in patient cells and mice. The highest scores are Gaucher 0.96 and PKU 0.94.

### Genetic AD findings so far

- The main path is PSEN1 → Aβ42/40 → Aβ imbalance → neurodegeneration → AD. Arms are tagged `chain` = core, tau, bbb, myelin or fad.
  Per-variant scores come from dropping the other variant nodes. Reports: `apoe4/MAIN_ROUTE_2026-12-01.md` and `apoe4/CHAINS_2026-12-01.md`.
- H5's own lipid → endolysosome step sits at **0.53** (two papers, `proposed`).
- `AD_SIMILAR_2026-12-01.md`: the five solved diseases closest to AD (NPC, CTX, ALD, MLD, CLN2) each have a *human* experiment that corrects the disease node.
  Genetic AD has none, and that is the gap H5 would need to fill.

## Open next steps

1. **Fix the scorer before scaling to all 87 diseases:**
   - A therapy currently counts as direct evidence for every step leaving its node, so `perturbed_node` needs a readout partner.
   - The weakest step is usually the last one before the phenotype.
   - There is no two-hit (AND) logic for somatic second hits.
   - Abstract-only curation loses the numbers that separate *corrects* from *attenuates*.
   - In ALD, a path-selection artefact shows up when a single paper is dropped.
2. **Scale curation:** one agent per disease, each in its own scratch folder. Budget about 5 to 15 minutes per disease plus an independent quote check.
3. **Transfer from solved to unsolved:** use the solved chains as motifs that propose missing links in APOE4/AD (design doc and invention-disclosure draft are Claude Docs in the project).
4. **Patent:** file the MGB provisional before the 2027-01-15 MecCog submission, which must not describe the scoring, transfer or modality-prediction steps.
5. **H5:** apply the human-check verdicts and audit proposals, revalidate, push to `moqri/meccog-apoe4-h5`, and update the SHA.

## Working notes

- Network: Europe PMC, PubMed eutils, ChEMBL, OLS4 and Crossref are reachable from the project's cloud environment.
  Hugging Face, Open Targets, OMIM and FDA are not.
- Build large files with short scripts. Very large single writes have stalled in past sessions.
- This repository does not sync automatically. Push a new snapshot of `meccog/` when you want a checkpoint.
