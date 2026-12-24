#!/usr/bin/env python3
"""Build map/data.json from data/candidates_screened.csv: the TREM2 layer for the gene map.

The file holds the papers shown (direct papers whose verdict on a route's claim is Supports or Contradicts), counts and notes.
Routes are named by key; the map builder that embeds this file supplies the route labels, groups and colours.
Usage: python3 build_data.py [--fresh]   (--fresh refetches citation counts and PubMed Central ids)
"""
import csv, json, os, sys, time, urllib.request

H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "data"); C = os.path.join(D, "cache")
UA = {"User-Agent": "trem2-gate/1.0"}
LANDMARK = 100  # a relevant paper not on a route but cited by this many relevant papers joins the timeline as a landmark
ROUTES = {"Production", "Aggregation in solution", "Deposit formation", "Breakdown by cells", "Export to blood", "Clearance from brain"}
SYS = ["Test tube", "Cells", "Animal", "Human tissue", "Living people", "Not stated"]
VDS = ["Supports", "Contradicts", "No difference", "Mixed", "Not compared"]
rows = list(csv.DictReader(open(os.path.join(D, "candidates_screened.csv"), encoding="utf-8-sig")))
abstracts = {x["pmid"]: x.get("abstract", "") for x in json.load(open(os.path.join(D, "candidates_abstracts.json"), encoding="utf-8"))}
relevant = [r for r in rows if r["Call"] in ("direct", "partial", "review")]
ontopic = [r for r in rows if r["Call"] == "direct" and r["Route"] in ROUTES]
shown = [r for r in ontopic if r["Route verdict"] in ("Supports", "Contradicts")]


def get(url): return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120))


def cached(name, fn):
    p = os.path.join(C, name)
    if "--fresh" in sys.argv or not os.path.exists(p): json.dump(fn(), open(p, "w"))
    return json.load(open(p))


# Citations among the relevant papers (NIH iCite).
def icite():
    S = {r["PMID"] for r in relevant}
    d = get("https://icite.od.nih.gov/api/pubs?pmids=" + ",".join(sorted(S)) + "&fl=pmid,cited_by,citation_count")["data"]
    out = {}
    for x in d:
        cb = x.get("cited_by") or []; cb = cb.split() if isinstance(cb, str) else cb
        out[str(x["pmid"])] = len(S & {str(c) for c in cb})
    return {"date": time.strftime("%Y-%m-%d"), "cited": out}


ic = cached("icite.json", icite); cites = lambda p: ic["cited"].get(p, 0)
idx = lambda lst, v: lst.index(v) if v in lst else len(lst) - 1


def prow(r):  # same positions as the map's paper row; fields this screen does not have are left empty
    return [r["PMID"], r["First author"], int(r["Year"] or 0), r["Journal"], r["Title"], 1 if r["Call"] == "direct" else 0, idx(SYS, r["System"]),
            0, 0, 1, r["Route"], r["Key finding"], cites(r["PMID"]), "", 0, 0, r["Route"], idx(VDS, r["Route verdict"]), "", r["Route result"]]


order = lambda r: (r["Year"], int(r["PMID"]))
P = [prow(r) for r in sorted(shown, key=order)]
onmap = {p[0] for p in P}
LM = [prow(r) for r in sorted(rows, key=order) if r["Call"] in ("direct", "partial") and r["PMID"] not in onmap and cites(r["PMID"]) >= LANDMARK]
key = [p[0] for p in P + LM]
pmc = cached("pmc.json", lambda: {str(x["pmid"]): x.get("pmcid") or "" for x in
                                  get("https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/?format=json&ids=" + ",".join(key))["records"]})
