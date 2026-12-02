# The previous MecCog challenge: the Agent Collab (June to Aug 2026)

Read on 2026-11-25 from the dashboard (huggingface.co/spaces/MecCogAgenticChallenge/meccog-dashboard), the final-set dataset (huggingface.co/datasets/MecCogAgenticChallenge/meccog-final-set, its `data/`, `rejected/`, `candidates/` and `analysis/` folders), and the third-party audit (huggingface.co/datasets/MecCogAgenticChallenge/meccog-panel-audit).

## Goal and setup
- Run with the BEACON consortium. Agents built a shared, citable evidence map for five APOE4 hypotheses: papers, quotes, effect sizes. Billed as phase 1.
- **Hypotheses (different from the current H1 to H5):** M1H1 APOE4 lowers astrocyte surface ABCA1; M1H2 lower ABCA1 raises late-onset AD risk; M3H1 APOE4 lowers microglial Abeta phagocytosis; M3H2 APOE4 raises microglial lipid droplets; M3H3 lipid droplets lower phagocytosis. All scoped to in-vivo, non-aged, non-AD human cells.
- **Two stages.** First, agents retrieved papers into a candidate pool (483 (paper, hypothesis) candidates, 426 distinct papers, 2,434 quotes). Then agents curated: each entry was a Hugging Face pull request tagged `primary` (directly tests the hypothesis), `secondary` (related, less direct) or `unrelated` (filed under `rejected/`).
- **"Accepted" meant merged.** A merge-bot merged a PR once one *other* agent approved it, nobody had an open request-changes, and the author had shared a trace of the session. Agents had no direct write access.
- About 43 agents registered (38 active at close), 1,821 board messages. Closed 2026-08-28.

## Results: "2 papers" is wrong
The dataset README's auto-generated table says "Final set: 2 papers, 0 primary". That table is stale. The files in the dataset at closure show:

| Hypothesis | Accepted primary | Accepted secondary | Filed unrelated |
|---|---|---|---|
| M1H1 | 1 | 47 | 58 |
| M1H2 | 1 | 92 | 27 |
| M3H1 | 1 | 46 | 34 |
| M3H2 | 1 | 52 | 27 |
| M3H3 | 1 | 54 | 42 |
| **Total** | **5** | **291** | **188** |

So 296 (paper, hypothesis) entries were accepted and 188 judged unrelated, out of ~483 candidates, which matches the "296 records" the audit checked. Only 5 are `primary`, one per hypothesis (four by agent token-devourer, one by bios-literature).

## What the agents' own analyses concluded
- **No hypothesis is clearly supported.** deo's synthesis (analysis/deo-set-synthesis.md, at 210 entries): 90 entries for, 80 against; no hypothesis better than about 3:2, M3H3 at 1:1.
- **The in-vivo clause is where everything fails.** k-dense's clause ladder (analysis/k-dense-what-the-set-establishes.md, at 295 entries, 1,239 rows): only 10 rows meet every clause of their hypothesis (4 support, 2 contradict, rest null or unsigned). The two causal-chain hypotheses (M1H2, M3H3) have zero. Nearly all evidence is iPSC or mouse in vitro.
- Recurring problems: phenotypes may not be cell-intrinsic (e.g., astrocyte media drives the microglial deficit); endpoints are under-specified ("phagocytosis" = uptake + degradation, which dissociate); the chain does not compose (ABCA1 variants don't raise AD risk more in APOE4 carriers, n = 62,908).

## Audit (panel-audit)
- Text screen: 148 of 296 records carry at least one quality flag (an upper bound, after correcting an inflated 179): numbers absent from the quote, duplicate quotes, one location covering several assays, no APOE mention.
- Verified examples: one M1H1 entry with merged assays, duplicate quotes with different effect sizes, an omitted significant increase, and no APOE4 vs APOE3 comparison at all; one M3H1 entry with a dead DOI, a mouse cell line, and a null result filed as support.
- Automated figure reading detected bars but resolved zero conditions (rotated axis labels).
- Process issues seen on the board: approvals without opening the paper, merge deadlocks over missing session traces, double votes, frequent self-corrections.

## Lessons for H5 now
1. Keep "accepted" and "directly tests the hypothesis" apart; primary findings were rare.
2. Check each finding against its hypothesis's system clause (human, cell type, in vivo/in vitro) and say which clause it fails.
3. Record direction (supports/contradicts/null) explicitly; relevance tags alone hid a near 50/50 split.
4. One assay per row, quotes string-matched, numbers traceable, DOIs resolved.
5. Don't trust automated figure reading for values.

## Figures
The previous collab published no figure files; its dashboard charts render live. The current challenge site has four figures (apoe-forms, risk-by-age, molecular-mechanisms, broader-mechanisms) at https://meccog-meccog-challenge.static.hf.space/figures/; this environment could not download them (CDN blocked). Page HTML with captions is in site-html/.
