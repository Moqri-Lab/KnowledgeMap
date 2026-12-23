#!/usr/bin/env python3
"""The variant rule, and the tally behind the 'Mutations or changes studied' column. Writes map/layers/variants.json.

    python3 variants.py        (then python3 build_map.py)

Rule (set by the lab head on 23 December 2026): for the genes whose comparison is a mutation or an isoform (PSEN1,
PSEN2, APP, APOE4), a paper is shown on the map only if it examines a specific, named variant or mutation. 'FAD
mutations' with none named does not count. For the genes whose comparison is less protein against normal (SORL1,
ABCA7, CLU, TREM2) the rule is not applied, because it would leave 1, 1, 0 and 3 papers; for them the column lists how
the gene was changed. Nothing is set by hand: each paper's text is matched against the
patterns below. The layers keep every paper; build_map.py drops the papers this file does not list under "keep".

Where the text comes from:
  PSEN1, PSEN2, APP, CLU, ABCA7   the second reader's `mutation` field (reader2_*.json in the gene's folder)
  SORL1, TREM2                    the paper's title, result lines and key finding (read before that field existed)
  APOE4                           the 'ApoE variable' the readers recorded: kept when it is one isoform against another
A paper that names two variants counts once under each.
"""
import json, glob, os, re, collections
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, "map", "layers")
AA = r"\b[A-Z]\d{2,4}[A-Z]\b"                      # an amino-acid change: letter, position, letter (R47H)
AA3 = r"p\.[A-Z][a-z]{2}\d{2,4}[A-Z][a-z]{2}"      # the same in three-letter form (p.Gly1527Ala)
RS = r"\brs\d{4,}\b"                               # a variant by its rs number
NAMED = {  # label: pattern. Applied first; what they match is not counted again by the general patterns.
 "APP": [("Swedish (K670N/M671L)", r"Swedish|K670N|M671L"), ("London (V717I)", r"London|V717I"), ("V717F", r"V717F"), ("V717G", r"V717G"),
         ("Dutch (E693Q)", r"Dutch|E693Q|E22Q"), ("Italian (E693K)", r"Italian|E693K|E22K"), ("Flemish (A692G)", r"Flemish|A692G|A21G")],
 "PSEN1": [("ΔE9 (exon 9 deleted)", r"ΔE9|Δ ?exon ?9|deltaE9"), ("Δexon 10", r"Δ ?exon ?10"), ("ΔI83/ΔM84", r"ΔI83/ΔM84|ΔI83"), ("ΔT440", r"ΔT440"), ("insR352", r"insR352")],
}
RULE = {"PSEN1", "PSEN2", "APP", "APOE4"}   # genes the variant rule applies to
# For the other genes: how the gene was changed. Knockout also covers deficiency and loss of function; More protein
# covers overexpression, added protein and activating antibodies.
LOSS = [("Knockout", r"knockout|deficien|deletion|\bnull\b|-/-|\bloss\b|without functional"), ("One copy lost", r"heterozyg|\+/-|one cop"),
        ("Knockdown", r"knockdown|siRNA|silenc|depletion|underexpress|lowers canonical"),
        ("More protein", r"overexpress|added|extra |agonist|activating|induces"), ("Engineered mutant", r"-defective|mutant|lacking its|mistargeted")]
def names(text, gene):
    out = []
    for lab, pat in NAMED.get(gene, []):
        if re.search(pat, text, re.I): out.append(lab); text = re.sub(pat, " ", text, flags=re.I)
    seen = set(out)
    for m in re.findall(AA3, text) + re.findall(RS, text) + re.findall(AA, text):
        if m not in seen: seen.add(m); out.append(m)
    return out
out = {}
for g in json.load(open(os.path.join(L, "order.json"))):
    d = json.load(open(os.path.join(L, g + ".json"), encoding="utf-8"))
    outcome = {i for grp in d["groups"] if len(grp) > 2 for i in grp[1]}
    files = glob.glob(os.path.join(H, "..", g.lower() + "_gate", "reader2_*.json"))
    R = {x["pmid"]: x for f in files for x in json.load(open(f, encoding="utf-8"))}
    keep, c, before, after = [], collections.Counter(), 0, 0
    for p in d["P"]:
        if g == "APOE4": nm = ["ε4 against ε3 or ε2"] if d["av"][p[15]] == "ApoE4 against another isoform" else []
        elif R: nm = names(R[str(p[0])]["mutation"], g)
        else: nm = names(" ".join(str(p[i] or "") for i in (4, 11, 13, 19)), g)
        scored = p[10] not in outcome and p[17] in (0, 1); before += scored
        if g not in RULE:   # no rule: keep the paper, and describe how the gene was changed
            text = R[str(p[0])]["mutation"] if R else " ".join(str(p[i] or "") for i in (13, 19))
            nm = [lab for lab, pat in LOSS if re.search(pat, text, re.I)] + ["Named variant: " + n for n in nm]
            keep.append(p[0])
            if scored:
                after += 1
                for n in nm: c[n] += 1
        elif nm:
            keep.append(p[0])
            if scored:
                after += 1
                for n in nm: c[n] += 1
    out[g] = {"kind": "Variants or mutations examined" if g in RULE else "How the gene was changed", "rule": g in RULE, "n": after, "before": before, "keep": keep, "items": sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))}
    print(f"{g}: {before} scored papers -> {after}", out[g]["items"][:8])
json.dump(out, open(os.path.join(L, "variants.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
