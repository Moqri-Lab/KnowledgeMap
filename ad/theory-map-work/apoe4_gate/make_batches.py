#!/usr/bin/env python3
"""Split data/candidates_abstracts.json into reading batches under data/batches/ (research: 62 per batch; reviews: 56)."""
import json, os, random
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "data", "batches"); os.makedirs(B, exist_ok=True)
papers = json.load(open(os.path.join(H, "data", "candidates_abstracts.json")))
for kind, size, tag in (("Research article", 62, "research"), ("Review", 56, "reviews")):
    part = [{k: p[k] for k in ("pmid", "year", "journal", "title", "abstract")} for p in papers if p["type"] == kind]
    random.seed(42); random.shuffle(part)
    for i in range(0, len(part), size):
        json.dump(part[i:i + size], open(os.path.join(B, "%s_in_%02d.json" % (tag, i // size + 1)), "w"), ensure_ascii=False, indent=1)
    print(tag, len(part), "papers in", -(-len(part) // size), "batches")
