#!/usr/bin/env python3
"""Build map/index.html from data/candidates_screened.csv, data/cache/icite.json and manual/key_stories.csv.

Key papers: the two direct papers per theory tag that are cited by the most other relevant papers in the list
(citation links from NIH iCite; run with --fresh to query iCite again).
"""
import csv, json, os, sys, time, collections, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "data")
rows = list(csv.DictReader(open(os.path.join(D, "candidates_screened.csv"), encoding="utf-8-sig")))
log = json.load(open(os.path.join(D, "run_log.json")))
# The map shows only direct papers that test a step. Citation counts are still taken among all relevant papers and reviews
# (direct, partly relevant, central and partial), so a paper's count does not depend on what the map shows.
allrel = [r for r in rows if r["Call"] in ("direct", "partial", "review: central", "review: partial")]
# Binding of apoE to Aβ is a step the readers tagged, but not a route on the map: weaker or stronger binding does not by itself change how much Aβ
# there is. A binding paper would be shown under another route only if readers gave it a Supports or Contradicts verdict there; none got one.
EXITKEY = {"Cell uptake and breakdown": "Breakdown by cells", "Export to blood": "Export to blood", "Clearance with brain fluid": "Clearance from brain", "Vessel-wall deposit": "Vessel-wall amyloid"}  # the vessel claim is kept for the method note
OFF_ROUTE = {"No step tested", "Binding", "Other removal step"}
ontopic = [r for r in rows if r["Call"] == "direct" and r["Route"] not in OFF_ROUTE]  # direct papers that test a step on a route
# Of those, the map shows the ones that compare apoE4 with another variant and find a difference: for the route's claim or against it.
rel = [r for r in ontopic if r["Route verdict"] in ("Supports", "Contradicts")]
rev = []  # reviews are not shown on the map; they stay in the CSV and among the citing papers
ids = [r["PMID"] for r in allrel]; S = set(ids)
ic_path = os.path.join(D, "cache", "icite.json")
if "--fresh" in sys.argv or not os.path.exists(ic_path):
    cited = {}
    for i in range(0, len(ids), 200):
        u = "https://icite.od.nih.gov/api/pubs?pmids=" + ",".join(ids[i:i + 200]) + "&fl=pmid,cited_by,citation_count"
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "apoe4-gate/1.0"}), timeout=120))
        for x in d["data"]:
            cb = x.get("cited_by") or []
            cb = cb.split() if isinstance(cb, str) else cb
            cited[str(x["pmid"])] = {"in_set": len(S & {str(c) for c in cb}), "all": x.get("citation_count")}
        time.sleep(0.5)
    json.dump({"date": time.strftime("%Y-%m-%d"), "cited": cited}, open(ic_path, "w"))
ic = json.load(open(ic_path)); NOW = int(ic["date"][:4]); cites = lambda p: ic["cited"].get(p, {}).get("in_set", 0)

RECENT_FROM, RECENT_MIN_RATE = 2018, 10  # recent pick: published from this year on, with at least this many citations per year
LANDMARK = 100  # a relevant paper cited by at least this many of the relevant papers and reviews joins the timeline, direct or not
# Month of publication, for ordering within a year (PubMed esummary; 0 when PubMed gives no month for that year)
pd_path = os.path.join(D, "cache", "pubdates.json")
pubdate = json.load(open(pd_path)) if os.path.exists(pd_path) and "--fresh" not in sys.argv else {}
todo = [p for p in ids if p not in pubdate]
for i in range(0, len(todo), 200):
    u = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(todo[i:i + 200])
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "apoe4-gate/1.0"}), timeout=120))["result"]
    for p in todo[i:i + 200]: pubdate[p] = d.get(p, {}).get("sortpubdate", "")
    time.sleep(0.5)
if todo: json.dump(pubdate, open(pd_path, "w"))
def month(r):
    s = pubdate.get(r["PMID"], "")
    return int(s[5:7]) if s[:4] == r["Year"] and s[5:7].isdigit() else 0
SLOT = {"Aggregation in solution": 1, "Export to blood": 2, "Deposit formation": 3, "Production": 5, "Breakdown by cells": 6,
        "Clearance from brain": 7, "No step tested": 9}  # colour slot of each route; fixed, so a route keeps its colour
