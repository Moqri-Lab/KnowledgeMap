# APOE4 and amyloid: evidence gate and screen

> **25 December 2026:** `gate.py`, this gene's own gate script, has been deleted, and so have the helper scripts the shared builder replaced (`merge_calls.py`, and `build_data.py` for SORL1 and TREM2). The list is made by `../gate/rules.py` (see the last section). Where this file mentions those scripts it describes how the earlier list was made; the scripts themselves are in the history of the public repository.

This folder builds, from nothing but PubMed and OpenAlex, the list of papers that bear on one question: **why do APOE4 carriers have more amyloid-β in the brain?** It then records how each paper was screened.

Result of the run on 18 December 2026: **845 papers**, of which 162 are direct evidence, 265 partly relevant, 305 not relevant, and 113 reviews (20 central, 38 partial, 55 not relevant as theory statements).

## The map as it stands (25 December 2026)

The page in `map/` is the same, byte for byte, as the public page at https://moqri-lab.org/KnowledgeMap/ad/apoe4-amyloid-theory-map/ and covers ten genes in eleven rows, each with a tau column: PSEN1 (1996 to 2020), PSEN2, SORL1, ABCA7, BIN1, CD33, APP (to 2020, shown as two rows: mutations outside and inside the Aβ sequence), APOE4, CLU and TREM2. It shows four routes (more Aβ production, more Aβ aggregation, less Aβ breakdown, less Aβ clearance) and only papers that examine a specific change to the gene. The sections from "Routes" onward describe how the APOE4 list itself was made; their counts are from before the two exits were merged into one clearance route and before the specific-change rule, so they are higher than what the page shows for APOE4 today.

- `map/template.html` is the page without data. `map/layers/<GENE>.json` is one gene's data; `map/layers/order.json` sets the order of the gene switch. `map/data/` holds the tables the page links to: each gene's screened list, the full-text check of the APOE4 map papers, and the papers removed by the country rule. `map/data/README.md` describes them.
- `python3 build_map.py` puts template and layers together into `map/index.html`.
- `python3 import_site.py <checkout of Moqri-Lab/KnowledgeMap>` refreshes template, layers and `map/data/` from the site. Run it after pulling the site and before any change here, so that work done on the site elsewhere is not overwritten.
- To change the page: edit `map/template.html` (layout, the side-by-side gene table) or a layer, run `build_map.py`, and copy `map/index.html` and `map/data/` to the site folder.

**What is rebuilt here.** Since 25 December 2026 every layer, APOE4, SORL1 and TREM2 included, is built from its readers' calls with `../gate/build_layer.py GENE`, then `../gate/rules.py variants` and `build_map.py` (see the last section of this file). For APOE4, SORL1 and TREM2 the calls made before that date are carried over in `reader2_carried.json`; for APOE4 the full-text checks, timeline text and links are kept in `carry.json`. The earlier patch scripts and their inputs are kept in `../site_work` as a record and are no longer needed to build the page.

## How to reproduce

```
# (deleted, see the note at the top) python3 gate.py --fresh     # searched PubMed and OpenAlex, applies the rules, writes data/candidates.csv
python3 make_batches.py     # splits the abstracts into reading batches
                            # ... readers screen the batches (see "The screen") ...
python3 merge_calls.py      # joins the readers' calls, writes data/candidates_screened.csv
```

Python 3 standard library only. `gate.py` without `--fresh` reuses `data/cache/`, which holds the exact PubMed and OpenAlex answers from the run date. PubMed and OpenAlex change daily, so a fresh run on a later date will add new papers and may move a journal across the cut-off.

## The gate (`gate.py`)

A paper enters if it passes every rule. Counts are from the 18 December 2026 run.

