#!/usr/bin/env python3
"""Build this gene's layer for the map from the second reader's calls.

    python3 ../gate/build_layer.py GENE     (run from anywhere; GENE is PSEN1, PSEN2, APP, CLU, ABCA7, BIN1 or CD33)

Reads entry.json (papers that passed the entry rules, from rules.py fetch and rules.py entry), reader2_*.json (second reader's calls,
which stand) and cfg.json (gene wording, claims, timeline headings, prologue). Writes
  ../apoe4_gate/map/layers/<GENE>.json            the gene's data for the page
  ../apoe4_gate/map/data/<file named in cfg.json>  the screened list
and this gene's rows in ../apoe4_gate/map/data/excluded_by_country_rule.csv.
Routes, groups and colours are in ../apoe4_gate/map/layers/routes.json, shared by every gene.
A gene first screened before the shared rules (APOE4, SORL1, TREM2) has reader2_carried.json, the calls carried over, and may have
carry.json: display fields and decisions from its earlier readings that are kept as they were and not rebuilt. Then run ../apoe4_gate/build_map.py."""
import sys,json,csv,io,os,time,urllib.request,copy,collections as C
H=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),sys.argv[1].lower()+'_gate'); os.chdir(H); MAP='../apoe4_gate/map/'
d='.'; cfg=json.load(open(f'{d}/cfg.json')); g=cfg['name']
E=json.load(open(f'{d}/entry.json')); K={r['pmid']:r for r in E['kept']}
R={}
import glob
for rf in sorted(glob.glob(f'{d}/reader2_*.json')):
    for x in json.load(open(rf)): R[str(x['pmid'])]=x
JX0={x['pmid'] for x in json.load(open('excluded_journal.json'))['excluded']}
for p in JX0: R.setdefault(p,{'call':'not read'})   # left out by the journal rule before the reading
R={p:x for p,x in R.items() if p in K}   # calls for papers the entry rules now leave out (a rule rerun after the reading) are not used
# Full-text readings (fulltext_calls.json, where a gene has one): a paper read in full takes the verdict and result of that reading in
# place of the abstract's. The readings themselves are in ../apoe4_gate/map/data/fulltext_check.csv.
FT={str(x['pmid']):x for x in json.load(open('fulltext_calls.json',encoding='utf-8'))} if os.path.exists('fulltext_calls.json') else {}
for p,x in FT.items():
    if p in R:
        R[p]['verdict']=x['verdict']
        if x.get('result'): R[p]['result']=x['result']
