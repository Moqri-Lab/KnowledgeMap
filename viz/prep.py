import json,re
d=json.load(open('data.json'))
S={}
def a(node,ids):
  for i in ids.split(): S[i]=node
a('chol','P3.F6 P1.F1 P2.F4 P2.F8 P3.F2 P4.F4 P4.F7 P12.F1 P6.F3')
a('lysochol','P1.F2 P3.F1 P4.F5 P8.F3 P9.F5')
a('ld','P8.F6 P10.F5 P11.F4 P4.F6 P7.F1 P7.F4 P11.F1 P11.F2 P11.F3')
a('efflux','P3.F5 P10.F3')
a('rescue','P1.F8 P1.F9 P1.F10 P1.F11 P2.F5 P2.F6 P2.F7 P5.F5')
a('load','P8.F1 P8.F2 P8.F4 P9.F6 P10.F1 P10.F2 P10.F4')
a('degr','P2.F9 P8.F7 P1.F5 P2.F1 P2.F2 P4.F1 P5.F2 P6.F1 P8.F5 P9.F1 P9.F2 P9.F3 P12.F2')
a('acid','P1.F13 P6.F7 P8.F8 P1.F3 P1.F4 P2.F3 P3.F3 P4.F2 P4.F3 P5.F1 P5.F3 P9.F4 P13.F1')
a('auto','P1.F12 P1.F6 P1.F7 P6.F4 P7.F2 P7.F3')
a('prot','P6.F6 P3.F4 P5.F4 P5.F6 P6.F2 P6.F5 P13.F2')
def cell(f):
  s=f['Experimental system'].lower();i=f['Paper/Finding ID']
  if i.startswith('P13') or i.startswith('P5.') and i!='P5.F6' or i in('P8.F4','P8.F7','P8.F8'): return 'lines'
  if i.startswith('P9') or i in('P10.F1','P10.F2','P10.F3'): return 'mixed'
  if 'microglia' in s and 'astrocyte' not in s: return 'microglia'
  if 'neuron' in s: return 'neurons'
  return 'astro'
P={'P1':('Lee 2023','Cell Reports'),'P2':('Mesentier-Louro 2026','Cell Stem Cell'),'P3':('TCW 2022','Cell'),'P4':('de Leeuw 2022','Stem Cell Reports'),'P5':('Krogsaeter 2025','Autophagy'),'P6':('Hellén 2025','J Neuroinflammation'),'P7':('Cuní-López 2026','Nature Communications'),'P8':('Guo 2024','Cell'),'P9':('Nyberg 2025','J Biol Chem'),'P10':('PNAS Nexus 2026','PNAS Nexus'),'P11':('Sienski 2021','Sci Transl Med'),'P12':('Lin 2018','Neuron'),'P13':('Fote 2022','J Cell Sci')}
meta=json.load(open('/mnt/project-files/meccog/h5_work/meta.json'))
papers=[]
for p in d['papers']:
  m=meta.get(str(p['pmid']),{})
  papers.append({'id':p['id'],'short':P[p['id']][0],'journal':P[p['id']][1],'doi':p['doi'],'pmid':p['pmid'],'title':re.sub('<[^>]+>|&lt;/?i&gt;','',m.get('title',''))})
out=[]
for f in d['findings']:
  i=f['Paper/Finding ID']
  out.append({'id':i,'p':i.split('.')[0],'node':S[i],'cell':cell(f),'con':'CONTRADICTS' in (f['Finding summary']+f['Finding description']),
   'desc':f['Finding description'],'quote':f['Finding quote'],'sum':f['Finding summary'],'rel':f['Finding relevance'],'sys':f['Experimental system'],'loc':f['Data location'],
   'es':f['Effect size'],'esp':f['Effect size provenance'],'pv':f['P value'],'pvp':f['P value provenance'],'n':f['Sample size'],'np':f['Sample size provenance'],'cls':int(f['Directness class']),'str':f['Directness strength']})
assert len(S)==79==len(out)
from collections import Counter
print(Counter(o['cell'] for o in out), Counter(o['con'] for o in out), Counter(o['cls'] for o in out))
print([(o['id'],o['cell']) for o in out if o['cell'] in('neurons','microglia')])
json.dump({'papers':papers,'findings':out},open('viz_data.json','w'),ensure_ascii=False)
