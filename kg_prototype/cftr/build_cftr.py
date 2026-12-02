"""Build cftr_kg.json (same schema as ../sickle_cell_kg.json, plus per-evidence cls/rescue
so each link's 'solved' score is computed from its evidence, never typed)."""
import json, os
E = lambda i,pmid,cite,sys_,finding,cls,rescue=False: dict(id=i,pmid=pmid,cite=cite,sys=sys_,finding=finding,cls=cls,rescue=rescue,panel="not extracted")
ev = [
E("E1","2475911","Riordan et al. 1989, Science","cDNA cloning from sweat gland and airway","Cloned the CF gene; its product, CFTR, is a membrane protein with two nucleotide-binding domains and a regulatory domain.",1),
E("E2","2570460","Kerem et al. 1989, Science","Haplotype analysis of CF chromosomes","A 3-bp deletion removing Phe508 (F508del) is on about 70% of CF chromosomes and on none of the normal ones.",1),
E("E3","1699669","Cheng et al. 1990, Cell","Heterologous expression of mutant CFTR","F508del and several other mutants never mature past the ER (no complex glycosylation): defective processing is the basis of most CF.",1),
E("E4","7686820","Welsh and Smith 1993, Cell","Review of mutant channel studies","Groups CFTR mutations into classes by how they fail: no protein (I), misprocessing (II), defective regulation/gating (III), reduced conductance (IV).",2),
E("E5","26823392","Veit et al. 2016, Mol Biol Cell","Review and reclassification","Expands the classes to include reduced synthesis (V) and peripheral instability (VI), and notes many alleles (F508del included) fall in several classes at once.",2),
E("E6","1712984","Anderson et al. 1991, Science","Site-directed mutants in transfected cells","Mutating charged residues in the membrane spans changes anion selectivity: CFTR itself is the chloride channel.",1),
E("E7","6823316","Quinton 1983, Nature","Microperfused sweat ducts from patients","CF sweat ducts are impermeable to chloride, explaining salty sweat.",1),
E("E8","1699126","Rich et al. 1990, Nature","CF airway epithelial cells, CFTR cDNA","Expressing normal CFTR restores cAMP-activated chloride current in CF airway cells.",1,True),
E("E9","1698126","Drumm et al. 1990, Cell","CF pancreatic cells, retroviral CFTR","Retroviral gene transfer of CFTR corrects the cAMP-regulated chloride defect.",1,True),
E("E10","7680769","Sheppard et al. 1993, Nature","Single-channel recording of mild-disease mutants","R117H, R334W and R347P channels reach the membrane but conduct less chloride: altered pore properties, milder disease.",1),
E("E11","10419506","Haardt et al. 1999, J Biol Chem","C-terminal truncation mutants","Truncations reach the surface and function but are removed from it much faster: unstable at the membrane (class VI).",1),
E("E12","7691813","Lukacs et al. 1993, J Biol Chem","Rescued F508del at the plasma membrane","Even when rescued to the surface, F508del CFTR is less stable than wild type.",1),
E("E13","1722027","Dalemans et al. 1991, Nature","Single channels of F508del CFTR","F508del channels that reach the membrane open less often: F508del also has a gating defect.",1),
E("E14","7739684","Chillon et al. 1995, NEJM","Men with congenital absence of the vas deferens","Most carry CFTR mutations, often a severe allele with the 5T splicing variant that lowers normal CFTR mRNA.",2),
E("E15","11242048","Choi et al. 2001, Nature","Mutant CFTR in cells, pancreatic genotype","Mutations seen in pancreatic insufficiency lose CFTR-dependent HCO3- transport; some keep Cl- transport. Bicarbonate loss tracks pancreatic disease. (PMID to re-check)",1),
E("E16","19726884","Garcia, Yang and Quinton 2009, J Clin Invest","CF mouse intestine","Mucus released from CF intestine stays aggregated; adding bicarbonate restores normal mucus release.",1,True),
E("E17","22763554","Pezzulo et al. 2012, Nature","Newborn CF pigs","CF airway surface liquid is more acidic and kills bacteria poorly; raising pH restores killing.",1,True),
E("E18","26823428","Shah et al. 2016, Science","CF mice expressing ATP12A","CF mice lack the airway acid pump ATP12A; adding it acidifies airways and creates CF-like host-defense defects.",1),
E("E19","9875854","Matsui et al. 1998, Cell","Cultured CF airway epithelia","Periciliary liquid is depleted in CF cultures (not abnormal salt content), stopping mucus transport. The depletion hypothesis is contested by CF pig data (E46).",1),
E("E20","7543698","Stutts et al. 1995, Science","Cells expressing ENaC with or without CFTR","CFTR inhibits ENaC when activated by cAMP; without CFTR sodium absorption rises.",2),
E("E21","15077107","Mall et al. 2004, Nat Med","Mice overexpressing beta-ENaC in airways","Raised sodium absorption alone depletes airway liquid and produces CF-like mucus plugging and inflammation.",2),
E("E22","18818360","Rogers et al. 2008, Science","CFTR-null pigs","CF pigs have meconium ileus (100%), pancreatic destruction and other features of human CF at birth.",1),
E("E23","20427821","Stoltz et al. 2010, Sci Transl Med","CF pigs from birth","Lungs are uninflamed at birth but fail to clear bacteria, and develop CF lung disease over months.",1),
E("E24","25124441","Hoegger et al. 2014, Science","CF piglet airways","Mucus strands stay anchored to submucosal gland ducts and fail to detach, impairing mucociliary transport.",1),
E("E25","1376016","Kristidis et al. 1992, Am J Hum Genet","Genotyped patients, pancreatic status","Pancreatic function is set by the milder of the two alleles: one mild (class IV/V-type) allele preserves pancreatic sufficiency.",2),
E("E26","2233932","Kerem et al. 1990, NEJM","Patients by F508del status","F508del homozygotes are nearly all pancreatic insufficient and diagnosed earlier than other genotypes.",2),
E("E27","14534336","Wilschanski et al. 2003, NEJM","Patients with stop mutations, topical gentamicin","Gentamicin read through stop codons and partly restored CFTR chloride transport in nasal epithelium.",2,True),
E("E28","24836205","Kerem et al. 2014, Lancet Respir Med","Phase 3, ataluren in nonsense-mutation CF","Ataluren did not significantly improve FEV1 overall; a later trial also failed and development stopped.",2),
E("E29","19846789","Van Goor et al. 2009, PNAS","Primary CF airway epithelia","Ivacaftor (VX-770) raises channel open probability of G551D and F508del CFTR and restores fluid transport.",1,True),
E("E30","21083385","Accurso et al. 2010, NEJM","Phase 2, G551D patients","Ivacaftor lowered sweat chloride and raised nasal potential difference and FEV1.",1,True),
E("E31","22047557","Ramsey et al. 2011, NEJM","Phase 3, G551D patients","Ivacaftor improved FEV1 by about 10 points, cut exacerbations, lowered sweat chloride to near the diagnostic threshold.",1,True),
E("E32","26070913","Moss et al. 2015, Lancet Respir Med","Phase 3, R117H patients","Ivacaftor lowered sweat chloride in R117H (class IV) patients; FEV1 benefit only in adults.",1,True),
E("E33","21976485","Van Goor et al. 2011, PNAS","CF bronchial epithelia","Lumacaftor (VX-809) raises mature F508del CFTR and chloride transport, more with ivacaftor added.",1,True),
E("E34","25981758","Wainwright et al. 2015, NEJM","Phase 3, F508del homozygotes","Lumacaftor-ivacaftor gave modest FEV1 gains (about 3 points) and fewer exacerbations.",1,True),
E("E35","29099344","Taylor-Cousar et al. 2017, NEJM","Phase 3, F508del homozygotes","Tezacaftor-ivacaftor improved FEV1 by about 4 points with fewer side effects than lumacaftor.",1,True),
E("E36","29099333","Rowe et al. 2017, NEJM","Phase 3, residual-function heterozygotes","Tezacaftor-ivacaftor and ivacaftor alone improved FEV1 in patients with one residual-function (class IV/V-type) allele.",1,True),
E("E37","30334692","Keating et al. 2018, NEJM","Phase 2, elexacaftor triple","Adding elexacaftor (VX-445) to tezacaftor-ivacaftor raised FEV1 by up to about 14 points even with one F508del allele.",1,True),
E("E38","31697873","Middleton et al. 2019, NEJM","Phase 3, F508del/minimal function","Elexacaftor-tezacaftor-ivacaftor improved FEV1 by 14 points, cut sweat chloride by 42 mmol/L and exacerbations by 63%.",1,True),
E("E39","31679946","Heijerman et al. 2019, Lancet","Phase 3, F508del homozygotes","Triple combination beat tezacaftor-ivacaftor by 10 FEV1 points and 45 mmol/L sweat chloride.",1,True),
E("E40","34995514","Fiedorczuk and Chen 2022, Cell","Cryo-EM of F508del CFTR with correctors","Lumacaftor and tezacaftor bind the same pocket in the first membrane domain and stabilise it early in folding (type I correctors).",1),
E("E41","36264792","Fiedorczuk and Chen 2022, Science","Cryo-EM of F508del CFTR with Trikafta","Elexacaftor binds a distinct site and the three drugs act at three sites, explaining their synergy.",1),
E("E42","28340353","Liu et al. 2017, Cell","Cryo-EM of human CFTR","Structure of human CFTR maps disease mutations onto domain interfaces and the gate.",2),
E("E43","23727931","Dekkers et al. 2013, Nat Med","Patient rectal organoids","Forskolin-induced swelling measures CFTR function per patient and predicts modulator response.",2,True),
E("E44","26149841","Alton et al. 2015, Lancet Respir Med","Phase 2b nebulised non-viral CFTR gene therapy","Monthly CFTR gene therapy gave a small, significant stabilisation of FEV1 versus placebo; not clinically adopted.",1,True),
E("E45","24973281","Boyle et al. 2014, Lancet Respir Med","Phase 2, lumacaftor plus ivacaftor","Combination lowered sweat chloride and improved FEV1 in F508del homozygotes; lumacaftor alone had little effect on lung function.",1,True),
E("E46","25124441","Hoegger et al. 2014, Science","CF piglet airways","Counter-evidence: in CF piglets, impaired mucociliary transport was not due to periciliary liquid depletion but to mucus strands tethered to gland ducts.",1),
]
ev[-1]["agrees"]=False
# entities: x,y laid out in the page by lvl; row = order within level
ent = [
# level 0: variant classes (grouping many variants)
dict(id="c1",type="VariantClass",label="Class I: no protein",sub="nonsense, frameshift, canonical splice",examples="G542X, W1282X, R553X, 621+1G>T",ids=["HGNC:1884"],lvl=0,row=0),
dict(id="c2",type="VariantClass",label="Class II: misfolded",sub="trafficking defect",examples="F508del (about 85% of patients carry one), N1303K, I507del",ids=["HGNC:1884","dbSNP:rs113993960"],lvl=0,row=1),
dict(id="c3",type="VariantClass",label="Class III: gating",sub="channel at surface, will not open",examples="G551D, S549N, G1244E, G178R",ids=["HGNC:1884","dbSNP:rs75527207"],lvl=0,row=2),
dict(id="c4",type="VariantClass",label="Class IV: conductance",sub="open pore passes less anion",examples="R117H, R334W, R347P",ids=["HGNC:1884","dbSNP:rs78655421"],lvl=0,row=3),
dict(id="c5",type="VariantClass",label="Class V: too little",sub="leaky splicing or promoter",examples="3849+10kbC>T, 2789+5G>A, A455E, polyT 5T",ids=["HGNC:1884"],lvl=0,row=4),
dict(id="c6",type="VariantClass",label="Class VI: unstable",sub="cleared fast from surface",examples="C-terminal truncations (e.g. Q1412X); rescued F508del",ids=["HGNC:1884"],lvl=0,row=5),
# level 1: gene-product states
dict(id="p1",type="GeneProductState",label="No full-length CFTR",sub="truncated mRNA decayed",ids=["HGNC:1884"],lvl=1,row=0),
dict(id="p2",type="GeneProductState",label="CFTR stuck in ER, degraded",sub="NBD1/MSD1 folding fails",ids=["HGNC:1884","GO:0036503"],lvl=1,row=1),
dict(id="p3",type="GeneProductState",label="CFTR at surface, gate shut",sub="low open probability",ids=["HGNC:1884"],lvl=1,row=2),
dict(id="p4",type="GeneProductState",label="CFTR pore narrowed",sub="low single-channel current",ids=["HGNC:1884"],lvl=1,row=3),
dict(id="p5",type="GeneProductState",label="Less normal CFTR made",sub="some correct transcript",ids=["HGNC:1884"],lvl=1,row=4),
dict(id="p6",type="GeneProductState",label="CFTR short-lived at surface",sub="fast endocytic removal",ids=["HGNC:1884"],lvl=1,row=5),
# level 2: shared bottleneck
dict(id="m",type="MolecularProcess",label="Low apical CFTR anion current",sub="shared bottleneck of all six classes",ids=["GO:0005254"],lvl=2,row=2.5),
# level 3: ion transport
dict(id="t1",type="MolecularProcess",label="Chloride secretion lost",sub="and sweat-duct Cl- reabsorption",ids=["GO:1902476"],lvl=3,row=1),
dict(id="t2",type="MolecularProcess",label="Bicarbonate secretion lost",sub="HCO3- via CFTR",ids=["GO:0015701"],lvl=3,row=2.6),
dict(id="t3",type="MolecularProcess",label="Sodium absorption up (ENaC)",sub="CFTR no longer restrains ENaC",ids=["GO:0035725"],lvl=3,row=4.2),
# level 4: tissue/cell phenotypes
dict(id="x1",type="CellularPhenotype",label="Airway surface acidified",sub="antimicrobials work poorly",ids=[],lvl=4,row=0.6),
dict(id="x2",type="CellularPhenotype",label="Mucus thick, fails to detach",sub="mucins do not unfold",ids=["GO:0070254"],lvl=4,row=1.8),
dict(id="x3",type="CellularPhenotype",label="Airway liquid depleted",sub="periciliary layer collapses",ids=[],lvl=4,row=3.0),
dict(id="x4",type="CellularPhenotype",label="Ducts plug in pancreas, gut, vas",sub="protein-rich, acidic secretions",ids=[],lvl=4,row=4.2),
dict(id="x5",type="CellularPhenotype",label="Sweat duct keeps salt",sub="Cl- not reabsorbed",ids=[],lvl=4,row=5.4),
# level 5: phenotypes
dict(id="h1",type="Phenotype",label="Chronic airway infection",sub="Pseudomonas, bronchiectasis",ids=["HP:0002110"],lvl=5,row=1),
dict(id="h2",type="Phenotype",label="Pancreatic insufficiency",sub="also CF-related diabetes",ids=["HP:0001738"],lvl=5,row=2.4),
dict(id="h3",type="Phenotype",label="Meconium ileus",sub="neonatal bowel obstruction",ids=["HP:0004401"],lvl=5,row=3.5),
dict(id="h4",type="Phenotype",label="Male infertility (CBAVD)",sub="absent vas deferens",ids=["HP:0012873"],lvl=5,row=4.5),
dict(id="h5",type="Phenotype",label="High sweat chloride",sub="diagnostic test",ids=["HP:0012236"],lvl=5,row=5.5),
dict(id="d",type="Disease",label="Cystic fibrosis",sub="autosomal recessive, about 2,100 CFTR variants",ids=["MONDO:0009061"],lvl=6,row=3),
# interventions (row 6+ under their target column)
dict(id="rt",type="Intervention",label="Read-through (ataluren, gentamicin)",sub="ribosome skips the stop codon",ids=[],drug="failed",at="p1"),
dict(id="cor",type="Intervention",label="Correctors: lumacaftor, tezacaftor",sub="type I, stabilise MSD1",ids=["CHEBI:90951"],drug="approved",at="p2"),
dict(id="elx",type="Intervention",label="Elexacaftor (with tez + iva = Trikafta)",sub="type III corrector + potentiator",ids=[],drug="approved",at="p2"),
dict(id="iva",type="Intervention",label="Ivacaftor (Kalydeco)",sub="potentiator, holds gate open",ids=["CHEBI:66901"],drug="approved",at="p3"),
dict(id="gt",type="Intervention",label="CFTR gene transfer",sub="adds a normal copy",ids=[],drug="experimental",at="m"),
]
L=[]
def link(s,o,pred,dir_,status,evs): L.append(dict(id=f"L{len(L)+1}",s=s,o=o,pred=pred,dir=dir_,status=status,ev=evs))
link("c1","p1","causes","down","established",["E4","E5","E27"])
link("c2","p2","causes","altered","established",["E2","E3","E40"])
link("c3","p3","causes","down","established",["E4","E29"])
link("c4","p4","causes","down","established",["E10"])
link("c5","p5","causes","down","established",["E5","E14"])
link("c6","p6","causes","down","established",["E11","E12"])
link("c2","p3","also causes","down","established",["E13"])
link("c2","p6","also causes","down","established",["E12"])
for p,e in [("p1",["E8","E9"]),("p2",["E3","E8"]),("p3",["E29","E31"]),("p4",["E10","E32"]),("p5",["E36"]),("p6",["E11"])]:
    link(p,"m","lowers","down","established",e)
