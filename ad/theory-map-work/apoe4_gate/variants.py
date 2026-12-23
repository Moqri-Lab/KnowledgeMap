#!/usr/bin/env python3
"""Tally, for each gene, which mutations or changes the papers on its map studied. Writes map/layers/variants.json.

    python3 variants.py        (then python3 build_map.py)

Only papers on a scored route are counted (support or contradict; deposits, the outcome, are left out), so the numbers
add up to the papers the map shows. A paper that studied two mutations counts once under each. Nothing is set by hand:
each paper's text is matched against the patterns below, and a paper that matches none is counted as 'not named'.

Where the text comes from:
  PSEN1, PSEN2, APP, CLU, ABCA7   the second reader's `mutation` field (reader2_*.json in the gene's folder)
  SORL1, TREM2                    the paper's result line on the map (these lists were read before the field existed)
  APOE4                           the 'ApoE variable' the readers recorded; the comparison is one isoform against another
"""
import json, glob, os, re, collections
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, "map", "layers")
AA = r"\b[A-Z]\d{2,4}[A-Z]\b"   # an amino-acid change written as letter, position, letter
NAMED = {  # label: pattern. Applied before the general amino-acid pattern; a matched change is not counted twice.
 "APP": [("Swedish (K670N/M671L)", r"Swedish|K670N|M671L"), ("London (V717I)", r"London|V717I"), ("V717F", r"V717F"), ("V717G", r"V717G"),
         ("Dutch (E693Q)", r"Dutch|E693Q|E22Q"), ("Italian (E693K)", r"Italian|E693K|E22K"), ("Flemish (A692G)", r"Flemish|A692G|A21G")],
 "PSEN1": [("ΔE9 (exon 9 deleted)", r"ΔE9|Δ ?exon ?9|deltaE9"), ("Δexon 10", r"Δ ?exon ?10"), ("ΔI83/ΔM84", r"ΔI83"), ("ΔT440", r"ΔT440"), ("insR352", r"insR352")],
 "PSEN2": [],
}
# Labels: Knockout also covers deficiency and loss of function; More protein covers overexpression, added protein and activating antibodies.
LOSS = [("Knockout", r"knockout|deficien|deletion|\bnull\b|-/-|\bloss\b|without functional"),
        ("One copy lost", r"heterozyg|\+/-|one cop"),
        ("Knockdown", r"knockdown|siRNA|silenc|depletion|underexpress|lowers canonical"),
        ("More protein", r"overexpress|added|extra |agonist|activating|induces"),
        ("Engineered mutant", r"-defective|mutant|lacking its|mistargeted"),
        ("Risk variant", r"variant|" + AA)]
def tally(texts, rules, aa):
    c = collections.Counter()
    for t in texts:
        hit = set()
        for lab, pat in rules:
            if re.search(pat, t, re.I if not aa else 0) or (aa and re.search(pat, t, re.I)): hit.add(lab); t = re.sub(pat, " ", t, flags=re.I) if aa else t
        if aa: hit |= set(re.findall(AA, t))
        for h in hit or {"not named"}: c[h] += 1
    return c
out = {}
for g in json.load(open(os.path.join(L, "order.json"))):
    d = json.load(open(os.path.join(L, g + ".json"), encoding="utf-8"))
    outcome = {i for grp in d["groups"] if len(grp) > 2 for i in grp[1]}
    P = [p for p in d["P"] if p[10] not in outcome and p[17] in (0, 1)]
    if g == "APOE4":
        c = collections.Counter({"ApoE4 against another isoform": "ε4 against ε3 or ε2"}.get(d["av"][p[15]], d["av"][p[15]]) for p in P); kind = "What the papers varied"
    elif g in NAMED:
        R = {x["pmid"]: x for f in glob.glob(os.path.join(H, "..", g.lower() + "_gate", "reader2_*.json")) for x in json.load(open(f, encoding="utf-8"))}
        c = tally([R[str(p[0])]["mutation"] for p in P], NAMED[g], True); kind = "Mutations covered"
    else:
        f = glob.glob(os.path.join(H, "..", g.lower() + "_gate", "reader2_*.json"))
        if f:
            R = {x["pmid"]: x for ff in f for x in json.load(open(ff, encoding="utf-8"))}; texts = [R[str(p[0])]["mutation"] for p in P]
        else: texts = [p[19] or p[13] or "" for p in P]
        c = tally(texts, LOSS, False); kind = "How the gene was changed"
        named = sorted(set(re.findall(AA, " ".join(texts))))   # variants the result lines name, shown beside the label
        if named and "Risk variant" in c: c["Risk variant (" + ", ".join(named) + ")"] = c.pop("Risk variant")
    out[g] = {"kind": kind, "n": len(P), "items": sorted(c.items(), key=lambda kv: (kv[0] == "not named", -kv[1], kv[0]))}
    print(g, len(P), out[g]["items"])
json.dump(out, open(os.path.join(L, "variants.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