| # | Rule | Papers left |
|---|---|---|
| 1 | apoE is named in the title (apoE, apoE2/3/4, apo E, apolipoprotein E and its numbered, plural and "epsilon" forms) | |
| 2a | An amyloid-β term appears in the title, abstract or subject headings. "Plaque" alone does not count; "senile plaque" and "neuritic plaque" do | 2,547 |
| 2b | Amyloid-β is named in the title, or at least three times in the abstract | 1,636 |
| 3 | Not a study of people only (indexed Humans, not Animals, with an age-group tag). Reviews and un-indexed papers are exempt, and so is any paper that also carries a laboratory tag (protein binding, in-vitro techniques, recombinant proteins, cultured cells or cell lines, conditioned media, stem cells, protein aggregates, kinetics) | 1,084 |
| 4 | In English and not a preprint | 1,032 |
| 5 | Not a comment, editorial, news item or erratum. Letters and case reports stay | 988 |
| 6 | Not retracted | 986 |
| 7 | Reviews enter, but only as statements of theory, never as evidence | |
| 8 | No filter on year or citation count | |
| 9 | First author's first affiliation is not in China (Hong Kong and Macau included, Taiwan not) | 899 |
| 10 | Journal is not low-rated: removed only if it is still publishing (papers in both 2024 and 2025), its OpenAlex two-year citation rate is below 2, and its h-index is below 100 | 884 |
| 11 | Not a conference abstract, symposium or proceedings chapter, reply or commentary, or newsletter item | 845 |

Why each rule is there:

- **1 and 2** keep the two anchor points of the question. Requiring apoE in the title, not just the abstract, is what keeps the list about apoE. The two-mention rule removes papers that name amyloid once in passing. "Plaque" alone is excluded because it mostly brings in atherosclerosis.
- **3** removes cohort and imaging studies that show the association in people but cannot say how it arises.
- **4 to 6** are document-quality rules. Letters stay because some key findings were published as letters.
- **7** keeps reviews visible without letting them count twice as evidence.
- **8** is deliberate: citation and journal-prestige filters under-sample test-tube and negative studies.
- **9** was set by the project lead. It removes 103 papers; relevance among the removed papers was not lower than in the rest.
- **10** was set by the project lead. The h-index condition is a safeguard: without it the rule removes Neurology, Biological Psychiatry, Biophysical Journal and Alzheimer's & Dementia, whose current rate is pulled down by conference abstracts. Closed journals have no current rate and are not cut.
- **11** was set by the project lead. Conference abstracts in the Alzheimer's & Dementia supplement are found by rule; the other items are listed by hand (below).

### Hand-made tables (`manual/`)

- `country_manual.csv`: 12 papers whose country the affiliation parser could not read.
- `not_peer_reviewed_manual.csv`: 13 papers removed under rule 11 that no PubMed field identifies (symposium volumes, replies, a newsletter, one meeting abstract), each with its reason. Treating symposium chapters as not peer reviewed is an assumption.
- `review_theory_amendments.csv`: one review whose list of theories was corrected by hand. Its 'Other' was enzyme breakdown of amyloid-β, which has its own tag.
- `call_amendments.csv`: calls or theory tags set by hand after the screen, each with its reason (three rows).
- `route_split_manual.csv`: one paper whose route in the binding/aggregation split was set by hand.

## The screen

Readers were Claude models working from the title and abstract only, with no web access. Each reader got one batch file and one instruction file from `screening/`.

**Research articles (732)**

1. **First reader** (Claude Sonnet) read every abstract and recorded a call and seven facts, following `1_first_reader.md` and `examples.json`.
2. **Second reader** (Claude Fable 5.2), told to act as a skeptic, re-read every paper the first reader called direct or partial (`2_second_reader.md`).
3. **Third reader** (Claude Fable 5.2) decided the cases where one reader said relevant and the other not relevant (`3_third_reader.md`).
4. `merge_calls.py` sets the final call: agreement stands; direct against partial becomes partial; relevant against not relevant follows the third reader.

The three calls:

- **Direct**: the paper's central aim is a mechanism by which apoE or an APOE variant affects amyloid-β, with its own data.
- **Partial**: its own data bear on apoE's effect on amyloid, but this is not the central aim, or there is no isoform comparison, or it is an observation in people or tissue. Papers on apoE's own structure, aggregation, lipidation or breakdown also count as partial even with no amyloid result.
- **Not relevant**: the abstract reports no result of its own relating apoE to amyloid-β.

**Reviews (113)** were read the same way with two readers (`4_reviews_first_reader.md`, `5_reviews_second_reader.md`), recording which accounts of the apoE-to-amyloid link each review states and which it favours. Their calls start with "review:" so they cannot be counted as evidence.

