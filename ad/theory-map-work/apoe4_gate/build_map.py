#!/usr/bin/env python3
"""Write map/index.html: the page template with every gene's layer embedded.

    python3 build_map.py

Layers are map/layers/<GENE>.json, in the order given by map/layers/order.json. The first is the gene shown on opening.
The map folder (index.html and data/) is what goes on the site, unchanged."""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, "map"); L = os.path.join(M, "layers")
order = json.load(open(os.path.join(L, "order.json")))
GENES = {g: json.load(open(os.path.join(L, g + ".json"), encoding="utf-8")) for g in order}

def four_routes(d):
    """The layers keep six steps. The page shows four routes: the two exits (to blood, via brain fluid) are one route,
    'Less Aβ clearance', the labels are parallel, and there are no group headings. A paper's exit is still in the data table and in its step field."""
    assert d["tkeys"][:6] == ["Aggregation in solution", "Export to blood", "Deposit formation", "Production", "Breakdown by cells", "Clearance from brain"], d["tkeys"]
    for p in d["P"]:
        if p[10] == 5: p[10] = 1
        elif p[10] == 6: p[10] = 5
    th = d["theories"]
    th[0][0], th[4][0] = "More Aβ aggregation", "Less Aβ breakdown"
    th[1] = ["Less Aβ clearance", "Aβ leaves the brain more slowly: across the blood-brain barrier to blood, or out with the brain's fluid, along vessels and into the spinal fluid. Papers here measure transport across the barrier or how fast Aβ leaves the brain"]
    del th[5]
    c = d["claims"]; blood, fluid = c.get("Export to blood", ""), c.get("Clearance from brain", "")
    c["Clearance"] = (blood + " Or: " + fluid) if blood and fluid else blood or fluid
    d["tkeys"][1] = "Clearance"; del d["tkeys"][5]; del d["slots"][5]
    d["groups"] = [["", [3]], ["", [0]], ["", [4]], ["", [1]]] + [g for g in d["groups"] if len(g) > 2]  # four plain routes, no group headings; the outcome group (deposits) is kept, unshown
    return d

GENES = {g: four_routes(d) for g, d in GENES.items()}
VAR = json.load(open(os.path.join(L, "variants.json"), encoding="utf-8"))   # written by ../gate/rules.py variants
import copy
for g in list(GENES):   # a gene shown as two rows (the rule is SPLIT in ../gate/rules.py; the wording is "split" in the gene's cfg.json)
    sp = json.load(open(os.path.join(H, "..", g.lower() + "_gate", "cfg.json"), encoding="utf-8")).get("split") if os.path.exists(os.path.join(H, "..", g.lower() + "_gate", "cfg.json")) else None
    if not sp: continue
    new = {}
    for k, d in GENES.items():
        if k != g: new[k] = d; continue
        for name, w in sp.items():
            e = copy.deepcopy(d); e["gene"].update(w["gene"]); e["phases"] = w["phases"]; new[name] = e
    GENES = new
for g, d in GENES.items():
    d["variants"] = v = VAR.get(g)
    if v and v.get("rule"):   # the variant rule: only papers that examine a named variant or mutation are shown
        keep = set(v["keep"]); d["P"] = [p for p in d["P"] if p[0] in keep]; d["key"] = [k for k in d.get("key", []) if k in keep]
        ids = {str(p[0]) for p in d["P"] + d.get("LM", [])}   # links between papers: drop those that point at a paper no longer shown
        d["links"] = {k: [l for l in ls if str(l[1]) in ids] for k, ls in d.get("links", {}).items() if str(k) in ids}
        if d.get("method"):   # a layer's own method text was written before this rule: give the count now shown and state the rule
            shown = sum(1 for p in d["P"] if p[10] != 2)
            m, k = re.subn(r"the map shows the \d+", "the map shows " + str(shown) + ": the ones", d["method"]); assert k == 1, g
            extra = ("<p><b>Two APP rows.</b> " + html.escape(d["gene"]["note"]) + "</p>" if d["gene"].get("note") else "") + (
                "<p><b>Specific changes only.</b> A paper is shown only if it examines a specific change to the gene: a named variant or mutation, "
                "or a named kind of manipulation (knockout, knockdown, more protein and the like); " + str(v["before"] - v["n"]) +
                " papers that would otherwise score a route are left out because none is named. They are in the data table.</p>")
            i = m.index("<p><b>What is shown.</b>"); d["method"] = m[:i] + extra + m[i:]
for g, d in GENES.items():   # the tau column: a separate reading per gene (../gate/build_tau.py), attached where it exists
    f = os.path.join(L, "tau_" + g + ".json")
    if os.path.exists(f): d["tau"] = json.load(open(f, encoding="utf-8"))
