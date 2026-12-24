import sys,json,csv,io,re; sys.path.insert(0,'.')
from patchlib import *; from rows import *; from counts import counts
pre,G,post,raw=load(); M=json.load(open('meta.json'))
V={ # final (second reader's) call on the deposits claim
"11601499":("Supports","ApoE4 accelerated Aβ deposition in APPsw mice; apoE3 did not change the deposition rate."),
"12451108":("Supports","After brain injury, Aβ deposits in 56% of PDAPP:E4 versus 20% of PDAPP:E3 mice; thioflavine-S amyloid only in E4."),
"15657137":("Supports","Lentiviral apoE4 raised hippocampal Aβ42 and amyloid burden in PDAPP mice; apoE2 markedly reduced Aβ burden."),
"19474305":("Not compared","Brain Aβ levels ranked E4 >> E3 > E2 in PDAPP/TRE mice; amyloid burden by isoform not stated."),
"21368138":("Not compared","ApoE3 and apoE4 each lowered Aβ deposition (89% and 87%) versus apoE-null hAPP-FAD mice; no E4-versus-E3 comparison stated."),
"22159114":("Not compared","Halving human apoE reduced plaque deposition regardless of isoform; own E4-versus-E3 direction not stated."),
"22492035":("Supports","At 12 months, APOE4 mice had higher Aβ and plaque loads than APOE3 mice at either gene dose."),
"22635103":("No difference","In Tg-SwDI mice, APOE2/2 and APOE4/4 gave similar total Aβ, similarly reduced CAA and extensive parenchymal plaques."),
"22993429":("Not compared","Losing one Abca1 copy increased plaques and insoluble Aβ in APP/E4 but not APP/E3 mice."),
"24259049":("Supports","Virally delivered APOE4 exacerbated plaque deposition in plaque-bearing mice; APOE2 did the converse."),
"24972680":("Supports","APP/E4 mice had several-fold greater Aβ plaque load and insoluble Aβ than APP/E2 mice."),
"31623648":("Supports","New APOE knock-in mice crossed to APP/PS1 showed ε4 > ε3 amyloid plaque and Aβ accumulation."),
"36638682":("Not compared","Brain Aβ42 levels rose from 5 months in apoE4 mice and strongly at 21 months in apoE3; no plaque measure."),
"37857162":("Not compared","APP knock-in mice showed APOE genotype-dependent increase in Aβ pathology by 8 months; direction not stated."),
"39528861":("Not compared","Astrocyte-expressed APOE4 and APOE2 both increased fibrillar plaque deposition; relative amount between isoforms not stated."),
"42982855":("Supports","APOE3/4 5xFAD mice had increased Aβ deposition versus APOE3/3 controls; attenuated in APOE2/4 mice."),
}
NOTE="Re-read 22 Dec 2026: a plaque-load comparison, judged against the deposits claim by two readers now that deposits are the unscored outcome box."
def rw(g,fn):
    f=DD+FILES[g][0]; rows=list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline='')))
    rows=fn(rows); o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows); open(f,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
def apoe(rows):
    h=rows[0]; I={k:h.index(k) for k in ('PMID','Call note','Route','Route verdict','Route result','Call')}; n=0
    for r in rows[1:]:
        if r[I['PMID']] in V:
            assert r[I['Route']]=='No step tested' and r[I['Call']]=='direct'
            v=V[r[I['PMID']]]; r[I['Route']]='Deposit formation'; r[I['Route verdict']]=v[0]; r[I['Route result']]=v[1]; r[I['Call note']]=(r[I['Call note']]+' ' if r[I['Call note']] else '')+NOTE; n+=1
        if r[I['PMID']] in('29861287','29632371'): r[I['Call note']]="Re-read 22 Dec 2026 by two readers: kept as partly relevant, because amyloid-β is one of several readouts and not the paper's central aim."
    assert n==16; return rows
rw('APOE4',apoe)
def trem(rows):
    k=[r for r in rows if r[0]!='27710785']; assert len(k)==len(rows)-1; return k
rw('TREM2',trem)
# page data
D=G['APOE4']; T=table('APOE4'); B=base('APOE4',T); have={p[0] for p in D['P']}
for x in T:
    if x['PMID'] in V and V[x['PMID']][0]!='Not compared' and x['PMID'] not in have:
        r=row('APOE4',D,x,M,B); D['P'].append(r); D['key'].append(r[0]); D['verdicts'][r[0]]=VDS[r[17]]; D['basis'][r[0]]=['abstract',M[r[0]]['pmc']]
D['P'].sort(key=lambda p:(p[2],p[14],int(p[0])))
D['counts']=counts('APOE4',T,D['counts'])
print('APOE4',len(D['P']),D['counts'])
D=G['TREM2']; T=table('TREM2'); D['counts']=counts('TREM2',T,D['counts']); n=len(T)
cc={k:sum(x['Call']==k for x in T) for k in('direct','partial','review','not relevant')}
m=D['method']
m,a=re.subn(r'journal not low-rated\. \d+ papers passed\.',f'journal not low-rated. {n} papers passed, after one duplicate record of a paper already listed (PMID 27710785, a republished version with no abstract) was taken out by hand.',m); assert a==1
m,a=re.subn(r'Result for the \d+ papers now listed: [^<]*?not relevant\.',f"Result for the {n} papers now listed: {cc['direct']} direct, {cc['partial']} partly relevant, {cc['review']} reviews, {cc['not relevant']} not relevant.",m); assert a==1
c=D['counts']
m,a=re.subn(r'<b>What is shown\.</b>.*?They are in the data table\.',f"<b>What is shown.</b> Of {c['ontopic']} direct papers on a route, the map shows the {len(D['P'])} that make the comparison: {c['vd']['Supports']} support the claim, {c['vd']['Contradicts']} contradict it, {c['vd']['No difference']} found no difference and {c['vd']['Mixed']} are mixed. A finding of no difference counts against the claim, so it is subtracted in the score like a contradiction; a mixed result is shown and not scored. Not shown: {c['vd']['Not compared']} that made no such comparison. They are in the data table.",m,flags=re.S); assert a==1
D['method']=m; D['log']['13. not a duplicate record of a listed paper']=n
print('TREM2',n,cc,c)
# APOE4 method text
post=rep(post,'''The score of the group <i>More Aβ aggregates</i> now counts aggregation alone.</p>''','''The score of the group <i>More Aβ aggregates</i> now counts aggregation alone. Because the box is the outcome, a paper that only compares how much plaque there is belongs in it as well. Sixteen direct papers that compare APOE4 with another variant on plaque load had been left off as no step tested; two readers read their abstracts again against the deposits claim, the second sceptical and seeing the first answer, and the second changed 4 of 16 calls. Eight support the claim and one found no difference, and these nine are now in the box; seven do not state the comparison for their own plaque data in the abstract and stay in the data table. The same two readers re-read Lin 2018 (<i>Neuron</i>) and Wang 2018 (<i>Nat Med</i>), two human stem-cell papers called partly relevant; both readers kept that call, since amyloid-β is one of several readouts in each, so they are not on the map.</p>''')
save(pre,G,post)
p=DD+'README.md'; s=open(p,encoding='utf-8').read(); a="same kind of list for TREM2: 111 papers"; assert a in s; open(p,'w',encoding='utf-8').write(s.replace(a,"same kind of list for TREM2: 110 papers"))