assert set(R)==set(K), (len(R),len(K),set(K)^set(R))
# citation links and dates
mf=f'{d}/meta.json'
# The saved file is added to, never trusted as complete: a list that grew after the first build (APP, PSEN1) would otherwise leave the newer papers with no citation links.
M=json.load(open(mf)) if os.path.exists(mf) else {'cited':{},'sort':{}}
ids=[p for p in K if p not in M['cited'] or p not in M['sort']]
if ids:
    for i in range(0,len(ids),100):
        b=ids[i:i+100]
        for t in range(4):
            try: dd=json.load(urllib.request.urlopen(urllib.request.Request('https://icite.od.nih.gov/api/pubs?fl=pmid,cited_by&limit=1000&pmids='+','.join(b),headers={'User-Agent':'literature-map-script'}),timeout=90))['data']; break
            except Exception: time.sleep(4); dd=[]
        for e in dd: M['cited'][str(e['pmid'])]=[str(x) for x in (e.get('cited_by') or [])] if not isinstance(e.get('cited_by'),str) else e['cited_by'].split()
        s=json.load(urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id='+','.join(b),timeout=90))['result']
        for p in b: M['sort'][p]=s[p].get('sortpubdate',''); M['cited'].setdefault(p,[])
    M['added']=time.strftime('%Y-%m-%d'); json.dump(M,open(mf,'w'))
ROUTE={'Aggregation in solution':0,'Export to blood':1,'Deposit formation':2,'Production':3,'Breakdown by cells':4,'Clearance from brain':5}
VDS=['Supports','Contradicts','No difference','Mixed','Not compared']
SYS=["Test tube","Cells","Animal","Human tissue","Living people","Not stated"]
JX={x['pmid'] for x in json.load(open('excluded_journal.json'))['excluded']}   # left out by the journal rule (rules.py journal)
people=[p for p in K if R[p]['call']=='people only' and p not in JX]
T=[p for p in K if R[p]['call']!='people only' and p not in JX]                      # the screened list
T.sort(key=lambda p:(int(K[p]['year'] or 0),int(p)))
typ=lambda r:'Review' if set(r['types'])&{'Review','Systematic Review'} else 'Research article'
rows=[["PMID","First author","Year","Journal","Title","Type","First-author country","First-author affiliation","PubMed link","Call","System","Route","Route verdict","Route result","Key finding","Mutation studied","Second reader changed"]]
for p in T:
    k=K[p]; r=R[p]
    rows.append([p,k['first'],k['year'],k['journal'],k['title'],typ(k),k.get('first_country',''),(k['first_aff'] or [''])[0],f"https://pubmed.ncbi.nlm.nih.gov/{p}/",r['call'],r['system'],r['route'],r['verdict'],r['result'],r['finding'],r.get('mutation',''),r.get('change_note','') if r.get('changed') else ''])
o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows)
DD=MAP+'data/'
open(DD+cfg['file'],'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
# excluded by country rule: append this gene's rows once
f=DD+'excluded_by_country_rule.csv'; ex=list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline='')))
ex=[r for r in ex if r[0]!=g]
for r in E['excluded_country']:
    ex.append([g,r['pmid'],r['first'],r['last'],r['year'],r['journal'],r['title'],'; '.join(r['c_first']),r['c_basis'][0],'; '.join(r['c_last']),r['c_basis'][1],'not read','','',f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/"])
o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(ex); open(f,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
# page data
S=json.load(open(MAP+'layers/routes.json',encoding='utf-8'))   # route names, groups and colours, shared by every gene
B={p for p in T if R[p]['call'] in('direct','partial','review')}
P=[]
for p in T:
    r=R[p]; k=K[p]
    if r['call']=='direct' and r['route'] in ROUTE and r['verdict'] in('Supports','Contradicts'):
        P.append([p,k['first'],int(k['year']),k['journal'],k['title'],1,SYS.index(r['system']) if r['system'] in SYS else 5,0,0,1,ROUTE[r['route']],r['finding'],len(set(M['cited'].get(p,[]))&B),'',int((M['sort'].get(p,'') or '0000/01')[5:7] or 1),0,r['route'],VDS.index(r['verdict']),'',r['result']])
P.sort(key=lambda p:(p[2],p[14],int(p[0])))
on=[p for p in T if R[p]['call']=='direct' and R[p]['route'] in ROUTE]
cc=C.Counter(R[p]['call'] for p in T)
D={'gene':cfg['gene'],'P':P,'LM':[],'key':[p[0] for p in P],'stories':cfg.get('stories',{}),'verdicts':{p[0]:VDS[p[17]] for p in P},'links':{},
   'basis':{p[0]:['abstract' if K[p[0]]['abstract'] else 'title only',K[p[0]].get('pmc','') or ''] for p in P},
   'phases':cfg['phases'],'now':cfg.get('now',2026),'landmark':100,'sys':SYS,'cmp':[],'cau':[],'av':[],'vds':VDS,'claims':cfg['claims'],
   'counts':{'ontopic':len(on),'vd':{v:sum(R[p]['verdict']==v for p in on) for v in VDS},'base':len(B),'screened':len(T),'partial':cc['partial'],'reviews':cc['review']},
   'log':dict(list(E['log'].items())+[('10. journal not low-rated',len(K)-len(JX)),('13. not a study of people only (judged by the readers)',len(T))]),'icite':cfg.get('search_date','2026-12-22'),
   'theories':S['theories'],'groups':S['groups'],'slots':S['slots'],'tkeys':S['tkeys'],'rextra':S['rextra'],'prologue':cfg['prologue'],
   'countryrule':{'removed':len(E['excluded_country'])}}
for p in FT:
    if p in D['basis'] and 'full' not in D['basis'][p]: D['basis'][p]=D['basis'][p]+['full']
CARRY=json.load(open('carry.json',encoding='utf-8')) if os.path.exists('carry.json') else {}
if CARRY:   # kept from earlier readings of this gene: display fields of papers already on the map, and layer fields the page uses
    off=CARRY.get('off_map',{}); D['P']=P=[p for p in P if p[0] not in off]; D['key']=[p[0] for p in P]; D['verdicts']={p[0]:VDS[p[17]] for p in P}
    for p in P:
        for i,v in CARRY.get('rows',{}).get(p[0],{}).items(): p[int(i)]=v
        if p[0] in CARRY.get('basis',{}): D['basis'][p[0]]=CARRY['basis'][p[0]]
    D.update(CARRY.get('layer',{}))
READ=[p for p in K if R[p]['call']!='not read']
CARRIED={str(x['pmid']) for x in json.load(open('reader2_carried.json',encoding='utf-8'))}&set(K) if os.path.exists('reader2_carried.json') else set()
NEWREAD=[p for p in READ if p not in CARRIED]
nchg=sum(bool(R[p].get('changed')) for p in NEWREAD)
CH=[x for f in sorted(glob.glob('change2_*.json')) for x in json.load(open(f,encoding='utf-8'))]
CARRYTXT=(f" The other {len(CARRIED)} papers were already on this gene's earlier list; their calls are carried over as they stood and were not made again (how they were made is described below). For the {len(CH)} of them called direct, two readers recorded from the abstract what about the gene was changed; the second changed {sum(bool(x.get('changed')) for x in CH)} of {len(CH)} answers." if CARRIED else "")
L=E['log']; steps=list(L.items())
c=D['counts']
D['method']=(f"<p style=\"margin-top:10px\"><b>Where the papers come from.</b> A PubMed search on {cfg.get('search_date','2026-12-22')} for papers that name {cfg['search_words']} in the title and amyloid-β in the title or abstract{cfg.get('search_extra','')}: {steps[0][1]} papers. {'The entry rules were then applied:' if g=='APOE4' else 'The entry rules of the APOE4 list were then applied:'} amyloid-β in the title or at least three times in the abstract ({steps[1][1]} left); English and not a preprint ({steps[2][1]}); not a comment, editorial, news item, erratum or letter ({steps[3][1]}); not retracted ({steps[4][1]}); neither first nor last author lists an affiliation in a country on the list ({steps[5][1]}; the country rule is explained {'below' if g=='APOE4' else 'under APOE4'}); journal not low-rated ({len(K)-len(JX)}{'' if CARRIED else '; the same journal rule as for every gene'}); not a study of people only ({len(T)}). Whether a paper is a study of people only was judged by the readers from the abstract.</p>"
 f"{cfg.get('method_extra','')}"
 f"<p><b>Reading.</b> {'Two readers read the title and abstract of each of the '+str(len(NEWREAD))+' papers that are new under these rules.' if CARRIED else 'Two readers read each title and abstract.'} The first gave every paper a call (direct, partly relevant, people only, review, not relevant), the system, the one route its main result is about, and a verdict on that route's claim. A sceptical second reader formed its own answer before seeing the first and changed {nchg} of {len(NEWREAD)} calls; its call stands.{CARRYTXT} Result for the {len(T)} papers listed: {cc['direct']} direct, {cc['partial']} partly relevant, {cc['review']} review{'' if cc['review']==1 else 's'}, {cc['not relevant']} not relevant; {len(people)} more were studies of people only and are not listed.</p>"
 f"<p><b>The claim judged.</b> {cfg['claim_text']}</p>"
 f"<p><b>Deposits are the outcome.</b> More deposit is what each route sets out to explain, and a paper that finds it is consistent with every route. So <i>More Aβ deposits</i> is not drawn on the map and has no score. Its papers are in the data table with their verdicts, and are not on the map, the chart or the timeline.</p>"
 f"<p><b>What is shown.</b> Of {c['ontopic']} direct papers on a route, the map shows the {sum(1 for p in P if p[10]!=2)} on a route other than deposits whose verdict is supports or contradicts. Not shown: {c['vd']['No difference']} that found no difference, {c['vd']['Mixed']} mixed and {c['vd']['Not compared']} that made no such comparison. They are in the data table.</p>"
 f"<p><b>Prologue.</b> The box above the timeline is background I wrote on how the gene entered Alzheimer's research; its papers are linked to PubMed. Most are studies of people, which the entry rules leave out; a prologue paper that is also on the timeline was read like any other.</p>"
 f"{cfg.get('history','')}"
 f"<p><b>Limits.</b> {'Verdicts rest on abstracts, except where a timeline entry says the full text was read.' if CARRY.get('layer',{}).get('fulltext') else 'Everything rests on abstracts; nothing was checked against the full paper.'} {'' if 'one route only' in cfg['limits'] else 'A paper is on one route only. '}{cfg['limits'].replace('Everything rests on abstracts; nothing was checked against the full paper. ','')}</p>")
json.dump(D,open(MAP+f'layers/{g}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(g,'screened',len(T),'people only',len(people),'calls',dict(cc),'on map',sum(1 for p in P if p[10]!=2),'second changed',nchg)
print('routes x verdict (direct):',dict(C.Counter((R[p]['route'],R[p]['verdict']) for p in on)))
for p in P: print('  ',p[1],p[2],p[3][:18],'|',S['theories'][p[10]][0],'|',VDS[p[17]],'|',p[19])
