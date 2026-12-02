import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
order = [("pku","PKU"),("fh","Familial hypercholesterolemia"),("gaucher","Gaucher"),("sma","SMA")]
data = {}
for slug, short in order:
    p = os.path.join(D, slug, "kg_v01.json")
    if os.path.exists(p):
        try: data[slug] = {"short": short, "kg": json.load(open(p))}
        except Exception as e: print("skip", slug, e)
p = os.path.join(D, "sickle_cell_kg.json")
if os.path.exists(p): data["scd"] = {"short": "Sickle cell (reference)", "kg": json.load(open(p))}
tpl = open(os.path.join(D, "viewer_template.html")).read()
out = tpl.replace("/*DATA*/{}", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, "solved_disease_graphs.html")
open(dst, "w").write(out); print("built", list(data), dst)
