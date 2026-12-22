# Data

Table behind the page at https://moqri-lab.org/KnowledgeMap/ad/apoe4-amyloid-theory-map/.

`candidates_screened.csv` has one row per paper that passed the entry rules (845 papers, PubMed search of 18 December 2026), with each reader's call, the final call, the study system, the comparison made, a one-line finding, and for each relevant research paper the step in the life of amyloid-β it measures (`Aβ step`), what about apoE it varies (`ApoE variable`) and the route it is shown under on the map (`Route`). Papers shown on the map also carry two readers' verdict on the route's claim about apoE4 (`Route verdict`, with `ApoE effect` and `Route result`). The older `Theory` and `Route split` columns are a first, broader tag and are what the reviews are counted by. Calls were made by Claude readers from titles and abstracts.

`sorl1_candidates_screened.csv` is the same kind of list for SORL1: 59 papers that passed the same entry rules, each with two readers' call, system, route, verdict on the route's claim (reduced, absent or faulty SORL1 against normal) and one-line result.

`trem2_candidates_screened.csv` is the same kind of list for TREM2: 119 papers, with an extra column marking papers whose main result is how microglia respond to plaques.