THEORIES = [  # key in the data (the Route column), label on the page (the claim the route makes), what it means; colour slot is the position in this list
 ("Aggregation in solution", "Faster Aβ aggregation", "ApoE4 speeds the conversion of Aβ into oligomers and fibrils. Papers here measure aggregation in the test tube or in cell medium"),
 ("Export to blood", "Slower Aβ exit to blood", "Less Aβ crosses the blood-brain barrier from brain to blood, or it crosses more slowly, with apoE4. Papers here measure transport across the barrier or across vessel cells"),
 ("Deposit formation", "More Aβ deposits", "Deposits start earlier or build up more, as plaques in tissue or in the walls of brain vessels (CAA). The form of deposits, compact or diffuse, is not part of the claim"),
 ("Production", "More Aβ production", "ApoE4 raises production of Aβ by changing how the precursor protein (APP) is made, trafficked or cut"),
 ("Breakdown by cells", "Weaker Aβ breakdown by cells", "Cells take up or break down less Aβ with apoE4: neurons, astrocytes, microglia, macrophages, pericytes and smooth muscle cells, including uptake through a named receptor, lysosomes and autophagy"),
 ("Clearance from brain", "Slower Aβ exit via brain fluid", "Aβ leaves the brain's interstitial fluid, drains along vessels or reaches the cerebrospinal fluid more slowly with apoE4. Includes clearance from interstitial fluid measured without identifying the exit"),
 ("No step tested", "No step tested", "Papers that measure plaque load or the level of Aβ as an outcome, the damage Aβ causes, or apoE itself, without testing a step in the life of Aβ"),  # a separate group, not a route
]
TI = {t[0]: i for i, t in enumerate(THEORIES)}; G = len(THEORIES) - 1
# Groups on the diagram: what happens to Aβ. Colours stay with the route.
GROUPS = [("More Aβ made", ["Production"]), ("More Aβ aggregates", ["Aggregation in solution", "Deposit formation"]),
          ("Less Aβ removed", ["Breakdown by cells", "Export to blood", "Clearance from brain"])]
assert sorted(k for _, ks in GROUPS for k in ks) == sorted(t[0] for t in THEORIES[:-1])
# Reviews were tagged with the theories they state, in an older and broader vocabulary. Four map onto one route; the rest are shown under their own names.
REVIEW_ONLY = ["Binding or aggregation, not specified", "Clearance, route not stated", "Other", "Fibrils and plaques, test tube or tissue",
               "Vessels and clearance from the brain", "Amount of apoE", "Lipid loading of apoE"]
RTAG = {"Binding": G + 3, "Receptor or HSPG": G + 3, "Abeta production": TI["Production"], "Microglial or lysosomal": TI["Breakdown by cells"],
        "Aggregation state": G + 1, "Clearance, unspecified": G + 2, "Other": G + 3, "Fibril and plaque formation": G + 4, "Peripheral or vascular": G + 5,
        "ApoE dose": G + 6, "Lipidation": G + 7}
MERGED = {"Vessel-wall amyloid": "Deposit formation"}  # vessel-wall amyloid is a deposit at another site; shown with deposits, verdicts as judged on the vessel claim
route = lambda r: TI.get(MERGED.get(r["Route"], r["Route"]), G)  # index of the route a research paper is shown under
VDS = ["Supports", "Contradicts", "No difference", "Mixed", "Not compared"]
AV = ["Isoform", "Amount", "Structure or fragment", "Lipidation", "Presence only", "Blocking the apoE–Aβ contact", "Cell source", "Rare variant", "Other"]
AVL = ["ApoE4 against another isoform", "Amount of apoE", "Structure or fragment of apoE", "Lipid loading of apoE", "ApoE found with amyloid, nothing varied",
       "Blocking the apoE–Aβ contact", "Which cell makes the apoE", "Rare APOE variant", "Other"]
SYS = ["Test tube", "Cells", "Animal", "Human tissue", "Living people", "Not stated"]
CMP = ["APOE4 vs another isoform", "Another APOE variant", "ApoE changed", "None"]
CAU = ["Manipulated", "Measured alongside", "Not examined"]
idx = lambda lst, v: lst.index(v) if v in lst else len(lst) - 1
def prow(r):
    return [r["PMID"], r["First author"], int(r["Year"] or 0), r["Journal"], r["Title"], 1 if r["Call"] == "direct" else 0, idx(SYS, r["System"]),
            idx(CMP, r["Comparison"]), idx(CAU, r["Cause"]), 1 if r["Amyloid measured"] == "Yes" else 0, route(r), r["Key finding"], cites(r["PMID"]), r["APOE4 result"], month(r),
            idx(AV, r["ApoE variable"]), r["Aβ step"], idx(VDS, r["Route verdict"]), r["ApoE effect"], r["Route result"]]
P = [prow(r) for r in sorted(rel, key=lambda r: (r["Year"], int(r["PMID"])))]
# Landmarks: relevant papers (direct or partly relevant) that are not on a route but are cited by LANDMARK or more of the relevant papers and reviews.
# They join the timeline only, marked as such; they are not counted on the routes or the chart.
onmap = {p[0] for p in P}
LM = [prow(r) for r in sorted(rows, key=lambda r: (r["Year"], int(r["PMID"]))) if r["Call"] in ("direct", "partial") and r["PMID"] not in onmap and cites(r["PMID"]) >= LANDMARK]
R = [[r["PMID"], r["First author"], int(r["Year"] or 0), r["Journal"], r["Title"], 1 if r["Call"] == "review: central" else 0,
      [RTAG.get(t, G + 3) for t in r["Theories stated"].split("; ") if t], r["Key finding"]] for r in sorted(rev, key=lambda r: (r["Year"], int(r["PMID"])))]
