"""Convert cftr_kg.json (v0.1-style draft) to kg.json per ../SCHEMA.md v0.2.
Quotes come from cftr_abstracts.json (Europe PMC title/abstract); QUOTES picks one sentence per paper by a key phrase."""
import json, os, re
H=os.path.dirname(os.path.abspath(__file__))
v1=json.load(open(f"{H}/cftr_kg.json")); ab=json.load(open(f"{H}/cftr_abstracts.json"))
N={e['id']:e for e in v1['entities']}
# node kind, scale, property, change, context
S={
 'c1':('variant','dna','sequence','altered'),'c2':('variant','dna','sequence','altered'),'c3':('variant','dna','sequence','altered'),
 'c4':('variant','dna','sequence','altered'),'c5':('variant','dna','sequence','altered'),'c6':('variant','dna','sequence','altered'),
 'p1':('protein','protein','amount','lost'),'p2':('protein','protein','structure','altered'),'p3':('protein','protein','activity','decreased'),
 'p4':('protein','protein','activity','decreased'),'p5':('protein','protein','amount','decreased'),'p6':('protein','protein','localization','decreased'),
 'm':('process','molecular','activity','decreased'),
 't1':('process','cell','function','decreased'),'t2':('process','cell','function','decreased'),'t3':('process','cell','function','increased'),
 'x1':('tissue','tissue','amount','decreased'),'x2':('tissue','tissue','function','decreased'),'x3':('tissue','tissue','amount','decreased'),
 'x4':('tissue','tissue','function','increased'),'x5':('tissue','tissue','function','decreased'),
 'h1':('phenotype','organism','function','increased'),'h2':('phenotype','organism','function','decreased'),'h3':('phenotype','organism','function','gained'),
 'h4':('phenotype','organism','function','lost'),'h5':('phenotype','organism','amount','increased'),'d':('disease','organism','function','gained')}
CTX={'p2':{'location':'GO:0005783 ER'},'m':{'cell_type':'CL:0000066 epithelial cell','location':'apical membrane'},
 'x1':{'tissue':'UBERON:0001005 airway'},'x2':{'tissue':'UBERON:0001005 airway; intestine'},'x3':{'tissue':'UBERON:0001005 airway'},
 'x4':{'tissue':'UBERON:0001264 pancreas; intestine; vas deferens'},'x5':{'tissue':'UBERON:0001820 sweat gland'}}
nodes=[]
for e in v1['entities']:
    if e['type']=='Intervention': continue
    k,sc,p,c=S[e['id']]
    n=dict(id='n_'+e['id'],kind=k,label=e['label'],sub=e['sub'],xref=e['ids'],scale=sc,state=dict(property=p,change=c),context=CTX.get(e['id'],{}))
    if k=='variant': n['variant_class']=e['label'].split(':')[0]; n['examples']=e['examples']
    nodes.append(n)
edges=[]
for l in v1['links']:
    if N[l['s']]['type']=='Intervention': continue
    edges.append(dict(id='e'+l['id'][1:],source='n_'+l['s'],target='n_'+l['o'],sign='+',relation=l['pred'],
        necessary='unknown',sufficient='unknown',status=l['status'],evidence=['ev'+i[1:] for i in l['ev']],support=None))
MOD={'rt':'small_molecule_activator','cor':'corrector_potentiator','elx':'corrector_potentiator','iva':'corrector_potentiator','gt':'gene_addition'}
ST={'rt':'contested','cor':'approved','elx':'approved','iva':'approved','gt':'trial'}
REF={'cor':'FDA 2015 (lumacaftor-ivacaftor), 2018 (tezacaftor-ivacaftor)','elx':'FDA 2019 (Trikafta)','iva':'FDA 2012 (Kalydeco)','rt':'ataluren not approved for CF','gt':'phase 2b only'}
ints=[]
for e in v1['entities']:
    if e['type']!='Intervention': continue
    ls=[l for l in v1['links'] if l['s']==e['id']]
    for i,l in enumerate(ls):
        ints.append(dict(id=f"t_{e['id']}"+(f"_{i+1}" if len(ls)>1 else ''),label=e['label'],sub=e['sub'],modality=MOD[e['id']],acts_on='n_'+l['o'],
          sign='+' if l['dir']=='up' else '-',status=ST[e['id']],approval_ref=REF[e['id']],evidence=['ev'+x[1:] for x in l['ev']]))
