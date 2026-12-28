# Full-text reading of papers on a minority route

On 28 December 2026 the lab head asked that every paper counted on a route other than its gene's majority route be read in full and reconsidered. There were 40 such papers. The 17 on the APOE row had already been read in full (22 December).

Of the other 23, the full text of 8 could be fetched from PubMed Central; the texts are kept outside this repository. Each was read under `brief.md` by a first reader (`check1_N.json`) and a sceptical second reader (`check2_N.json`, which stands), from `input_N.md`.

- Batch 1 (Di Fede 2009, Zhou 2011) and batch 2 (Kaden 2012, Agyare 2013), all APP-Aβ: both readers finished. Three calls held. Agyare 2013 went from Supports to Mixed on Less Aβ clearance and so leaves the map.
- Batch 3 (Zhou 2023, Dodd 2026, CLU): the first reader kept both calls; the second reader was stopped by the model's safeguards, so nothing was applied.
- Batch 0 (Belsare 2022, Qiao 2023, TREM2): the first reader was stopped by the model's safeguards; not read.

The calls that stand are in `../../app_gate/fulltext_calls.json`, which `gate/build_layer.py` applies in place of the abstract's verdict, and in `../../apoe4_gate/map/data/fulltext_check.csv`.

Fifteen papers could not be obtained in full and keep their abstract call: Caglayan 2014 (SORL1); Haass 1994, Watson 1999, Monro 2002, Tsubuki 2003, Davis 2006, Sahlin 2007, Tian 2010, Kimura 2016, Wang 2024 (APP-Aβ); Hammad 1997, Merino-Zamorano 2016, Zandl-Lang 2018 (CLU); Fu 2016, Lamartinière 2018 (ABCA7).