stories = {r["PMID"]: r["Story"] for r in csv.DictReader(open(os.path.join(H, "manual", "key_stories.csv"), encoding="utf-8"))}
# The timeline holds every paper on the map, plus the landmarks.
key = [p[0] for p in P + LM]
# Verdict of each paper on its route's claim about apoE4: the readers' call (Route verdict column), nothing set by hand.
byid = {r["PMID"]: r for r in rows}
verdicts = {k: byid[k]["Route verdict"] or "Not compared" for k in key}
# Links between key papers (manual/key_links.csv): the later paper answers the earlier one. Kept only between papers on the timeline.
links = {}
for r in csv.DictReader(open(os.path.join(H, "manual", "key_links.csv"), encoding="utf-8")):
    if r["PMID"] in key and r["Target PMID"] in key: links.setdefault(r["PMID"], []).append([r["Relation"], r["Target PMID"], r["Note"]])
# Phases of the story (manual/key_phases.csv): date bands with a heading, each starting at a year and month.
phases = [[int(r["Start"][:4]), int(r["Start"][5:7]), r["Title"], r["Summary"]] for r in csv.DictReader(open(os.path.join(H, "manual", "key_phases.csv"), encoding="utf-8"))]
# What each key entry rests on: the reader's source (abstract or title), and whether PubMed Central holds a free full text.
pmc_path = os.path.join(D, "cache", "key_pmc.json")
pmc = json.load(open(pmc_path)) if os.path.exists(pmc_path) and "--fresh" not in sys.argv else {}
if any(k not in pmc for k in key):
    u = "https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/?format=json&ids=" + ",".join(key)
    got = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "apoe4-gate/1.0"}), timeout=120))["records"]
    pmc = {str(x["pmid"]): x.get("pmcid") or "" for x in got}; json.dump(pmc, open(pmc_path, "w"))
basis = {k: [byid[k]["Read from"], pmc.get(k, "")] for k in key}
GENE = dict(name="APOE4", title="Why do APOE4 carriers have more amyloid?", routes="Routes from APOE4 to amyloid", source="APOE4", desc=True,
            claim="APOE4 does this compared with APOE3 or APOE2", compare="APOE4 with another variant", result="What the paper found for APOE4, in one line",
            nodiff="found no difference between variants", notcmp="did not compare variants")
DATA = dict(gene=GENE, P=P, LM=LM, R=R, key=key, stories=stories, verdicts=verdicts, links=links, basis=basis, phases=phases, now=NOW, theories=[[t[1], t[2]] for t in THEORIES], groups=[[g, [TI[k] for k in ks]] for g, ks in GROUPS], rextra=REVIEW_ONLY, landmark=LANDMARK, recent=RECENT_FROM, newest=NOW - 1, sys=SYS, cmp=CMP, cau=CAU, av=AVL, vds=VDS, claims={**json.load(open(os.path.join(H, "screening", "route_claims.json"), encoding="utf-8")), **{EXITKEY[k]: v for k, v in json.load(open(os.path.join(H, "screening", "exit_claims.json"), encoding="utf-8")).items()}}, tkeys=[t[0] for t in THEORIES],
            slots=[SLOT[t[0]] for t in THEORIES], counts=dict(binding=sum(r["Call"] == "direct" and r["Route"] == "Binding" for r in rows), ontopic=len(ontopic), vd={v: sum(r["Route verdict"] == v for r in ontopic) for v in VDS}, nostep=sum(r["Call"] == "direct" and r["Route"] == "No step tested" for r in rows), base=len(allrel), partial=sum(r["Call"] == "partial" for r in rows), revpartial=sum(r["Call"] == "review: partial" for r in rows), screened=len(rows), nr=sum(r["Call"] == "not relevant" for r in rows), reviews=sum(r["Type"] == "Review" for r in rows)),
            log=log, icite=ic["date"])
# Other genes screened with the same rules and routes, each in its own project folder that writes map/data.json (routes named by key).
# A layer that is not there is skipped, so this project still builds alone.
OTHER_GENES = ["../sorl1_gate/map/data.json", "../trem2_gate/map/data.json"]
GENES = {GENE["name"]: DATA}
for rel_path in OTHER_GENES:
    p = os.path.join(H, rel_path)
    if not os.path.exists(p): continue
    g = json.load(open(p, encoding="utf-8"))
    for row in g["P"] + g["LM"]: row[10] = TI.get(row[10], G)
    g.update({k: DATA[k] for k in ("theories", "groups", "slots", "tkeys", "rextra")})
    GENES[g["gene"]["name"]] = g
html = open(os.path.join(H, "map", "template.html"), encoding="utf-8").read().replace("/*DATA*/null", json.dumps(GENES, ensure_ascii=False).replace("</", "<\\/"))
open(os.path.join(H, "map", "index.html"), "w", encoding="utf-8").write(html)
print("relevant", len(P), "reviews", len(R), "key papers", len(key), "->", os.path.join("map", "index.html"), "%d KB" % (len(html.encode()) // 1024))
