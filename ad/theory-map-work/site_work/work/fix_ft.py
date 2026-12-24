import sys,json,csv,io,re; sys.path.insert(0,'.')
from patchlib import *; from rows import *; from counts import counts
pre,G,post,raw=load(); D=G['APOE4']
CH={"16344478":("Mixed","Lipid-poor apoE4 raised Aβ more than apoE3; on lipoprotein particles the two raised it equally."),
    "28994390":("Not compared","Neither apoE2 nor apoE4 alone altered Aβ transport; both raised it when combined with HDL."),
    "37155564":("Not compared","apoE4 bound factor H less than apoE2 or apoE3; factor H shrank Aβ42 oligomers with apoE2 and apoE3; apoE4 not tested."),
    "39394110":("Mixed","apoE4 failed to boost Aβ transport that apoE3 (Aβ40) and apoE2 (Aβ42) each increased.")}
READ=["25207746","28111074","21715678","37155564","34450034","22848551","16344478","28994390","30340601","17428983","39394110","40164781","19033669","19295164","23100439","25918154","29946028"]
ZHAO="apoE2 macrophages degraded Aβ best; apoE3 intermediate and better than apoE4."
f=DD+FILES['APOE4'][0]; rows=list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline=''))); h=rows[0]; I={k:h.index(k) for k in h}
def note(r,t): r[I['Call note']]=(r[I['Call note']]+' ' if r[I['Call note']] else '')+t
n=0
for r in rows[1:]:
    pm=r[0]
    if pm in CH:
        old=r[I['Route verdict']]; r[I['Route verdict']],r[I['Route result']]=CH[pm]; note(r,f"Full-text reading 22 Dec 2026: verdict changed from {old} (see fulltext_check.csv)."); n+=1
    elif pm in READ: note(r,"Full-text reading 22 Dec 2026: verdict holds (see fulltext_check.csv).")
    if pm=="19295164": r[I['Route result']]=ZHAO
    if pm=="23100439": assert r[I['System']]=='Test tube'; r[I['System']]='Cells'
    if pm=="25918154": assert r[I['System']]=='Animal'; r[I['System']]='Test tube'
assert n==4
o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows); open(f,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
T=table('APOE4')
D['P']=[p for p in D['P'] if p[0] not in CH]; keep={p[0] for p in D['P']+D['LM']}
D['key']=[k for k in D['key'] if k in keep]
for k in ('verdicts','basis'): D[k]={a:b for a,b in D[k].items() if a in keep}
for p in D['P']:
    if p[0]=="19295164": p[19]=ZHAO
    if p[0]=="23100439": p[6]=D['sys'].index('Cells')
    if p[0]=="25918154": p[6]=D['sys'].index('Test tube')
    if p[0] in READ: D['basis'][p[0]]=D['basis'][p[0]][:2]+['full']
D['counts']=counts('APOE4',T,D['counts']); D['fulltext']={'read':len(READ),'held':len(READ)-len(CH),'changed':len(CH),'date':'2026-12-22'}
print(len(D['P']),D['counts']['vd'], sum(1 for p in D['P'] if len(D['basis'][p[0]])>2))
post=rep(post,'''<b>Rests on:</b> ${D.basis[p[0]][0]=="abstract"?"the abstract only":"the title only; PubMed has no abstract"}. Not checked against the full paper${D.basis[p[0]][1]?''','''<b>Rests on:</b> ${D.basis[p[0]][2]?"the abstract, and the full text: read in full, and the verdict holds":D.basis[p[0]][0]=="abstract"?"the abstract only. Not checked against the full paper":"the title only; PubMed has no abstract. Not checked against the full paper"}${D.basis[p[0]][1]?''')
m=re.search(r'Everything here rests on the paper\'s abstract\$\{bare\?` \(\$\{bare\} on the title alone\)`:""\}; none has been checked against the full paper, so treat the numbers as the authors\' own summary\.',post); assert m
post=post.replace(m.group(0),'''${K.filter(p=>D.basis[p[0]][2]).length} of these were checked against the full text; the rest rest on the abstract alone${bare?` (${bare} on the title)`:""}, so treat their numbers as the authors' own summary.''')
a=post.index('  <p><b>What each entry rests on.</b>'); b=post.index('  <p><b>Phases.</b>')
post=post[:a]+'''  <p><b>What each entry rests on.</b> The readers who set the verdicts saw titles and abstracts only. ${D.fulltext?`On ${esc(D.fulltext.date)}, ${D.fulltext.read} of the papers then on the map were read in full, each by one reader, against their verdict (<code>data/fulltext_check.csv</code>). ${D.fulltext.held} verdicts held. ${D.fulltext.changed} did not, because the comparison in the abstract was not made in the paper or held only under one condition; those papers have left the map and carry their new verdict in the data table. The papers that were not read are in subscription journals with no free copy, or are scanned pages.`:"No entry has been checked against the full paper."} Each timeline entry says which it rests on, and links to the free full text where PubMed Central has one.</p>
'''+post[b:]
save(pre,G,post)
p=DD+'README.md'; s=open(p,encoding='utf-8').read(); x="The map itself has not been changed by this check."; assert x in s
open(p,'w',encoding='utf-8').write(s.replace(x,"The four papers whose verdict changed have left the map; their rows in `candidates_screened.csv` carry the new verdict and a note. Three smaller corrections from the reading were also made there (one result line, two system tags)."))
