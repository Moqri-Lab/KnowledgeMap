import json, sys
T={"Aggregation state","Lipidation","Receptor or HSPG","ApoE dose","Microglial or lysosomal","Peripheral or vascular","Abeta production","Clearance, unspecified","Other"}
i=json.load(open(sys.argv[1])); o=json.load(open(sys.argv[2])); err=[]
if [x["pmid"] for x in i]!=[str(x.get("pmid")) for x in o]: err.append("pmids differ from input: expected %d got %d"%(len(i),len(o)))
for x in o:
    p=x.get("pmid")
    if x.get("call") not in {"central","partial","not relevant"}: err.append(f"{p}: bad call")
    if not isinstance(x.get("theories"),list) or set(x.get("theories") or [])-T: err.append(f"{p}: bad theories")
    if x.get("call")!="not relevant" and not x.get("theories"): err.append(f"{p}: relevant but no theories")
    if x.get("main_theory") not in T|{"None or unclear"}: err.append(f"{p}: bad main_theory")
    if x.get("stance") not in {"Argues for one account","Surveys several","Not stated"}: err.append(f"{p}: bad stance")
    if x.get("basis") not in {"abstract","title only"}: err.append(f"{p}: bad basis")
    c=x.get("claim","")
    if not c or len(c.split())>34: err.append(f"{p}: claim missing or too long")
print("OK" if not err else "\n".join(err[:40]))
