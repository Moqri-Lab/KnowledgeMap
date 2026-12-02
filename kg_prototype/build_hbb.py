"""Enrich sickle_cell_kg.json (other thread's draft) with L-glutamine lane, layout and solved scores,
then write hbb_kg_v1.json and inline it into hbb_graph.html. H5 files are not touched."""
import json, pathlib
D = pathlib.Path(__file__).parent
d = json.load(open(D/'sickle_cell_kg.json'))
E = {e['id']: e for e in d['entities']}
# extra node + drug + evidence (PMID verified in Europe PMC 2026-12-01)
d['entities'] += [
 {'id':'ox','type':'CellularPhenotype','label':'Oxidative stress in red cells','sub':'low NAD redox potential','ids':['GO:0006979']},
 {'id':'glut','type':'Intervention','label':'L-glutamine (Endari)','sub':'restores NAD redox','ids':['CHEBI:18050'],'drug':'approved'}]
d['links'] += [
 {'id':'L18','s':'ox','o':'c1','pred':'contributes to','dir':'up','status':'supported','cls':3,'ev':['E15'],
  'note':'Mechanism inferred; the trial measured crises, not red-cell redox.'},
 {'id':'L19','s':'glut','o':'ox','pred':'inhibits','dir':'down','status':'supported','cls':3,'ev':['E15'],
  'note':'Clinical benefit shown; the redox step itself was not measured in the trial.'}]
d['evidence'].append({'id':'E15','pmid':'30021096','cite':'Niihara et al. 2018, NEJM','sys':'Phase 3 randomised trial',
 'finding':'Oral L-glutamine lowered the number of pain crises and hospitalisations compared with placebo over 48 weeks.','panel':'not extracted'})
E = {e['id']: e for e in d['entities']}
for e in d['entities']:
    e.setdefault('drug', None)
# levels and lanes
lvl = {'v':0,'p':1,'m':2,'c1':3,'c2':3,'ox':3,'ph1':4,'ph2':4,'d':5,'gw':0,'bcl':1,'hbf':2}
lane = {'v':1,'p':1,'m':1,'c1':1,'ph1':0.55,'ph2':1.45,'d':1,'c2':2,'ox':0,'gw':2.9,'bcl':2.9,'hbf':2.9}
drugpos = {'lovo':(1,4),'exa':(1,3.9),'hu':(2,3.9),'vox':(2,4),'glut':(3,0),'criz':(3,2.9)}
for e in d['entities']:
    if e['id'] in lvl: e['lvl'], e['lane'] = lvl[e['id']], lane[e['id']]
# drug placement: below or beside target
dl = {'lovo':(1.55,4.05),'exa':(0.75,4.05),'hu':(2.35,4.05),'vox':(1.8,4.05),'glut':(2.35,-0.55),'criz':(3.0,4.05)}
dl = {'lovo':(1.25,-0.75),'vox':(2.2,-0.75),'glut':(3.15,-0.75),'exa':(1,4),'hu':(2,4),'criz':(3,3.6)}
for k,(x,y) in dl.items(): E[k]['lvl'], E[k]['lane'] = x, y
# solved score per link
rescued = {'L1','L2','L3','L5','L6','L8','L9','L10','L11','L12'}  # reversed by gene therapy / HbF induction in humans
for l in d['links']:
    base = {1:0.7,2:0.45,3:0.2}[l['cls']]
    rep = 0.1 if len(l['ev'])>=2 else 0
    res = 0.2 if l['id'] in rescued else 0
    s = min(1, base+rep+res)
    if l['status']=='contested': s *= 0.5
    l['rescue'] = l['id'] in rescued
    l['score'] = round(s,2)
    l['kind'] = 'drug' if E[l['s']]['type']=='Intervention' else ('modifier' if l['s'] in ('gw','bcl','hbf') else 'mechanism')
main = ['L1','L2','L3','L5','L6','L8','L9']
d['chain']['solved_score'] = min(l['score'] for l in d['links'] if l['id'] in main)
d['chain']['main_path'] = main
d['scoring'] = 'score = class base (1: 0.7, 2: 0.45, 3: 0.2) + 0.1 if 2+ independent findings + 0.2 if a human rescue reverses it; halved if contested; capped at 1. Chain score = weakest link on the main path.'
d['schema_version'] = '0.2'
json.dump(d, open(D/'hbb_kg_v1.json','w'), indent=1)
html = open(D/'hbb_template.html').read().replace('/*__DATA__*/null', json.dumps(d))
open(D/'hbb_graph.html','w').write(html)
print('chain score', d['chain']['solved_score'])
for l in d['links']: print(l['id'], l['score'])