**Numbers in this run.** The first readers called 452 of the 732 articles relevant. The second readers agreed with 409 of those calls, moved 15 between direct and partial, and disputed 28, of which the third reader kept 3 as partial. For reviews the two readers agreed on 55 of 62. The reading was done while rule 2b asked for two mentions in the abstract, which gave 1,000 papers; the rule was then raised to three, and the calls for the 845 papers that remain were kept. The 155 papers the tighter rule removed held 34 partly relevant papers and no direct one. The reader files in `data/reader_calls/` still hold calls for all 1,000.

**Amendments.** `manual/call_amendments.csv` is for calls or theory tags set by hand after the reading, each with a reason. It holds two rows: a reader re-checked the 13 direct papers tagged `None or unclear` and re-filed two under `Aggregation state` (`data/batches/route_recheck_*.json`).

**First theory tag.** The first and second readers gave each relevant paper one broad theory tag (the `Theory` column). The tag `Aggregation state` was split in two, `Binding` and `Fibril and plaque formation`, by a further first and second reader (`screening/6_…` and `7_…`, calls in `data/reader_calls/route_split_*_reader.json`); the second reader's call stands, and it changed 4 of the 125 such papers in the list. The split also records which way the APOE4 comparison went (`APOE4 result`). One paper's split was set by hand (`manual/route_split_manual.csv`). Reviews that state `Aggregation state` are split the same way (`screening/8_…`, calls in `data/reader_calls/review_split_*_reader.json`); a review may state both claims, and the two readers agreed on all 30 in the list. These tags are kept in the CSV and are what the reviews are counted by. They are not the routes on the map.

**Routes.** The routes on the map come from a separate reading of every relevant research paper (`screening/10_grouping_reader.md`, calls in `data/reader_calls/grouping_reader.json`). Without seeing any earlier tag, the reader named the step in the life of Aβ that the paper's main result is about (`Aβ step`), and what about apoE was varied (`ApoE variable`). A sceptical second reader checked every call (`screening/11_…`, `grouping_second_reader.json`) and changed 12 of 427; the second reader's call stands. For papers whose step is plaque in tissue, the second reader also set a `Deposition role`: `Mechanism` if the paper tests how deposits form, `Readout` if it only measures how much plaque there is. `merge_calls.py` turns the step into the `Route` column: eight routes in three groups (more Aβ made: production; more Aβ aggregates: binding, aggregation in solution, deposit formation; less Aβ removed: breakdown by cells, receptor transport, clearance from brain, vessel-wall amyloid). The reason for this reading: the first theory tags mixed steps in the life of Aβ with properties of apoE (its amount, its lipid), and papers on those two properties spread across every step. The apoE property is now a filter on the map, not a route. Three of the eight second readers changed nothing in their batch, and the mechanism-or-readout call is the softest one.

**Verdict on each route's claim.** Every paper shown on the map (130 direct papers and the four landmarks) was read once more against its route's claim about apoE4, written as one sentence per route in `screening/route_claims.json`. The reader (`screening/12_route_verdict_reader.md`, calls in `data/reader_calls/route_verdict_reader.json`) gave a verdict: supports, contradicts, no difference, mixed, or variants not compared; for papers that do not compare variants, whether apoE itself pushed the step toward more or less amyloid; and a one-line result. A sceptical second reader (`screening/13_…`, `route_verdict_second_reader.json`) checked every call and changed 2 of 134; the second reader's call stands. Result: 50 support, 7 contradict, 16 no difference, 6 mixed, 55 not compared. No verdict is set by hand. The second reader saw the first answer, so it is a check and not a blind repeat, and the readers listed about 25 calls as arguable.

**One timeline.** Every paper on the map is on the timeline, oldest first, with the landmarks; there is no selection of key studies. Each entry's line is the readers' one-line result, or a longer hand-written line where `manual/key_stories.csv` has one.

**Timeline annotations (by hand, in `manual/`).** `key_stories.csv` holds each key study's story line. `key_links.csv` holds links between key studies; a link is kept only if citation data shows the later paper cites the earlier one. `key_phases.csv` holds the date bands used as headings. All of these rest on abstracts; a full-text check of the key studies has not been done (`screening/9_full_text_reader.md` holds the instructions for one).