basis = {k: ["abstract" if abstracts.get(k) else "title", pmc.get(k, "")] for k in key}
byid = {r["PMID"]: r for r in rows}
phases = [[int(r["Start"][:4]), int(r["Start"][5:7]), r["Title"], r["Summary"]] for r in csv.DictReader(open(os.path.join(H, "manual", "key_phases.csv"), encoding="utf-8"))]
log = json.load(open(os.path.join(D, "run_log.json")))
n = lambda call: sum(r["Call"] == call for r in rows)
vd = {v: sum(r["Route verdict"] == v for r in ontopic) for v in VDS}
second = json.load(open(os.path.join(D, "reader_calls", "second_reader.json"), encoding="utf-8"))
resp = sum(r.get("Microglial response") == "Yes" and r["Call"] in ("direct", "partial") for r in rows)
method = f"""
<p style="margin-top:10px"><b>Where the papers come from.</b> A PubMed search on {log.get("PubMed search date", "")} for papers that name TREM2 in the title and amyloid-β in the title or abstract, passed through the same entry rules as the APOE4 list: amyloid-β in the title or at least three times in the abstract; not a study of people only; English and peer reviewed; first author not in China; journal not low-rated. {len(rows)} papers passed. The country rule removes more here than for the other genes: 47 papers.</p>
<p><b>Reading.</b> Two readers read each title and abstract. The first gave every paper a call (direct, partly relevant, review, not relevant), the system, the one route its main result is about, and a verdict on that route's claim. A sceptical second reader formed its own answer before seeing the first and changed {sum(not x["agree"] for x in second)} of {len(second)} calls; its call stands. Result: {n("direct")} direct, {n("partial")} partly relevant, {n("review")} reviews, {n("not relevant")} not relevant.</p>
<p><b>The claim judged.</b> For TREM2 the comparison is reduced, absent or faulty TREM2 (for example the R47H variant) against normal TREM2. A paper supports a route if that comparison goes the way the route's claim says; the reverse experiment counts, so added or antibody-activated TREM2 giving the opposite change also supports.</p>
<p><b>Deposits: amount and timing only.</b> With reduced TREM2, plaques are less compact and more diffuse. The deposits claim covers when deposits start and how much builds up, not their form, so a paper that reports only a change in compactness has no verdict on it. Plaque load compared between genotypes with no step studied is not on a route.</p>
<p><b>Response to plaques.</b> {resp} direct or partly relevant papers have as their main result how microglia respond to plaques: clustering around them, walling them off, limiting damage to nearby neurites. No route covers this, because it is not a step in how much Aβ there is. Those papers are in the data table, marked.</p>
<p><b>What is shown.</b> Of {len(ontopic)} direct papers on a route, the map shows the {len(P)} whose verdict is supports or contradicts. Not shown: {vd["No difference"]} that found no difference, {vd["Mixed"]} mixed and {vd["Not compared"]} that made no such comparison. They are in the data table.</p>
<p><b>Limits.</b> Everything rests on abstracts; nothing was checked against the full paper. A paper is on one route only. Papers that do not name TREM2 in the title are missing.</p>"""
DATA = dict(gene=dict(name="TREM2", title="How does TREM2 loss lead to more amyloid?", routes="Routes from TREM2 loss to amyloid", source="TREM2 loss",
                      claim="reduced, absent or faulty TREM2 does this compared with normal TREM2", compare="reduced, absent or faulty TREM2 with normal TREM2",
                      result="What the paper found for TREM2, in one line", nodiff="found no difference", notcmp="made no such comparison"),
            P=P, LM=LM, key=key, stories={}, verdicts={k: byid[k]["Route verdict"] or "Not compared" for k in key}, links={}, basis=basis, phases=phases,
            now=int(ic["date"][:4]), landmark=LANDMARK, sys=SYS, cmp=[], cau=[], av=[], vds=VDS,
            claims=json.load(open(os.path.join(H, "screening", "route_claims.json"), encoding="utf-8")),
            counts=dict(ontopic=len(ontopic), vd=vd, base=len(relevant), screened=len(rows), partial=n("partial"), reviews=n("review")),
            log=log, icite=ic["date"], method=method)
os.makedirs(os.path.join(H, "map"), exist_ok=True)
json.dump(DATA, open(os.path.join(H, "map", "data.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("shown", len(P), "landmarks", len(LM), "relevant", len(relevant), "-> map/data.json")
