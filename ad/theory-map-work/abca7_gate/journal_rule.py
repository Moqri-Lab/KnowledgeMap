#!/usr/bin/env python3
"""Journal rule, the same as rule 10 of the APOE4 list: a paper is left out only if its journal is still publishing
(papers in both 2024 and 2025), its OpenAlex two-year citation rate is below 2, and its h-index is below 100.

    python3 journal_rule.py

Reads entry.json. Writes journal_openalex.json (the OpenAlex answers, kept so the result can be reproduced; delete it to
fetch again) and excluded_journal.json (the papers left out, with the journal's figures). build_layer.py reads the latter."""
import datetime, json, os, time, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__)))
JOURNAL_MAX_RATE, JOURNAL_MAX_HINDEX, JOURNAL_OPEN_YEARS = 2.0, 100, (2024, 2025)
K = json.load(open("entry.json"))["kept"]; pmids = [r["pmid"] for r in K]
def get(u):
    for t in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "literature-map-script"}), timeout=60))
        except Exception as e: err = e; time.sleep(3 * (t + 1))
    raise err
if not os.path.exists("journal_openalex.json"):
    w = {}
    for i in range(0, len(pmids), 50):
        for x in get("https://api.openalex.org/works?per-page=100&select=ids,primary_location&filter=pmid:" + "|".join(pmids[i:i + 50]))["results"]:
            s = (x.get("primary_location") or {}).get("source") or {}
            w[x["ids"].get("pmid", "").rsplit("/", 1)[-1]] = (s.get("id") or "").rsplit("/", 1)[-1]
        time.sleep(0.3)
    sids = sorted({v for v in w.values() if v}); S = {}
    for i in range(0, len(sids), 50):
        for x in get("https://api.openalex.org/sources?per-page=100&select=id,display_name,type,summary_stats,counts_by_year&filter=openalex:" + "|".join(sids[i:i + 50]))["results"]:
            cy = {str(c["year"]): c["works_count"] for c in x["counts_by_year"]}
            S[x["id"].rsplit("/", 1)[-1]] = dict(name=x["display_name"], type=x.get("type"), rate=(x["summary_stats"].get("2yr_mean_citedness") or 0),
                                                 h=x["summary_stats"].get("h_index") or 0, works={str(y): cy.get(str(y), 0) for y in JOURNAL_OPEN_YEARS})
        time.sleep(0.3)
    json.dump({"date": datetime.date.today().isoformat(), "work_source": w, "sources": S}, open("journal_openalex.json", "w"), ensure_ascii=False, indent=1)
O = json.load(open("journal_openalex.json"))
src = lambda p: O["sources"].get(O["work_source"].get(p, ""))
cut = lambda s: bool(s and s["type"] == "journal" and all(s["works"].get(str(y), 0) > 0 for y in JOURNAL_OPEN_YEARS) and s["rate"] < JOURNAL_MAX_RATE and s["h"] < JOURNAL_MAX_HINDEX)
out = [dict(pmid=r["pmid"], first=r["first"], year=r["year"], journal=r["journal"], title=r["title"], rate=round(src(r["pmid"])["rate"], 2), h=src(r["pmid"])["h"]) for r in K if cut(src(r["pmid"]))]
json.dump(dict(date=O["date"], excluded=out), open("excluded_journal.json", "w"), ensure_ascii=False, indent=1)
print(len(K), "papers;", sum(src(p) is None for p in pmids), "with no journal found in OpenAlex (kept);", len(out), "left out")
for x in out: print("  ", x["pmid"], x["first"], x["year"], x["journal"], "rate", x["rate"], "h", x["h"])
