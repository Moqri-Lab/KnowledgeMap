# Working files from the second computer (22 December 2026)

Copied on 23 December 2026 from the archive `ai.zip`. These are the files behind the changes made to the public page on 22 December that were not made in this folder: the wider country rule, the reading of the APOE4 map papers in full, the page redesign, and the PSEN1 and PSEN2 screens.

They are a record, not a pipeline. The page was changed by a chain of patch scripts, each of which edited the site page in place and checks that the page is in the state the previous one left it. They cannot be run again on today's page, and paths inside them point to `~/ai/`. Today's page is built from `../apoe4_gate/map/` (see `../apoe4_gate/README.md`).

## `work/`

| Files | What they are |
|---|---|
| `patchlib.py`, `rows.py`, `counts.py` | Helpers: read and write the data embedded in the page; build a page row and the counts from a data table. |
| `fix1.py` to `fix6.py`, `fixL.py` | Page patches, in order: display fixes, filters, the country rule (`fix4.py` writes the exclusion tables), wording. |
| `meta.py`, `meta.json`; `fetch_oa.py`, `openalex_authors.json`; `aff.py`, `pubmed_aff.json`, `pubmed_aff_hits.json`; `country.py`, `verify_hits.py`, `country_rule.json` | The country rule: first and last author affiliations from PubMed, with OpenAlex where PubMed gives none, and the decision for each paper. |
| `ft/` | The full-text reading of the APOE4 map papers: `papers.json` (the 33 papers), `assign_*.json` (which reader got which), `PMC*.xml` and `text/` (open-access full texts), `results.py` (each reader's verdict and evidence; writes `fulltext_check.csv`). |
| `fix_ft.py`, `fix_lipid.py`, `add_read.py`, `add_read2.py`, `new.json`, `drop_noaccess.py`, `reread_ids.json`, `reread_abstracts.md` | Patches that carried the full-text verdicts onto the page, one batch of papers at a time. |
| `stories.py`, `prologue.py` | The timeline lines and the prologue boxes, written by hand. |
| `buildgene.py`, `genes.json`, `psen1/`, `psen2/` | The PSEN screens. A working copy that runs here is in `../psen1_gate` and `../psen2_gate`. |
| `pdf/` | Page images and text taken from the PDFs below, and the reading assignments for them. |
| `page_nodata.html`, `push*/`, `pushdata/`, `push5data/` | Intermediate copies of the page and its tables as they were pushed. |

## `pdfs/`

Fifteen papers supplied as PDFs for the full-text reading. They are not free to redistribute and must stay out of the site repository.
