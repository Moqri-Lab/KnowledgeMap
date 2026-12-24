#!/usr/bin/env python3
"""Write data/candidates_screened.csv: the gate's list with the readers' calls. The second reader's call stands.
If the deposits claim was re-judged (data/reader_calls/deposit_claim_*reader.json), that verdict replaces the first one for those papers."""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "data"); RC = os.path.join(D, "reader_calls")
L = lambda n: {x["pmid"]: x for x in json.load(open(os.path.join(RC, n), encoding="utf-8"))} if os.path.exists(os.path.join(RC, n)) else {}
first, second = L("reader.json"), L("second_reader.json")
d1, d2 = L("deposit_claim_reader.json"), L("deposit_claim_second_reader.json")
rows = list(csv.DictReader(open(os.path.join(D, "candidates.csv"), encoding="utf-8-sig")))
for r in rows:
    x = second.get(r["PMID"]) or first[r["PMID"]]
    r.update({"Call": x["call"], "System": x["system"], "Route": x["route"], "Route verdict": x["verdict"], "Route result": x["result"], "Key finding": x["finding"],
              "Second reader changed": "" if x.get("agree", True) else x.get("reason", "")})
    if "response" in x: r["Microglial response"] = x["response"]
    d = d2.get(r["PMID"]) or d1.get(r["PMID"])
    if d and r["Route"] == "Deposit formation": r.update({"Route verdict": d["verdict"], "Route result": d["result"]})
w = csv.DictWriter(open(os.path.join(D, "candidates_screened.csv"), "w", newline="", encoding="utf-8-sig"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), "papers ->", "data/candidates_screened.csv")