link("m","t1","causes","down","established",["E6","E7","E8"])
link("m","t2","causes","down","established",["E15","E16"])
link("m","t3","raises","up","contested",["E20"])
link("t2","x1","causes","up","established",["E17","E18"])
link("t2","x2","causes","up","established",["E16","E24"])
link("t1","x2","contributes to","up","supported",["E24"])
link("t1","x3","contributes to","up","contested",["E19","E46"])
link("t3","x3","causes","up","contested",["E21","E46"])
link("t1","x4","contributes to","up","supported",["E22","E25"])
link("t2","x4","causes","up","supported",["E15","E25"])
link("t1","x5","causes","up","established",["E7"])
link("x1","h1","causes","up","supported",["E17","E23"])
link("x2","h1","causes","up","supported",["E24","E23"])
link("x3","h1","contributes to","up","contested",["E19","E21","E46"])
link("x4","h2","causes","up","established",["E22","E26","E25"])
link("x4","h3","causes","up","established",["E22"])
link("x4","h4","causes","up","supported",["E14"])
link("x5","h5","causes","up","established",["E7","E31"])
for h,e in [("h1",["E31"]),("h2",["E26"]),("h3",["E22"]),("h4",["E14"]),("h5",["E7"])]:
    link(h,"d","part of","","established",e)
# drugs
link("rt","p1","partly restores","up","contested",["E27","E28"])
link("cor","p2","inhibits","down","established",["E33","E40","E34","E35","E45"])
link("elx","p2","inhibits","down","established",["E37","E38","E39","E41"])
link("iva","p3","inhibits","down","established",["E29","E30","E31"])
link("iva","p4","inhibits","down","established",["E32","E36"])
link("iva","p5","raises output of","up","supported",["E36"])
link("gt","m","restores","up","supported",["E8","E9","E44"])
kg = {"schema_version":"0.1",
 "chain":{"id":"CF-1","name":"CFTR variant classes to cystic fibrosis","status":"solved","disease":"MONDO:0009061",
   "note":"Many variants grouped into six mechanism classes that converge on one bottleneck (apical CFTR anion current). Modulators act at the class-specific step."},
 "solved_rule":"Per link, from its evidence: best directness class 1 = 0.6, class 2 = 0.4, class 3 = 0.2; +0.4 if any evidence is a rescue (correcting the cause reverses the effect); status contested halves the score.",
 "entities":ent,"links":L,"evidence":ev}
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),"cftr_kg.json")
json.dump(kg,open(out,"w"),indent=1)
print(len(ent),"entities",len(L),"links",len(ev),"evidence")
