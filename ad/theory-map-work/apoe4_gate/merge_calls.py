#!/usr/bin/env python3
"""Join the readers' calls to data/candidates.csv and write data/candidates_screened.csv.

Rules for the final call (research articles):
  - first reader says not relevant                      -> not relevant (no second reader)
  - both readers agree                                  -> that call
  - one says direct, the other partial                  -> partial
  - one says partial or direct, the other not relevant  -> the third reader's call
  - rows in manual/call_amendments.csv override the result (each has a stated reason)
  - research papers tagged `Aggregation state` get a `Route split` (Binding / Fibril and plaque formation / Neither) and an
    `APOE4 result` from data/reader_calls/route_split_*_reader.json; the second reader's call stands
  - rows in manual/review_theory_amendments.csv replace a review's list of theories (each has a stated reason)
  - every relevant research paper gets an `Aβ step`, a `Deposition role`, an `ApoE variable` and the map `Route` from
    data/reader_calls/grouping_*reader.json; the second reader's call stands
  - every paper shown on the map gets a `Route verdict` on its route's claim about apoE4, an `ApoE effect` where variants are
    not compared, and a one-line `Route result`, from data/reader_calls/route_verdict_*reader.json; the second reader's call stands
Reviews: both agree -> that call; central vs partial -> partial; otherwise the second reader's call.
System and theory come from the second reader when there is one, otherwise from the first.
"""
import csv, json, os, collections
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "data"); R = os.path.join(D, "reader_calls")
L = lambda n: {str(r["pmid"]): r for r in json.load(open(os.path.join(R, n)))}
first, second, third = L("first_reader.json"), L("second_reader.json"), L("third_reader.json")
rv1, rv2 = L("reviews_first_reader.json"), L("reviews_second_reader.json")
amend = {r["PMID"]: r for r in csv.DictReader(open(os.path.join(H, "manual", "call_amendments.csv"), encoding="utf-8"))}
rows = list(csv.DictReader(open(os.path.join(D, "candidates.csv"), encoding="utf-8-sig")))
NEW = ["Call", "Call note", "First reader call", "Second reader call", "Third reader call", "Design", "System", "Comparison", "Cause",
       "Amyloid measured", "Theory", "Route split", "APOE4 result", "Theories stated", "Review stance", "Key finding", "Read from"]
missing = []
for r in rows:
    p = r["PMID"]; r.update({k: "" for k in NEW})
    if r["Type"] == "Review":
        a, s = rv1.get(p), rv2.get(p)
        if not a: missing.append(p); continue
        call = a["call"]; th, main = [], ""
        if s:
            pair = {a["call"], s["call"]}
            call = a["call"] if len(pair) == 1 else ("partial" if pair == {"central", "partial"} else s["call"])
            th, main = s["theories"], s["main_theory"]; r["Second reader call"] = s["call"]
        r.update({"Call": "review: " + call, "First reader call": a["call"], "Key finding": a["claim"], "Read from": a["basis"]})
        if call != "not relevant": r.update({"Theories stated": "; ".join(th), "Theory": main, "Review stance": a["stance"]})
        continue
    a, s = first.get(p), second.get(p)
    if not a: missing.append(p); continue
    call = a["call"]
    if s:
        pair = {a["call"], s["call"]}
        if len(pair) == 2: call = "partial" if pair == {"direct", "partial"} else third[p]["call"]
        if p in third: r["Third reader call"] = third[p]["call"]
        r["Second reader call"] = s["call"]
    r.update({"First reader call": a["call"], "Key finding": a["key_finding"], "Read from": a["basis"]})
    if call != "not relevant":
        r.update({"Design": a["design"], "System": (s or a).get("system") or a["system"], "Comparison": a["comparison"], "Cause": a["cause"],
                  "Amyloid measured": a["amyloid_measured"], "Theory": (s or a).get("theory") or a["theory"]})
    if p in amend:
        m = amend[p]; call = m["Call"]; r["Call note"] = m["Note"]
        for k in ("System", "Theory", "Amyloid measured"):
            if m[k]: r[k] = m[k]
    r["Call"] = call
byp = {r["PMID"]: r for r in rows}
# Papers tagged `Aggregation state` are split into two routes by a first and a second reader; the second reader's call stands.
sp1, sp2 = L("route_split_first_reader.json"), L("route_split_second_reader.json")
spm = {r["PMID"]: r for r in csv.DictReader(open(os.path.join(H, "manual", "route_split_manual.csv"), encoding="utf-8"))}
for r in rows:
    if r["Call"] in ("direct", "partial") and r["Theory"] == "Aggregation state":
        s = sp2.get(r["PMID"]) or sp1.get(r["PMID"])
        if r["PMID"] in spm: r["Route split"], r["APOE4 result"] = spm[r["PMID"]]["Route split"], spm[r["PMID"]]["APOE4 result"]  # set by hand, with a reason
        elif s: r["Route split"], r["APOE4 result"] = s["route"], s["apoe4_result"]
        else: print("No route split for", r["PMID"])
