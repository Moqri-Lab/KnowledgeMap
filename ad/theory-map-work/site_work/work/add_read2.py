# Record full-text readings from new.json: updates fulltext_check.csv, candidates_screened.csv, the page data and README counts.
import sys,json,csv,io,re; sys.path.insert(0,'.')
from patchlib import *; from rows import *
NEW=json.load(open('new.json'))
pre,G,post,raw=load(); D=G['APOE4']
def rd(f): return list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline='')))
def w(f,rows):
    o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows); open(f,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
f=DD+'fulltext_check.csv'; rows=rd(f); h=rows[0]; I={k:h.index(k) for k in h}
for r in rows[1:]:
    if r[0] in NEW:
        n=NEW[r[0]]; assert r[I['Verdict from the full text']]=='not read', r[0]
        r[I['Verdict from the full text']]=n['verdict']; r[I['Agree']]='yes' if n['verdict']==r[I['Verdict from the abstract']] else 'NO'
        for col,key in (('Deciding evidence in the full text','evidence'),('Corrected one-line result','corrected'),('Note on the system','sysnote'),('What the abstract leaves out','caveats'),('Results on other steps','other'),("Reader's confidence",'conf'),('Full text read from','src'),('Licence','lic'),('ApoE form','form')): r[I[col]]=n[key]
        r[I['On the map as']]=n['verdict'] if n['verdict'] in('Supports','Contradicts') else 'Off the map'
w(f,rows)
f=DD+FILES['APOE4'][0]; rows=rd(f); h=rows[0]; I={k:h.index(k) for k in h}
for r in rows[1:]:
    if r[0] in NEW:
        n=NEW[r[0]]; r[I['ApoE form (from the full text)']]=n['form']
        if n['corrected']: r[I['Route result']]=n['corrected']
        if n.get('system'): r[I['System']]=n['system']
        held=n['verdict']==r[I['Route verdict']]
        r[I['Call note']]=(r[I['Call note']]+' ' if r[I['Call note']] else '')+("Full-text reading 22 Dec 2026: verdict holds (see fulltext_check.csv)." if held else f"Full-text reading 22 Dec 2026: verdict changed from {r[I['Route verdict']]} (see fulltext_check.csv).")
        r[I['Route verdict']]=n['verdict']
w(f,rows)
for pm,n in NEW.items():
    p=next(p for p in D['P'] if p[0]==pm)
    if n['verdict'] in('Supports','Contradicts'):
        held=D['vds'][p[17]]==n['verdict']; p[17]=D['vds'].index(n['verdict']); D['verdicts'][pm]=n['verdict']
        D['basis'][pm]=D['basis'][pm][:2]+['full']; D['form'][pm]=n['form']
        if n['corrected']: p[19]=n['corrected']
        if n.get('system'): p[6]=D['sys'].index(n['system'])
        if n.get('story'): D['stories'][pm]=n['story']
        D['fulltext']['read']+=1; D['fulltext']['held']+=1 if held else 0
    else:
        D['P']=[q for q in D['P'] if q[0]!=pm]; D['key']=[k for k in D['key'] if k!=pm]; D['fulltext']['read']+=1; D['fulltext']['off']+=1
from counts import counts
D['counts']=counts('APOE4',table('APOE4'),D['counts'])
save(pre,G,post); print(D['fulltext'],D['counts']['vd'])
s=open(DD+'README.md',encoding='utf-8').read(); k=D['fulltext']['read']
s=re.sub(r"On 22 December 2026, \d+ of them were read in full",f"On 22 December 2026, {k} of them were read in full",s)
s=re.sub(r"The other \d+ could not be read: \d+ are in subscription journals with no free copy found, and 3 are in PubMed Central only as scanned pages\.",f"The other {33-k} have not been read: they are in subscription journals with no free copy found.",s)
s=re.sub(r"The other \d+ have not been read:",f"The other {33-k} have not been read:",s)
open(DD+'README.md','w',encoding='utf-8').write(s)
