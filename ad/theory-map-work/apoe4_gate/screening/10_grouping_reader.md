# Grouping reader

Purpose: find out how the relevant papers group themselves, without assuming the routes used on the map. The reader is not told which route a paper was given.

Input: relevant research papers (pmid, title, system, abstract). Read every abstract in full. Judge only from the title and abstract; do not use outside knowledge of the paper.

For each paper answer four questions.

## 1. `apoe_variable`: what about apoE does the paper vary or compare? One value.

- `Isoform`: apoE4 against apoE3 or apoE2 (protein, allele, knock-in, carriers).
- `Amount`: apoE raised, lowered, removed, or its level measured against amyloid, whatever the variant.
- `Lipidation`: how much lipid apoE carries (ABCA1, LXR or RXR agonists acting through apoE lipidation, lipid-free against lipidated apoE).
- `Structure or fragment`: a domain, fragment, mutation, structure corrector, or apoE's own aggregation.
- `Rare variant`: Christchurch, Jacksonville or another rare APOE variant.
- `Cell source`: which cell or organ makes the apoE (astrocyte, microglia, neuron, liver, plasma).
- `Blocking the apoE–Aβ contact`: an antibody, peptide or drug aimed at apoE or at its contact with Aβ.
- `Presence only`: apoE is found in or with amyloid, nothing about apoE is varied.
- `Other`: say what in `mechanism`.

If two apply, give the one the main result depends on.

## 2. `abeta_step`: which step in the life of Aβ does the paper actually measure? One value: the step its main result is about.

- `Production`: APP level, trafficking or cleavage, Aβ secretion by cells.
- `Binding`: apoE–Aβ complex formation or affinity itself.
- `Aggregation in solution`: oligomer or fibril formation measured in the test tube or cell medium.
- `Deposition in tissue`: plaque load, plaque type or density, seeding, onset of deposits, apoE in deposits, amyloid on scans or in brain tissue.
- `Uptake and breakdown by cells`: Aβ taken up or degraded by microglia, astrocytes, neurons or other cells; lysosomes; autophagy.
- `Breakdown by enzymes`: neprilysin, IDE, MMPs or other proteases acting on Aβ.
- `Receptor transport`: uptake or export of Aβ shown to go through a named receptor (LRP1, LDLR, VLDLR, HSPG, TREM2 as a receptor).
- `Clearance from brain`: Aβ half-life in interstitial fluid, export across the blood-brain barrier, drainage along vessels, clearance to blood or liver, with no receptor or cell named.
- `Vessel-wall amyloid`: CAA, amyloid in vessel walls, vessel cells.
- `Aβ level only`: soluble Aβ in brain, CSF or blood is measured, with no step tested.
- `Toxicity or downstream`: the measured outcome is damage caused by Aβ (neurons, synapses, tau, inflammation), not the amount of amyloid.
- `Other`: say what in `mechanism`.

## 3. `other_steps`: a list of any further values from question 2 that the paper also measures. Empty list if none.

## 4. `mechanism`: at most 12 words, in your own plain words, naming the specific mechanism the paper tests or proposes, as concretely as the abstract allows. Name the molecule, cell or process. Examples of the form wanted: "astrocyte LRP1 takes up apoE–Aβ complexes"; "apoE4 seeds fibrils faster in thioflavin assay"; "apoE4 raises APP transcription through a MAP-kinase signal". Write "none stated" if the abstract gives no mechanism.

Output: a JSON list in input order, one object per paper, with keys `pmid`, `apoe_variable`, `abeta_step`, `other_steps`, `mechanism`. Use the values exactly as written above. Every input paper must appear once.
