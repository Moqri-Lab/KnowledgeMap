#!/usr/bin/env python3
"""Bring the map folder in line with the public site page.

    python3 import_site.py /path/to/KnowledgeMap     (a checkout of Moqri-Lab/KnowledgeMap, pulled)

The site page is one file: a template with every gene's data embedded. This splits it into
  map/template.html          the page without data
  map/layers/<GENE>.json     one gene's data, in the order of the gene switch (map/layers/order.json)
and copies the site's data folder (screened lists, full-text check, exclusion lists) to map/data/.
build_map.py puts template and layers back together into map/index.html."""
import json, os, re, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, "map")
src = os.path.join(sys.argv[1], "ad", "apoe4-amyloid-theory-map")
h = open(os.path.join(src, "index.html"), encoding="utf-8").read()
m = re.search(r"const GENES = (\{.*?\});\n", h, re.S)
genes = json.loads(m.group(1))
open(os.path.join(M, "template.html"), "w", encoding="utf-8").write(h[:m.start(1)] + "/*DATA*/null" + h[m.end(1):])
L = os.path.join(M, "layers"); os.makedirs(L, exist_ok=True)
for g, d in genes.items():
    json.dump(d, open(os.path.join(L, g + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(list(genes), open(os.path.join(L, "order.json"), "w"))
shutil.rmtree(os.path.join(M, "data"), ignore_errors=True); shutil.copytree(os.path.join(src, "data"), os.path.join(M, "data"))
print("imported", ", ".join(f"{g} ({len(d['P'])} papers)" for g, d in genes.items()))