# Reviews that state `Aggregation state` are split the same way; a review may state both claims. The second reader's list stands.
rs1, rs2 = L("review_split_first_reader.json"), L("review_split_second_reader.json")
for r in rows:
    th = r["Theories stated"].split("; ") if r["Theories stated"] else []
    if r["Call"].startswith("review") and "Aggregation state" in th:
        s = rs2.get(r["PMID"]) or rs1.get(r["PMID"])
        if s and s["claims"]:
            k = th.index("Aggregation state"); th[k:k + 1] = [c for c in ("Binding", "Fibril and plaque formation") if c in s["claims"]]
            r["Theories stated"] = "; ".join(th)
for m in csv.DictReader(open(os.path.join(H, "manual", "review_theory_amendments.csv"), encoding="utf-8")):  # hand-set review theory lists
    byp[m["PMID"]]["Theories stated"] = m["Theories stated"]
# Routes on the map come from a separate reading of every relevant research paper (screening/10 and 11): which step in the
# life of Aβ the paper measures, and what about apoE it varies. The second reader's call stands.
g1, g2 = L("grouping_reader.json"), L("grouping_second_reader.json")
STEP_ROUTE = {"Production": "Production", "Binding": "Binding", "Aggregation in solution": "Aggregation in solution",
              "Uptake and breakdown by cells": "Breakdown by cells", "Breakdown by enzymes": "Breakdown by cells",
              "Receptor transport": "Receptor transport", "Clearance from brain": "Clearance from brain", "Vessel-wall amyloid": "Vessel-wall amyloid"}
for r in rows:
    r.update({"Aβ step": "", "Deposition role": "", "ApoE variable": "", "Route": ""})
    if r["Call"] in ("direct", "partial"):
        g = g2.get(r["PMID"]) or g1.get(r["PMID"])
        if not g: print("No grouping call for", r["PMID"]); continue
        r.update({"Aβ step": g["abeta_step"], "Deposition role": g.get("deposition_role", ""), "ApoE variable": g["apoe_variable"]})
        # A plaque paper is on a route only if it tests how deposits form; plaque load as an outcome tests no step.
        r["Route"] = "Deposit formation" if (g["abeta_step"], g.get("deposition_role")) == ("Deposition in tissue", "Mechanism") else STEP_ROUTE.get(g["abeta_step"], "No step tested")
# Verdict of each paper shown on the map on its route's claim about apoE4 (screening/12 and 13, claims in screening/route_claims.json).
# The second reader's call stands. Papers not on the map have no verdict.
v1, v2 = L("route_verdict_reader.json"), L("route_verdict_second_reader.json")
for r in rows:
    v = v2.get(r["PMID"]) or v1.get(r["PMID"]) or {}
    r.update({"Route verdict": v.get("verdict", ""), "ApoE effect": v.get("apoe_effect", ""), "Route result": v.get("result", "")})
# Removal papers re-cut by where the Aβ goes (screening/14 and 15, claims in screening/exit_claims.json). The second reader's call stands.
# For these papers the exit replaces the earlier removal route, and the verdict is the one given against the exit's claim.
EXIT_ROUTE = {"Cell uptake and breakdown": "Breakdown by cells", "Export to blood": "Export to blood", "Clearance with brain fluid": "Clearance from brain",
              "Vessel-wall deposit": "Vessel-wall amyloid", "None of these": "Other removal step"}
e1, e2 = L("exit_reader.json"), L("exit_second_reader.json")
for r in rows:
    e = e2.get(r["PMID"]) or e1.get(r["PMID"])
    r["Exit identified"] = e["exit_identified"] if e else ""
    if e: r.update({"Route": EXIT_ROUTE[e["exit"]], "Route verdict": e["verdict"], "ApoE effect": e["apoe_effect"], "Route result": e["result"]})
# The deposits claim was shortened to timing and amount (screening/16_deposit_claim_reader.md): direct papers on deposits or vessel-wall
# amyloid were re-judged against it by two readers. That verdict replaces the earlier one.
p1, p2 = L("deposit_claim_reader.json"), L("deposit_claim_second_reader.json")
for r in rows:
    d = p2.get(r["PMID"]) or p1.get(r["PMID"])
    if d:
        r.update({"Route verdict": d["verdict"], "Route result": d["result"]})
        if d["verdict"] != "Not compared": r["ApoE effect"] = ""
        elif not r["ApoE effect"]: r["ApoE effect"] = "Not stated"
with open(os.path.join(D, "candidates_screened.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for k, v in collections.Counter(r["Call"] or "NOT SCREENED" for r in rows).most_common(): print("%-24s %d" % (k, v))
if missing: print("No reader call for:", ", ".join(missing))
