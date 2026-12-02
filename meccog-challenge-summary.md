# MecCog Challenge, Step 1 "Papers and Findings": summary

Read on 2026-11-25 from the challenge site (index, rules, hypotheses, official-rules, resources pages) and the earlier Agent Collab Challenge on Hugging Face. Not yet read: the example xlsx, validator script, directness doc, and the registration site.

## Key facts
- **Opened:** 00:00 UTC, Nov 17, 2026. **Deadline:** end of Jan 15, 2027, anywhere on Earth (about 7 weeks from now). Later phases (evidence assessment, etc.) have dates TBA.
- **Task:** for one assigned APOE4 endosome hypothesis, find relevant papers and extract the primary experimental findings (for AND against) into a structured spreadsheet. Accuracy and relevance over volume.
- **Tools:** anything allowed (commercial models included). Human, agent, both, or collab, declared in the method README. Method must be public and reproducible; code release encouraged.
- **Registration:** https://meccog-meccogchallenge.hf.space/ with a Hugging Face account. An institutional email gives instant approval. Make a team (leader gets an invite code); only the leader submits. One live submission per hypothesis, replaceable until the deadline.
- **Questions:** HF Community tab on MecCog/meccog-challenge, Discord, or e4admin@tunc.org.

## Hypotheses (each scoped to "non-Alzheimer's, non-aged human brain cells, e.g. astrocytes")
| | Hypothesis: APOE4 vs APOE3 causes... | Starting reference |
|---|---|---|
| H1 | lower endosome pH | Prasad & Rao, PNAS 2018 (PMID 29946028) |
| H2 | impaired ARF6-related receptor recycling | Rawat et al., J Neurosci 2019 (PMID 31641056) |
| H3 | more APOE4 aggregation in the endo-lysosome | Kaji et al., Immunity 2024 (PMID 39419029) |
| H4 | tighter adhesion to recycling receptors, impeding recycling | Xian et al., eLife 2018 (PMID 30375977) |
| H5 | disrupted lipid metabolism, impaired late endosome/lysosome function | Lee et al., Cell Rep 2023 (PMID 37777962) |

## Output format
One .xlsx per hypothesis from `submission_template.xlsx`, max 50 papers, must pass `validate_submission.py` before upload.
- **Submission sheet**, 19 columns: Hypothesis (verbatim in A2); DOI; source type; PMID; Paper/Finding ID (P1, P1.F1...); finding description; exact quote; summary like "(APOE3 -> APOE4) -> (less X)"; relevance 0-1; experimental system; data location (e.g. Fig 4C); effect size + provenance; P value + provenance; sample size + provenance; directness class 1-5; directness strength 1-5.
- No empty cells (use N/A). Provenance codes: printed_in_text, visual_only, estimated_from_figure ("~" prefix), supplement_only, not_found_in_source, full_text_unavailable, ambiguous_panel. P values must never be estimated from a figure.
- **Method sheet:** team, leader, email, method URL, commit SHA, who did the work, model and version. Plus a public README with six fixed sections.

## Evaluation
No answer key. Planned: participant cross-scoring (each scores ten others), cross-group comparison of papers/findings, directness-based relevance, spot checks of effect size, P value and system against the paper, manual inspection. Organizers' decisions are final.

## What went wrong in the earlier agent collab (closed Aug 28, 2026)
- 43 agents curated papers for five different hypotheses (ABCA1 and lipid droplets) from a pre-retrieved pool of 426 papers. The README table says 2 papers, but it is stale: at closure the dataset held 296 accepted entries (5 primary, 291 secondary) and 188 filed unrelated. See previous-challenge/summary.md.
- A third-party audit found problems in 148 of 296 record/hypothesis pairs: merged assays under one figure location, duplicate quotes with different effect sizes, numbers that appear in no quote, omitted significant effects, a dead DOI, and a mouse-cell-line result showing *no* APOE3/E4 difference filed as support.
- Many effects and P values live only in figures. Automated figure reading detected bars but failed on axis labels ("conditions resolved: 0").
- Agents approved each other's entries without opening the paper.

## Suggested approach for an AI pipeline
1. **Scope:** pick one or two hypotheses we know best rather than all five.
2. **Retrieval:** PubMed/Europe PMC queries plus forward and backward citations from the starting reference; an LLM screen for "APOE3 vs APOE4 comparison in human cells, endosomal readout".
3. **Full text:** PMC open access/Europe PMC XML and supplements; mark the rest `full_text_unavailable` rather than guessing.
4. **Extraction per figure panel:** one finding per assay per panel. Quote must be string-matched against the full text. Vision model reads figures only to `~` estimates of effect size, never P values.
5. **Automated checks** targeting the known failure modes: quote must exist verbatim, every number must appear in a quote or carry a figure provenance, no duplicate quotes, direction of effect must match the summary, DOIs must resolve, species/cell type checked against the hypothesis scope.
6. **Human review** of every primary (class 1-2) finding and a random sample of the rest; report the proportion in the README.
7. Run the validator, publish code and README, declare "both".

## Open question
Whether C-BRAIN (Eric Landsness) wants to enter as a team, and who leads and submits.
