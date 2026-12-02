"""Convert ../hbb_kg_v1.json (latest HBB v0.1 graph, superset of ../sickle_cell_kg.json) + ../hbb_abstracts.json to kg.json (SCHEMA.md v0.2)."""
import json, os, re
H=os.path.dirname(os.path.abspath(__file__)); P=os.path.dirname(H)
v1=json.load(open(f"{P}/hbb_kg_v1.json")); ab=json.load(open(f"{P}/hbb_abstracts.json"))
N={e['id']:e for e in v1['entities']}
# id: (kind, scale, property, change, label override, context)
S={'v':('variant','dna','sequence','altered',None,{}),
 'p':('protein','protein','structure','altered','Hemoglobin S (beta Glu6Val)',{'cell_type':'CL:0000232 erythrocyte'}),
 'm':('process','molecular','aggregation','increased','HbS polymerisation',{'cell_type':'CL:0000232 erythrocyte','condition':'deoxygenated'}),
 'c1':('cell','cell','structure','altered','Red cells sickle (rigid, fragile)',{'cell_type':'CL:0000232 erythrocyte'}),
 'c2':('cell','cell','function','increased','Red-cell adhesion to vessel wall',{'cell_type':'CL:0000232 erythrocyte; endothelium'}),
 'ox':('cell','cell','function','increased','Oxidative stress in red cells',{'cell_type':'CL:0000232 erythrocyte'}),
 'ph1':('phenotype','organism','survival','decreased','Hemolytic anemia',{}),
 'ph2':('phenotype','organism','function','increased','Vaso-occlusive crises',{}),
 'd':('disease','organism','function','gained',None,{}),
 'gw':('variant','dna','sequence','altered','BCL11A enhancer variants (high-HbF alleles)',{}),
 'bcl':('protein','protein','amount','decreased','BCL11A in erythroid precursors',{'cell_type':'CL:0000765 erythroblast'}),
 'hbf':('protein','protein','amount','increased','Fetal hemoglobin (HbF)',{'cell_type':'CL:0000232 erythrocyte'})}
nodes=[dict(id='n_'+i,kind=s[0],label=s[4] or N[i]['label'],sub=N[i]['sub'],xref=N[i]['ids'],scale=s[1],state=dict(property=s[2],change=s[3]),context=s[5],
  **({'role':'modifier'} if N[i].get('mod') else {})) for i,s in S.items()]
# With nodes as states, sign is relative to the state named: high-HbF allele -> lower BCL11A (+), lower BCL11A -> more HbF (+), more HbF prevents polymer (-)
SIGN={'L10':'+','L11':'+','L12':'-'}
# extra evidence for the part-of edges (v1 had one patient-observation paper each): HbS-only mice show anemia; hydroxyurea trial targets crises, the hallmark of SCD
EXTRA={'L8':['E4'],'L9':['E9']}
edges=[]; ints=[]
MOD={'exa':'gene_editing','hu':'small_molecule_activator','lovo':'gene_addition','vox':'small_molecule_inhibitor','criz':'antibody','glut':'cofactor_product_replacement'}
REF={'exa':'FDA 2023','hu':'FDA 1998','lovo':'FDA 2023','vox':'FDA 2019; withdrawn 2024','criz':'FDA 2019; EU authorisation revoked 2023','glut':'FDA 2017'}
ST={'approved':'approved','withdrawn':'withdrawn','contested':'contested'}
for l in v1['links']:
    if N[l['s']]['type']=='Intervention':
        d=N[l['s']]
        ints.append(dict(id='t_'+d['id'],label=d['label'],sub=d['sub'],modality=MOD[d['id']],acts_on='n_'+l['o'],sign='+' if l['dir']=='up' else '-',
          status=ST[d['drug']],approval_ref=REF[d['id']],evidence=['ev'+x[1:] for x in l['ev']]))
    else:
        edges.append(dict(id='e'+l['id'][1:],source='n_'+l['s'],target='n_'+l['o'],sign=SIGN.get(l['id'],'+'),relation=l['pred'],necessary='unknown',
          sufficient='unknown',status=l['status'],evidence=['ev'+x[1:] for x in l['ev']+EXTRA.get(l['id'],[])],support=None))
DES={1:'patient_observation',2:'biochemical',3:'biochemical',4:'model_genetic',5:'patient_observation',6:'cell_genetic',7:'human_genetics',8:'cell_genetic',
 9:'clinical_trial',10:'clinical_trial',11:'clinical_trial',12:'clinical_trial',13:'clinical_trial',14:'clinical_trial',15:'clinical_trial'}
SP={4:'mouse',8:'human and mouse'}
QI={'4531026':4,'9346488':1,'7993409':11,'19056937':5,'18245381':5,'24115442':4,'33283989':5,'38661449':9,'34898139':14,'31199090':7,'27959701':7,'30021096':5}
def sents(t): return re.split(r'(?<=[.!?])\s+(?=[A-Z(])',t)
def clean(t): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t or '')).strip()
evid=[]
for e in v1['evidence']:
    i=int(e['id'][1:]); a=ab.get(e['pmid'],{}); txt=clean(a.get('abstract')); src='abstract'
    if e['pmid'] in QI: q=sents(txt)[QI[e['pmid']]]
    elif e['pmid']=='7715639': q='the 152 patients assigned to hydroxyurea treatment had lower annual rates of crises than the 147 patients given placebo (median, 2.5 vs. 4.5 crises per year'
    else: q=clean(a.get('title')); src='title'
    assert q in (txt if src=='abstract' else clean(a.get('title'))), e['pmid']
    evid.append(dict(id='ev'+str(i),pmid=e['pmid'],cite=e['cite'],title=clean(a.get('title')),design=DES[i],perturbation='see summary',
      system=dict(species=SP.get(i,'human'),model=e['sys']),readout='',agrees=True,summary=e['finding'],source_text=src,quote=q,figure_panel=None))
kg=dict(schema_version='0.2',disease=dict(id='MONDO:0011382',label='Sickle cell disease',inheritance='AR',gene='HBB (HGNC:4827)'),
 summary='One missense variant (E6V) makes hemoglobin polymerise when deoxygenated; sickled cells drive hemolysis and vaso-occlusion. Fetal hemoglobin, set by BCL11A, blocks the polymer and is the main therapeutic lever.',
 notes='Converted from hbb_kg_v1.json. Support is null here and computed by the viewer from evidence. Pauling 1949 and Ingram 1957 have no PubMed abstract, so their quote is the title.',
 nodes=nodes,edges=edges,interventions=ints,evidence=evid)
json.dump(kg,open(f"{H}/kg.json",'w'),indent=1)
print(len(nodes),'nodes',len(edges),'edges',len(ints),'therapies',len(evid),'evidence')
