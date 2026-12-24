# Record one more full-text reading (verdict holds). usage: edit NEW below.
import sys,json,csv,io; sys.path.insert(0,'.')
from patchlib import *; from rows import *
NEW=json.load(open('new.json'))
pre,G,post,raw=load(); D=G['APOE4']
f=DD+'fulltext_check.csv'; rows=list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline=''))); h=rows[0]; I={k:h.index(k) for k in h}
for r in rows[1:]:
    if r[0] in NEW:
        n=NEW[r[0]]; assert r[I['Verdict from the full text']]=='not read'
        r[I['Verdict from the full text']]=n['verdict']; r[I['Agree']]='yes' if n['verdict']==r[I['Verdict from the abstract']] else 'NO'
        r[I['Deciding evidence in the full text']]=n['evidence']; r[I['Corrected one-line result']]=n['corrected']; r[I['Note on the system']]=n['sysnote']; r[I['What the abstract leaves out']]=n['caveats']; r[I['Results on other steps']]=n['other']; r[I["Reader's confidence"]]=n['conf']; r[I['Full text read from']]=n['src']; r[I['Licence']]=n['lic']; r[I['ApoE form']]=n['form']
def w(f,rows):
    o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows); open(f,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
w(f,rows)
f=DD+FILES['APOE4'][0]; rows=list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline=''))); h=rows[0]; I={k:h.index(k) for k in h}
for r in rows[1:]:
    if r[0] in NEW:
        r[I['ApoE form (from the full text)']]=NEW[r[0]]['form']
        if NEW[r[0]]['corrected']: r[I['Route result']]=NEW[r[0]]['corrected']
        r[I['Call note']]=r[I['Call note']]; r[I['Call note']]=(r[I['Call note']]+' ' if r[I['Call note']] else '')+"Full-text reading 22 Dec 2026: verdict holds (see fulltext_check.csv)."
w(f,rows)
for pm,n in NEW.items():
    assert any(p[0]==pm for p in D['P']); D['basis'][pm]=D['basis'][pm][:2]+['full']
    for p in D['P']:
        if p[0]==pm and n['corrected']: p[19]=n['corrected']
    D['form'][pm]=n['form'] if False else D['form'].get(pm,''); D['form'][pm]=n['form']; D['fulltext']['read']+=1; D['fulltext']['held']+=1
save(pre,G,post); print(D['fulltext'])
s=open(DD+'README.md',encoding='utf-8').read()
import re
s2=re.sub(r"On 22 December 2026, \d+ of them were read in full",f"On 22 December 2026, {D['fulltext']['read']} of them were read in full",s)
s2=re.sub(r"The other \d+ could not be read: \d+ are in subscription journals with no free copy found, and 3 are",f"The other {33-D['fulltext']['read']} could not be read: {33-D['fulltext']['read']-3} are in subscription journals with no free copy found, and 3 are",s2)
s2=s2.replace("The other 10 that were read are free to read but not free to redistribute","The others that were read are free to read, or were supplied as PDFs, but are not free to redistribute")
open(DD+'README.md','w',encoding='utf-8').write(s2); print(s!=s2)