**Other genes.** `build_map.py` embeds every layer listed in `map/layers/order.json` and reads nothing from the other genes' folders except a `split` block in a gene's `cfg.json` (APP). Route labels, groups and colours come from this project; papers, verdicts and claims come from each gene's layer.

**What the map shows.** `build_map.py` puts on the map only direct papers on one of six routes whose verdict on the route's claim is supports or contradicts: 42 papers (39 support, 3 contradict). Each route's score is its supporting papers minus its contradicting papers, and the score sets the width of its line. Not shown, but kept in `data/candidates_screened.csv` with all their tags and verdicts: 55 direct papers on a route with another verdict (12 no difference, 3 mixed, 40 variants not compared), 30 direct papers on binding, 3 on another removal step, 32 direct papers that test no step, 265 partly relevant papers and all 113 reviews. A finding of no difference also counts against a claim, so the map understates the evidence against each route. Citation counts are taken among all 485 relevant papers and reviews.

**Removal routes, by exit.** The 39 direct papers first tagged as breakdown by cells, receptor transport, clearance from brain or vessel-wall amyloid were read again and sorted by where the Aβ goes (`screening/14_exit_reader.md`, `15_exit_second_reader.md`, claims in `screening/exit_claims.json`, calls in `data/reader_calls/exit_reader.json` and `exit_second_reader.json`): cell uptake and breakdown 21, export to blood 4, clearance with brain fluid 3, vessel-wall deposit 8, none of these 3. Each was judged against its exit's claim; the second reader changed 2 of 39. In the CSV the exit replaces the earlier route for these papers (`Route` values `Breakdown by cells`, `Export to blood`, `Clearance from brain`, `Vessel-wall amyloid`, `Other removal step`), with `Exit identified` saying whether the paper itself measures where the Aβ goes. Vessel-wall amyloid is a deposit at another site, so the map shows its papers under the deposits route; they keep the verdict given on the vessel claim, and the CSV keeps `Vessel-wall amyloid` as their route.

**Deposits claim: timing and amount only.** So that the deposits route means the same for every gene, its claim says nothing about how dense or compact deposits are: "Aβ deposits start earlier or build up more, in tissue or in the walls of brain vessels, with apoE4 than with apoE3 or apoE2." The 28 direct papers on deposits or vessel-wall amyloid were re-judged against it by two readers (`screening/16_deposit_claim_reader.md`, calls `data/reader_calls/deposit_claim_reader.json` and `deposit_claim_second_reader.json`): 8 support, 20 do not compare variants; the second reader changed none. `merge_calls.py` applies that verdict in place of the earlier one.

**Binding is not a route.** The readers' step `Binding` (how apoE binds Aβ) is in the CSV but not on the map: weaker or stronger binding does not by itself change how much Aβ there is, and matters only through aggregation or removal. A binding paper is shown under another route only if readers judge that it supports or contradicts that route's claim. Of the 13 binding papers with a supports or contradicts verdict on binding, the grouping readers named a second step that is a route for two (21069870, 31287614, both aggregation); one reader judged them on the aggregation claim (`data/batches/verdict_in_4.json`, `verdict_out_4.json`) and found that neither compares variants on aggregation, so none moved.

**Landmarks.** A relevant paper, direct or partly relevant, that is not on a route but is cited by 100 or more of the 485 relevant papers and reviews joins the timeline only, marked as a landmark, and is not counted on the routes. There are six: Namba 1991, Wisniewski 1992, Strittmatter 1993 (two papers), LaDu 1994 and Bales 1997.

**Timeline.** The map's timeline holds the two most-cited direct papers per route plus any relevant paper cited by 100 or more of the relevant papers and reviews (direct or, under the landmark rule above, partly relevant), plus, for each route, the direct paper from 2018 onward with the most citations per year overall (at least ten a year), plus the route's most cited direct paper from the last two calendar years (the latest one if none is cited yet).

**Papers with no route.** `No step tested` is not a route. It holds 162 relevant papers: 76 measure plaque load as an outcome, 45 measure the level of Aβ only, 30 measure the damage Aβ causes, and 11 measure apoE itself or fit no step. The map shows them as a separate group, outside the eight routes.

**Examples.** `screening/examples.json` holds 15 worked examples (five per call) that the first and second readers use to match the standard. The 15 papers are themselves in the list, so their readers saw the example call for them.

