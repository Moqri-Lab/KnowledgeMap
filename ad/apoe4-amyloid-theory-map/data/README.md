# Data

Table behind the page at https://moqri-lab.org/KnowledgeMap/ad/apoe4-amyloid-theory-map/.

`candidates_screened.csv` has one row per paper that passed the entry rules (817 papers, PubMed search of 18 December 2026; 845 before the country rule was widened), with each reader's call, the final call, the study system, the comparison made, a one-line finding, and for each relevant research paper the step in the life of amyloid-β it measures (`Aβ step`), what about apoE it varies (`ApoE variable`) and the route it is shown under on the map (`Route`). Papers shown on the map also carry two readers' verdict on the route's claim about apoE4 (`Route verdict`, with `ApoE effect` and `Route result`). The older `Theory` and `Route split` columns are a first, broader tag and are what the reviews are counted by. Calls were made by Claude readers from titles and abstracts.

`sorl1_candidates_screened.csv` is the same kind of list for SORL1: 58 papers that passed the same entry rules, each with two readers' call, system, route, verdict on the route's claim (reduced, absent or faulty SORL1 against normal) and one-line result.

`trem2_candidates_screened.csv` is the same kind of list for TREM2: 110 papers, with an extra column marking papers whose main result is how microglia respond to plaques.

`psen2_candidates_screened.csv` is the same kind of list for PSEN2 (mutant against normal PSEN2): 64 papers, read from abstracts only by two readers on 22 December 2026, with the mutation each paper studied. Studies of people only were identified by the readers. The journal rule of the APOE4 list was applied to the PSEN2 and PSEN1 lists on 23 December 2026, after the reading: it removed one PSEN2 paper (Tanaka 2018, Exp Anim) and, once the PSEN1 list was extended to 2010, four PSEN1 papers (nine once it was extended to 2020).

`psen1_candidates_screened.csv` is the same kind of list for PSEN1, for papers published from 1996: 767 papers, read from abstracts by two readers (the 1996 to 1999 papers on 22 December 2026, those to 2020 on 23 December, later ones on 25 December).

`all_screened_papers.csv` is every list below in one table, written by `build_map.py`: one row per screened paper per gene and question (amyloid or tau), with the final call, system, route or tau measure, verdict, how the gene was changed, and whether the paper is counted on the page.

`clu_candidates_screened.csv`, `abca7_candidates_screened.csv` and `bin1_candidates_screened.csv` are the same kind of list for clusterin, ABCA7 and BIN1 (reduced or absent against normal).

`<gene>_tau_candidates_screened.csv` (one per gene, written by `gate/build_tau.py`) is the list for the tau question: papers that name the gene in the title and tau in the title or abstract, passed through the same entry rules, read from abstracts by two readers, with the tau measure, the verdict on the tau claim and whether the paper is counted in the tau column.

## Country rule

A paper is left out if its first or last author lists an affiliation in one of the eight countries with the highest retraction rates among large research-producing nations: Saudi Arabia, Pakistan, Russia, China, Egypt, Malaysia, Iran and India. `high_retraction_countries.csv` gives the rates and their source (Van Noorden, *Nature* 624, 479–481, 2023, with figures as quoted by Ioannidis et al., *PLoS Biology* 2025). Affiliations are read from PubMed, and from OpenAlex where PubMed gives none for that author.

The rule first covered first authors in China only. Widening it removed 37 papers from the first three lists (28 APOE4, 1 SORL1, 8 TREM2). `excluded_by_country_rule.csv` lists them with the affiliation that counted and the call each had before removal, together with the papers the rule left out of the later genes' lists before any reading. Papers removed under the first form of the rule were never read and are not listed.

## Full-text check

`fulltext_check.csv` has one row for each of the 33 papers on the APOE4 map. On 22 December 2026, 32 of them were read in full by Claude readers, each paper by one reader, against the verdict that had been set from its abstract. The table gives the verdict from the full text, the figure that decides it, what the abstract leaves out, and results the paper has on other steps. One (Dafnis 2018) could not be obtained and was taken off the map. Every paper now on the map has been read in full.

On 26 December 2026 the six most cited papers whose verdict ran against the majority on their route, across the other genes, were read in full the same way: Futai 2016, Heilig 2010 and Do 2023 (PSEN1), Walsh 2001 and Perálvarez-Marín 2009 (APP-Aβ) and Schoch 2021 (TREM2). Their rows carry a `Gene` column, added for them; the earlier rows are all APOE. Two verdicts changed. Futai 2016 went from Contradicts to Supports: in PS1/PS2 double-knockout fibroblasts L166P and G384A raised Aβ42 2.3- and 3.8-fold over wild-type PS1 while total Aβ fell, and the route's claim is met by either limb. Walsh 2001 went from Contradicts to Mixed and so leaves the map: Flemish Aβ assembled more slowly at all three lengths, but Aβ(5-40) bound more thioflavin T at plateau and its oligomers were larger. Of the four that held, three carry a caveat worth reading in the table: Schoch 2021 measured phagocytosis with beads rather than Aβ, Perálvarez-Marín 2009 used the Aβ12-28 fragment and aged end states with no kinetics, and Do 2023 measures AICD and never Aβ, so it bears on the amount of Aβ and not on the Aβ42 share. Those six were read through an automatic summary of the article page rather than the paper's own text, except Do 2023; a number taken from them is worth checking against the paper.

`fulltext/` holds the text of the 7 papers released under a Creative Commons licence. The others that were read are free to read, or were supplied as PDFs, but are not free to redistribute, so their text is not copied here.

Two papers that turned out not to compare apoE4 with another variant on the step have left the map. Two others, where the difference was seen only with lipid-free or lipid-poor apoE, stay on it as support: a difference seen with lipid-free apoE counts, and the form of apoE used is recorded in the last column of `candidates_screened.csv` for every paper read in full. Three smaller corrections from the reading were also made there (one result line, two system tags).

`app_candidates_screened.csv` is the same kind of list for APP (mutant against normal APP), with no upper year (APP in the title with a mutation named, or Aβ peptide carrying a mutation that lies inside Aβ): read from abstracts by two readers on 23 December 2026 (papers to 2020) and 25 December 2026 (later papers).

`clu_candidates_screened.csv` is the same kind of list for clusterin (less or no clusterin against normal clusterin), all years: read from abstracts by two readers on 23 December 2026.

`abca7_candidates_screened.csv` is the same kind of list for ABCA7 (reduced, absent or faulty ABCA7 against normal), all years: read from abstracts by two readers on 23 December 2026.