DES={1:'human_genetics',2:'human_genetics',3:'biochemical',4:'review',5:'review',6:'cell_genetic',7:'patient_observation',8:'rescue',9:'rescue',
 10:'biochemical',11:'cell_genetic',12:'biochemical',13:'biochemical',14:'human_genetics',15:'cell_genetic',16:'rescue',17:'rescue',18:'model_genetic',
 19:'patient_observation',20:'cell_genetic',21:'model_genetic',22:'model_genetic',23:'model_genetic',24:'model_genetic',25:'human_genetics',26:'human_genetics',
 27:'clinical_trial',46:'model_genetic',28:'clinical_trial',29:'pharmacological',30:'clinical_trial',31:'clinical_trial',32:'clinical_trial',33:'pharmacological',34:'clinical_trial',
 35:'clinical_trial',36:'clinical_trial',37:'clinical_trial',38:'clinical_trial',39:'clinical_trial',40:'biochemical',41:'biochemical',42:'biochemical',
 43:'pharmacological',44:'clinical_trial',45:'clinical_trial'}
SP={16:'mouse',17:'pig',18:'mouse',21:'mouse',22:'pig',23:'pig',24:'pig',46:'pig'}
PERT={1:'none',2:'none',7:'none',19:'none',25:'none',26:'none',8:'CFTR cDNA added',9:'CFTR retroviral gene transfer',16:'bicarbonate added',17:'airway pH raised',
 18:'ATP12A added',21:'beta-ENaC overexpressed',22:'CFTR knockout',23:'CFTR knockout',24:'CFTR knockout',27:'gentamicin',28:'ataluren'}
QUOTES=json.load(open(f"{H}/quotes.json")) if os.path.exists(f"{H}/quotes.json") else {}
def clean(t): return re.sub(r'<[^>]+>',' ',t or '').replace('  ',' ').strip()
evid=[]
for e in v1['evidence']:
    i=int(e['id'][1:]); a=ab.get(e['pmid']) or {}
    q=QUOTES.get(e['pmid']); src='abstract'
    if not q: q=clean(a.get('title','')); src='title'
    evid.append(dict(id='ev'+str(i),pmid=e['pmid'],cite=e['cite'],title=clean(a.get('title','')),design=DES[i],perturbation=PERT.get(i,'see summary'),
      system=dict(species=SP.get(i,'human'),model=e['sys']),readout='',agrees=(i!=28 and e.get('agrees',True)),summary=e['finding'],source_text=src,quote=q,figure_panel=None))
# scoring per SCHEMA: weights by design
W={'rescue':1.0,'model_genetic':1.0,'cell_genetic':.9,'clinical_trial':.9,'human_genetics':.8,'pharmacological':.7,'biochemical':.6,'patient_observation':.5,'review':.3}
EV={e['id']:e for e in evid}
def w(e): return 0 if not e['agrees'] else W[e['design']]*(1 if e['system']['species']=='human' else .8)
for x in edges+ints:
    p=1.0
    for i in x['evidence']: p*=1-w(EV[i])
    s=1-p
    if x['status']=='contested': s*=.5
    x['support']=None  # computed by the viewer from evidence (SCHEMA.md); local estimate was round(s,2)
kg=dict(schema_version='0.2',disease=dict(id='MONDO:0009061',label='Cystic fibrosis',inheritance='AR',gene='CFTR (HGNC:1884)'),
 summary=v1['chain']['note'],
 notes='Design "review" (weight 0.3) is a local addition for review papers that classify variants; not in SCHEMA controlled values. Support left null: computed by the shared viewer. Interventions carry their own evidence list.',
 nodes=nodes,edges=edges,interventions=ints,evidence=evid)
json.dump(kg,open(f"{H}/kg.json",'w'),indent=1)
print(len(nodes),len(edges),len(ints),len(evid),'missing quotes:',[e['pmid'] for e in evid if e['source_text']=='title'])