## Files

| File | What it is |
|---|---|
| `data/candidates_screened.csv` | The result: 845 papers with calls, facts, theory tags and each reader's call |
| `data/candidates.csv` | The 845 papers before screening |
| `data/excluded_country.csv`, `excluded_journal.csv`, `excluded_not_peer_reviewed.csv` | Papers removed by rules 9, 10 and 11 |
| `build_map.py`, `map/` | Builds the interactive map (`map/index.html`) from the layers in `map/layers/`; `map/template.html` is the page, `manual/key_stories.csv` the story lines for the key papers |
| `data/reader_calls/` | Each reader's merged output |
| `data/batches/` | The batch files the readers were given and what each returned |
| `data/run_log.json` | Counts at each rule and the search dates |
| `data/cache/` | The PubMed and OpenAlex answers the run used |

## What to keep in mind

- **Abstracts only.** A result reported only in the full text is invisible to the screen.
- **Not-relevant calls rest on one reader.** Only relevant calls were re-read, so wrongly excluded papers were not caught.
- **Calls near a boundary are soft.** The second readers moved 16 calls between direct and partial and disputed 30 relevant calls; expect a similar share to change on any re-read.
- **The people-only rule reads PubMed's subject tags.** A test-tube study that uses human protein can be tagged like a study of people. The laboratory-tag exemption brought 20 such papers back (16 relevant), among them Strittmatter's 1993 paper on isoform-specific binding; a laboratory study with no method tag at all is still lost.
- **The gate misses relevant papers by design.** Studies where apoE is not in the title (for example work on its receptors or on TREM2) and studies of people only are outside it.
- **The readers are language models.** Their calls are repeatable in method, not in every individual call; a re-run of the reading will differ on some papers.
- **The thresholds are judgement calls.** The two-mention rule, the plaque rule, the people-only rule and the journal cut-offs were chosen to trade list size against relevance. They are set as constants at the top of `gate.py` and can be changed there.

## One rules file

Every rule, for every gene, is in `../gate/rules.py`, with anything that differs for one gene listed there under EXCEPTIONS and the reason. `python3 ../gate/rules.py show` prints them. `python3 ../gate/rules.py variants` applies the specific-change rule and writes `map/layers/variants.json`, which also fills the table's mutations column; run it, then `build_map.py`, after any layer changes. APOE4, SORL1 and TREM2 were screened before that file existed, with `gate.py` in their own folders, which holds the same entry rules.

## Rebuilt from the shared rules (25 December 2026)

This gene's list and layer are now made by `../gate/rules.py` and `../gate/build_layer.py`, like every other gene:

```
python3 ../gate/rules.py fetch APOE4 && python3 ../gate/rules.py entry APOE4 && python3 ../gate/rules.py journal APOE4
python3 ../gate/build_layer.py APOE4 && python3 ../gate/rules.py variants && python3 ../apoe4_gate/build_map.py
```

- `reader2_carried.json`: the calls already made for the 785 papers that are on both the earlier list and the new one, carried over as they stood. They were not made again.
- `abstracts_N.md`, `reader1_N.json`, `reader2_N.json`: the 480 papers new under the shared rules, read by two readers on 25 December 2026 (`reader_brief.md`, `second_reader_brief.md`). Most are studies of people only, which the earlier list removed by PubMed index terms and the shared rules leave to the readers.
- `change_N.md`, `change1_N.json`, `change2_N.json`: for the papers already called direct, two readers recorded from the abstract what about the gene was changed (`change_brief.md`). The specific-change rule reads that field.
- `superseded/`: the first second-reader answers on the change task. They were asked for a stricter test than the brief gives (the abstract had to name apoE3 or apoE2), so they were set aside and the second readers ran again with the brief alone.
- `carry.json`: what is kept from the earlier readings and not rebuilt: full-text checks, timeline text, links between papers, and the one paper held off the map (Dafnis 2018, full text not obtained).
- `cfg.json`: wording, phases and prologue for the page, and the description of how the carried-over calls were made.

Sections above that describe `gate.py` are the record of the earlier list. The scores before and after: production +5 to +6, aggregation +7 to +7, breakdown +5 to +5, clearance +4 to +4 (27 to 30 scored papers).
