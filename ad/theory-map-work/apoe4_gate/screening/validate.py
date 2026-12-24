import json, sys
V=dict(call={"direct","partial","not relevant"},design={"Experiment","Observation","Not stated"},
 system={"Test tube","Cells","Animal","Human tissue","Living people","Not stated"},
 comparison={"APOE4 vs another isoform","Another APOE variant","ApoE changed","None"},
 cause={"Manipulated","Measured alongside","Not examined"},amyloid_measured={"Yes","No"},
 theory={"Aggregation state","Lipidation","Receptor or HSPG","ApoE dose","Microglial or lysosomal","Peripheral or vascular","Abeta production","None or unclear"},
 basis={"abstract","title only"})
i=json.load(open(sys.argv[1])); o=json.load(open(sys.argv[2])); err=[]
if [x["pmid"] for x in i]!=[str(x.get("pmid")) for x in o]: err.append("pmids differ from input (missing, extra or out of order): expected %d got %d"%(len(i),len(o)))
for x in o:
    for k,vals in V.items():
        if x.get(k) not in vals: err.append(f"{x.get('pmid')}: bad {k}: {x.get(k)!r}")
    kf=x.get("key_finding","")
    if not kf or len(kf.split())>34: err.append(f"{x.get('pmid')}: key_finding missing or too long")
print("OK" if not err else "\n".join(err[:40]))
