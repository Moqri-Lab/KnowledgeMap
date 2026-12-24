# Take a paper off the map because its full text could not be obtained. usage: python3 -I drop_noaccess.py PMID
import sys,csv,io; sys.path.insert(0,'.')
from patchlib import *; from rows import *
pm=sys.argv[1]
pre,G,post,raw=load(); D=G['APOE4']
def rd(f): return list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline='')))
def w(f,rows):
    o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows); open(f,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
NOTE="Taken off the map on 22 Dec 2026: the full text could not be obtained, so the abstract's verdict could not be checked."
f=DD+'fulltext_check.csv'; rows=rd(f); h=rows[0]; I={k:h.index(k) for k in h}
for r in rows[1:]:
    if r[0]==pm:
        assert r[I['Verdict from the full text']]=='not read'
        r[I['Full text read from']]='Full text not accessible'; r[I['On the map as']]='Off the map (full text not accessible)'
w(f,rows)
f=DD+FILES['APOE4'][0]; rows=rd(f); h=rows[0]; I={k:h.index(k) for k in h}
for r in rows[1:]:
    if r[0]==pm: r[I['Call note']]=(r[I['Call note']]+' ' if r[I['Call note']] else '')+NOTE
w(f,rows)
n=len(D['P']); D['P']=[p for p in D['P'] if p[0]!=pm]; assert len(D['P'])==n-1
D['key']=[k for k in D['key'] if k!=pm]
D['fulltext']['noaccess']=D['fulltext'].get('noaccess',0)+1
save(pre,G,post); print(D['fulltext'], len([p for p in D['P'] if p[10]!=2]))
