#!/usr/bin/env python3
"""Write map/index.html: the page template with every gene's layer embedded.

    python3 build_map.py

Layers are map/layers/<GENE>.json, in the order given by map/layers/order.json. The first is the gene shown on opening.
The map folder (index.html and data/) is what goes on the site, unchanged."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, "map"); L = os.path.join(M, "layers")
order = json.load(open(os.path.join(L, "order.json")))
GENES = {g: json.load(open(os.path.join(L, g + ".json"), encoding="utf-8")) for g in order}
t = open(os.path.join(M, "template.html"), encoding="utf-8").read()
assert t.count("/*DATA*/null") == 1
out = t.replace("/*DATA*/null", json.dumps(GENES, ensure_ascii=False).replace("</", "<\\/"))  # "</" is escaped so the data cannot close the script tag
open(os.path.join(M, "index.html"), "w", encoding="utf-8").write(out)
print(", ".join(f"{g} {len(d['P'])}" for g, d in GENES.items()), "->", "map/index.html", len(out.encode()) // 1024, "KB")
