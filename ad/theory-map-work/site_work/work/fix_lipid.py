import sys,json,csv,io,re; sys.path.insert(0,'.')
from patchlib import *; from rows import *; from counts import counts
pre,G,post,raw=load(); D=G['APOE4']; M=json.load(open('meta.json'))
BACK={"16344478":"Lipid-poor apoE4 raised Aβ production about twice as much as apoE3; on lipoprotein particles the two were equal.",
      "39394110":"Recombinant apoE4 failed to boost Aβ transport that apoE3 (Aβ40) and apoE2 (Aβ42) each increased; cells of the three genotypes transported alike."}
FORM={"25207746":"mostly lipid-free recombinant apoE; lipidated apoE gave the same order",
"28111074":"recombinant apoE added to the medium at 10 µg/ml",
"21715678":"the mice's own human apoE, in its native lipidated form",
"34450034":"apoE in medium conditioned by astrocytes, in its native form",
"22848551":"the mice's own human apoE, in its native lipidated form",
"16344478":"lipid-free and lipid-poor recombinant apoE; on lipoprotein particles apoE3 and apoE4 did not differ",
"30340601":"lipidated apoE from astrocytes",
"17428983":"lipid-free recombinant apoE",
"39394110":"recombinant apoE, essentially unlipidated; cells making their own apoE did not differ between APOE4 and APOE3",
"40164781":"apoE made by the microglia themselves",
"19033669":"lipid-poor recombinant apoE and lipidated apoE from astrocytes; apoE4 was slower with both",
"19295164":"apoE made by the macrophages themselves",
"23100439":"apoE made by the cells, and purified lipidated apoE; same order with both",
"25918154":"unlipidated recombinant apoE; with lipidated apoE the gap nearly closes",
"29946028":"apoE made by the astrocytes themselves",
"28994390":"recombinant unlipidated apoE","37155564":"recombinant unlipidated apoE"}
f=DD+FILES['APOE4'][0]; rows=list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline=''))); h=rows[0]
if 'ApoE form (from the full text)' not in h: h.append('ApoE form (from the full text)'); [r.append('') for r in rows[1:]]
I={k:h.index(k) for k in h}
for r in rows[1:]:
    pm=r[0]
    if pm in FORM: r[I['ApoE form (from the full text)']]=FORM[pm]
    if pm in BACK:
        assert r[I['Route verdict']]=='Mixed'; r[I['Route verdict']]='Supports'; r[I['Route result']]=BACK[pm]
        r[I['Call note']]+=" Counted as support again on 22 Dec 2026: a difference seen with lipid-free or lipid-poor apoE counts, and the form of apoE is noted."
o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows); open(f,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
T=table('APOE4'); B=base('APOE4',T); have={p[0] for p in D['P']}
for x in T:
    if x['PMID'] in BACK and x['PMID'] not in have:
        r=row('APOE4',D,x,M,B); D['P'].append(r); D['key'].append(r[0]); D['verdicts'][r[0]]='Supports'; D['basis'][r[0]]=['abstract',M[r[0]]['pmc'],'full']
D['P'].sort(key=lambda p:(p[2],p[14],int(p[0])))
D['counts']=counts('APOE4',T,D['counts']); D['form']={k:v for k,v in FORM.items() if any(p[0]==k for p in D['P'])}
D['fulltext']={'read':17,'held':13,'off':2,'lipid':2,'date':'2026-12-22'}
print(len(D['P']),D['counts']['vd'],len(D['form']))
post=rep(post,'''${D.basis[p[0]][2]?"the abstract, and the full text: read in full, and the verdict holds":''','''${D.basis[p[0]][2]?"the abstract, and a reading of the full text":''')
post=rep(post,'''<div class="find">${esc(p[11])}</div>''','''<div class="find">${esc(p[11])}</div>${D.form&&D.form[p[0]]?`<div class="meta"><b>ApoE used:</b> ${esc(D.form[p[0]])}.</div>`:""}''')
a=post.index('  <p><b>What each entry rests on.</b>'); b=post.index('  <p><b>Phases.</b>')
post=post[:a]+'''  <p><b>What each entry rests on.</b> The readers who set the verdicts saw titles and abstracts only. ${D.fulltext?`On ${esc(D.fulltext.date)}, ${D.fulltext.read} of the papers then on the map were read in full, each by one reader, against their verdict (<code>data/fulltext_check.csv</code>). ${D.fulltext.held} verdicts held. ${D.fulltext.off} papers turned out not to compare apoE4 with another variant on the step, and have left the map. In ${D.fulltext.lipid} others the difference was seen with lipid-free or lipid-poor apoE and not with apoE on lipoprotein particles or made by the cells. A difference seen with lipid-free apoE counts as support, so these stay on the map, and for every paper read in full the timeline says which form of apoE was used. The papers that were not read are in subscription journals with no free copy, or are scanned pages; their form of apoE is not given.`:"No entry has been checked against the full paper."} Each timeline entry says what it rests on, and links to the free full text where PubMed Central has one.</p>
'''+post[b:]
save(pre,G,post)
# check table and README
f2=DD+'fulltext_check.csv'; rows=list(csv.reader(io.StringIO(open(f2,'rb').read().decode('utf-8-sig'),newline=''))); h=rows[0]
if 'On the map as' not in h:
    h+=['ApoE form','On the map as']
    for r in rows[1:]:
        pm=r[0]; r.append(FORM.get(pm,''))
        r.append('Supports (the difference is seen with lipid-free or lipid-poor apoE, which counts)' if pm in BACK else 'Off the map' if pm in('28994390','37155564') else r[3])
o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows); open(f2,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
p=DD+'README.md'; s=open(p,encoding='utf-8').read(); x="The four papers whose verdict changed have left the map; their rows in `candidates_screened.csv` carry the new verdict and a note."; assert x in s
open(p,'w',encoding='utf-8').write(s.replace(x,"Two papers that turned out not to compare apoE4 with another variant on the step have left the map. Two others, where the difference was seen only with lipid-free or lipid-poor apoE, stay on it as support: a difference seen with lipid-free apoE counts, and the form of apoE used is recorded in the last column of `candidates_screened.csv` for every paper read in full."))
