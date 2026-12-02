# AD mechanism map: arm curation spec

Goal: one arm of a mechanistic knowledge map of Alzheimer disease (AD). Each arm is a set of causal
chains from an upstream cause (a variant OR a non-genetic driver such as ageing, sleep loss, vascular
risk, infection, insulin resistance) through molecular / organelle / cell / tissue states to the
shared hub nodes below, ending at cognitive decline and AD.

## Hard rules
1. Nodes are biological STATES ("what changed"), e.g. "Microglial phagocytosis of Abeta, decreased".
   Edge meaning: a change in source causes a change in target. sign "+" (same direction) or "-".
2. Causal paths only. Never draw a direct cause -> AD (or cause -> cognitive decline) association arrow.
   Every node you add must lie on a path from an upstream cause to h_cog / h_ad (possibly via hubs).
3. Evidence: title or ABSTRACT only. Each evidence item = one paper with one VERBATIM sentence (or
   contiguous fragment >= 12 words) copied from the title or abstract. You MUST fetch the abstract
   from Europe PMC and check the quote is an exact substring before including it:
     curl -s "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:<PMID>%20AND%20SRC:MED&resultType=core&format=json"
   -> resultList.result[0].abstractText / title. (Strip HTML tags like <i>, <sup> when comparing.)
   Never invent PMIDs or quotes. If you cannot verify, drop the item.
4. Prefer evidence that PERTURBS the source and reads out the target: human genetics, randomized trials,
   Mendelian randomization, isogenic iPSC, knock-in/knockout mice, pharmacological rescue. Also include
   key human observational/biomarker/post-mortem studies, labelled as such. Include contradicting papers
   (agrees: false) where a step is contested (e.g. failed trials). Aim 2-4 papers per edge, 15-30
   evidence items total for the arm. Landmark + recent (2015-2026) papers.
5. Variant nodes need causal_class (mendelian | risk_allele | modifier | somatic) and
   context.frequency_note (e.g. "gnomAD ~0.2% in Europeans" only if you looked it up; otherwise say "not looked up").
   Non-genetic upstream causes use kind "exposure".
6. Therapies (approved or tested in trials) go in "interventions" with acts_on a node id, sign, status
   (approved | phase3_failed | phase3_positive | phase2 | experimental) and evidence ids.
7. Cell types: give Cell Ontology IDs you are confident of (CL:0000540 neuron, CL:0000127 astrocyte,
   CL:0000129 microglial cell, CL:0000128 oligodendrocyte, CL:0000669 pericyte, CL:0000115 endothelial cell);
   otherwise leave cell_type_ids empty.

## Shared hub nodes (use these ids as edge endpoints; do NOT redefine them)
- h_ab    Amyloid-beta aggregation and plaque deposition (tissue)
- h_abo   Soluble Abeta oligomers, increased (molecular)
- h_tau   Tau hyperphosphorylation, aggregation and spread (molecular/cell)
- h_infl  Microglial and astrocyte activation, chronic neuroinflammation (cell)
- h_lys   Endolysosomal and autophagy dysfunction (organelle)
- h_lip   Brain cholesterol and lipid dysregulation (organelle)
- h_bbb   Blood-brain barrier breakdown and cerebrovascular dysfunction (tissue)
- h_mito  Mitochondrial dysfunction and brain glucose hypometabolism (organelle)
- h_syn   Synaptic dysfunction and synapse loss (cell)
- h_neur  Neuronal loss and brain atrophy (tissue)
- h_cog   Cognitive decline / dementia (phenotype)
- h_ad    Alzheimer disease (disease)
Standard tail: h_syn -> h_neur -> h_cog -> h_ad already exists; h_neur -> h_cog and h_cog -> h_ad exist.
You may add edges INTO/OUT OF hubs, with evidence.

## Output: write ONE JSON file (path given in your task) with exactly:
{
 "arm": "<arm key>", "label": "<human label>", "summary": "<3-5 sentences: the hypothesis, strongest human evidence, main open gap>",
 "nodes": [ {"id":"<prefix>_x","kind":"variant|exposure|molecular|protein|process|organelle|cell|tissue|phenotype",
             "label":"...", "scale":"dna|molecular|protein|organelle|cell|tissue|organism",
             "state":{"property":"...","change":"increased|decreased|altered"},
             "context":{"cell_type":"...","cell_type_ids":[], "frequency_note":"(variants only)"},
             "causal_class":"(variants only)"} ],
 "edges": [ {"id":"<prefix>_e1","source":"...","target":"...","sign":"+|-","relation":"causes",
             "status":"established|supported|proposed|contested","evidence":["<prefix>_ev1"],
             "note":"one line"} ],
 "interventions": [ {"id":"<prefix>_t1","label":"...","modality":"small_molecule|antibody|gene_therapy|vaccine|lifestyle|device|antisense",
             "acts_on":"<node id>","sign":"-|+","status":"...","note":"what happened","evidence":["..."]} ],
 "evidence": [ {"id":"<prefix>_ev1","pmid":"...","cite":"FirstAuthor Year, Journal","year":"YYYY",
             "design":"human_genetics|mendelian_randomization|clinical_trial|human_observational|human_postmortem|human_biomarker|cell_genetic|model_genetic|pharmacological|rescue|biochemical",
             "perturbation":"...","system":{"species":"human|mouse|...","model":"...","cell_type":"...","cell_type_ids":[]},
             "readout":"...","agrees":true,"summary":"one line","source_text":"abstract|title",
             "quote":"<verbatim>","quote_verified":true} ]
}
Use only your arm prefix for new ids. Keep labels short (<= 70 chars). Validate the JSON with python3 -m json.tool before finishing.
Final reply: 5 lines max — counts of nodes/edges/evidence, any quotes you dropped, the weakest step.

## Anchor review
The map is anchored on Knopman DS, Amieva H, Petersen RC, Chetelat G, Holtzman DM, et al. "Alzheimer disease",
Nat Rev Dis Primers 2021 (PMID 33986301). Its Risk factors + Mechanisms/pathophysiology + Pharmacological sections were
extracted to anchor_review_sections.txt (not included in the public copy); citations appear as [PMID]. START from the review: read the lines
named in your task, turn each mechanistic claim into nodes/edges, and use the review's cited PMIDs as first-choice
evidence (still quote only from each cited paper's own title/abstract, verified). Then add newer primary papers
(2021-2026, e.g. trials, human genetics, isogenic iPSC) where the review is dated or thin.
Extra fields:
- every node and edge: "review_section": "<section title from the review>" or "beyond_review"
- every evidence item: "cited_by_review": true|false