f = os.path.join(L, "strongest.json")   # the strongest supporting paper of each route, picked by two readers (../gate/build_strongest.py)
if os.path.exists(f):
    for k, v in json.load(open(f, encoding="utf-8")).items():
        g, r = k.split("|")
        if g in GENES and any(str(p[0]) == v["pmid"] and str(p[10]) == r and p[17] == 0 for p in GENES[g]["P"]): GENES[g].setdefault("strong", {})[r] = [v["pmid"], v["why"], v["candidates"]]
# One table of every screened paper, all genes and both questions: data/all_screened_papers.csv, made from the per-gene tables.
import csv, glob
FILE = {"APOE4": "candidates_screened.csv"}; rows = []
for g in sorted(k for k in GENES if k != "APPAB"):
    onmap = {str(p[0]) for k in (g, "APPAB" if g == "APP" else g) for p in GENES[k]["P"] if p[17] < 2 and not any(len(gr) > 2 and gr[2] and p[10] in gr[1] for gr in GENES[k]["groups"])}   # the outcome group (deposits) is not shown
    f = os.path.join(M, "data", FILE.get(g, g.lower() + "_candidates_screened.csv"))
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        rows.append(["APOE" if g == "APOE4" else g, "Amyloid", r["PMID"], r["First author"], r["Year"], r["Journal"], r["Title"], r["Call"], r["System"], r["Route"], r["Route verdict"], r["Route result"], r["Key finding"], r.get("Mutation studied", ""), "yes" if r["PMID"] in onmap else "no", r.get("Second reader changed", ""), r["PubMed link"]])
    f = os.path.join(M, "data", g.lower() + "_tau_candidates_screened.csv")
    if os.path.exists(f):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            rows.append(["APOE" if g == "APOE4" else g, "Tau", r["PMID"], r["First author"], r["Year"], r["Journal"], r["Title"], r["Call"], r["System"], r["Tau measure"], r["Verdict on the tau claim"], r["Result"], r["Finding"], r["How the gene was changed"], r["Counted in the column"], r["Changed by second reader"], r["PubMed link"]])
w = csv.writer(open(os.path.join(M, "data", "all_screened_papers.csv"), "w", newline="", encoding="utf-8-sig"))
w.writerow(["Gene", "Question", "PMID", "First author", "Year", "Journal", "Title", "Call", "System", "Route or tau measure", "Verdict on the claim", "Result", "Finding", "How the gene was changed", "Counted on the page", "Changed by second reader", "PubMed link"]); w.writerows(rows)
print("all_screened_papers.csv:", len(rows), "rows")
for d in GENES.values():   # one spelling of the peptide in the finding lines
    for p in d["P"]:
        if isinstance(p[11], str): p[11] = p[11].replace("Abeta", "Aβ")
t = open(os.path.join(M, "template.html"), encoding="utf-8").read()
assert t.count("/*DATA*/null") == 1
# Totals shown under the title, counted from the working folders: distinct papers found by the searches (amyloid and tau, all
# genes), distinct abstracts read by the two readers (papers left after the entry and journal rules), and papers read in full.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); found, read = set(), set()
for g in json.load(open(os.path.join(M, "layers", "order.json"))):
    for suf in ("_gate", "_tau_gate"):
        d = os.path.join(ROOT, g.lower() + suf)
        if not os.path.exists(os.path.join(d, "raw.json")): continue
        found |= {str(r["pmid"]) for r in json.load(open(os.path.join(d, "raw.json"), encoding="utf-8"))}
        x = {str(r["pmid"]) for r in json.load(open(os.path.join(d, "excluded_journal.json"), encoding="utf-8"))["excluded"]} if os.path.exists(os.path.join(d, "excluded_journal.json")) else set()
        read |= {str(r["pmid"]) for r in json.load(open(os.path.join(d, "entry.json"), encoding="utf-8"))["kept"]} - x
full = len({p[0] for d in GENES.values() for p in d["P"]   # papers shown on the map whose entry rests on the full text
           if d.get("basis", {}).get(p[0], [None, None])[2:3] == ["full"]})
sel = len({r[2] for r in rows if r[14] == "yes"})   # papers counted on the page as support or contradiction, each once
TOT = "<b>{:,}</b> papers screened · <b>{:,}</b> abstracts read by two readers · <b>{:,}</b> papers selected · <b>{:,}</b> papers read in full".format(len(found), len(read), sel, full)
assert t.count("<!--TOTALS-->") == 1; t = t.replace("<!--TOTALS-->", TOT); print("totals:", len(found), len(read), full)
out = t.replace("/*DATA*/null", json.dumps(GENES, ensure_ascii=False).replace("</", "<\\/"))  # "</" is escaped so the data cannot close the script tag
open(os.path.join(M, "index.html"), "w", encoding="utf-8").write(out)
print(", ".join(f"{g} {len(d['P'])}" for g, d in GENES.items()), "->", "map/index.html", len(out.encode()) // 1024, "KB")
