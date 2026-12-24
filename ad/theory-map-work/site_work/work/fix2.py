import sys,json; sys.path.insert(0,'.')
from patchlib import *; from rows import *
pre,G,post,raw=load(); M=json.load(open('meta.json'))
added={}
for g in G:
    D=G[g]; T=table(g); B=base(g,T); have={p[0] for p in D['P']}
    new=[row(g,D,x,M,B) for x in T if x['Call']=='direct' and x['Route'] in ROUTE and x['Route verdict'] in('No difference','Mixed') and x['PMID'] not in have]
    for r in new:
        D['P'].append(r); D['key'].append(r[0]); D['verdicts'][r[0]]=VDS[r[17]]
        x=next(t for t in T if t['PMID']==r[0]); D['basis'][r[0]]=[x.get('Read from','abstract').replace('title only','title') or 'abstract', M[r[0]]['pmc']]
    D['P'].sort(key=lambda p:(p[2],p[14],int(p[0])))
    added[g]=[(r[1],r[2],VDS[r[17]],D['theories'][r[10]][0]) for r in new]
    assert sum(1 for p in D['P'] if p[17]==2)==D['counts']['vd']['No difference'] and sum(1 for p in D['P'] if p[17]==3)==D['counts']['vd']['Mixed'], g
print(json.dumps(added,ensure_ascii=False,indent=1))
print('basis kinds',{g:sorted({v[0] for v in G[g]['basis'].values()}) for g in G})
# --- page code
post=rep(post,'''const VS=["✓","✕","=","±","–"]; const sc=vt.map(v=>v[0]-v[1]);''','''const VS=["✓","✕","=","±","–"]; const sc=vt.map(v=>v[0]-v[1]-v[2]);''')
post=rep(post,'''<text x="${bx+14}" y="${yy+29}" font-size="11" style="fill:var(--ink2)">✓ ${vt[i][0]} support   ✕ ${vt[i][1]} contradict</text>''','''<text x="${bx+14}" y="${yy+29}" font-size="11" style="fill:var(--ink2)">✓ ${vt[i][0]} support   ✕ ${vt[i][1]} contradict   = ${vt[i][2]} no difference${vt[i][3]?`   ± ${vt[i][3]} mixed`:""}</text>''')
# the badge moves to the first line so the counts line is free
post=rep(post,'''<g pointer-events="none"><rect x="${bx+bw-216}" y="${yy+9}" width="160" height="18" rx="9" fill="${col(i)}"/><text x="${bx+bw-136}" y="${yy+22}" text-anchor="middle" font-size="10.5" font-weight="700" style="fill:#fff">★ HIGHEST NET SUPPORT</text></g>''','''<g pointer-events="none"><rect x="${bx+bw-206}" y="${yy+3}" width="150" height="15" rx="7.5" fill="${col(i)}"/><text x="${bx+bw-131}" y="${yy+14}" text-anchor="middle" font-size="9.5" font-weight="700" style="fill:#fff">★ HIGHEST NET SUPPORT</text></g>''')
post=rep(post,'''[F.filter(p=>p[17]==1).length,"contradict it"],[c.screened,"papers screened"]]''','''[F.filter(p=>p[17]==1).length,"contradict it"],[F.filter(p=>p[17]==2).length,"find no difference"],[c.screened,"papers screened"]]''')
post=rep(post,'''["vd","Verdict on the claim",["Supports","Contradicts"],"Either"]]''','''["vd","Verdict on the claim",D.vds.slice(0,4),"Any"]]''')
post=rep(post,'''+`<br>Not shown: ${D.counts.vd["No difference"]} papers that ${D.gene.nodiff}, ${D.counts.vd["Mixed"]} with mixed results and ${D.counts.vd["Not compared"]} that ${D.gene.notcmp}.`;''','''+`<br>Not shown: ${D.counts.vd["Not compared"]} papers that ${D.gene.notcmp}.`;''')
post=rep(post,'''`${K.length-nL} papers that support or contradict a route's claim${nL?''','''`${K.length-nL} papers that test a route's claim${nL?''')
post=rep(post,'''Line thickness is the route's score: papers that support its claim minus papers that contradict it (the number on the right of each box). The route with the highest score is filled and marked ★, and its group is outlined. Only papers that compare ${D.gene.compare} on the step and find a difference are shown: for the claim (✓) or against it (✕).''','''Line thickness is the route's score: papers that support its claim (✓) minus papers that contradict it (✕) or find no difference (=); the score is the number on the right of each box. Papers with a mixed result (±) are shown and not scored. The route with the highest score is filled and marked ★, and its group is outlined. Only papers that compare ${D.gene.compare} on the step are shown.''')
post=rep(post,'''Of ${c.ontopic} direct papers that test a step, the map shows the ${D.P.length} whose verdict is supports or contradicts. The ${c.vd["No difference"]} that found no difference between variants, the ${c.vd["Mixed"]} mixed and the ${c.vd["Not compared"]} that did not compare variants are in the data table with their verdicts. A finding of no difference also counts against a claim, so the ✕ count understates the evidence against each route.''','''Of ${c.ontopic} direct papers that test a step, the map shows the ${D.P.length} that compare variants on it: ${c.vd["Supports"]} support the claim, ${c.vd["Contradicts"]} contradict it, ${c.vd["No difference"]} found no difference and ${c.vd["Mixed"]} are mixed. A finding of no difference counts against the claim, so it is subtracted in the score like a contradiction; a mixed result is shown and not scored. The ${c.vd["Not compared"]} that did not compare variants are in the data table with their verdicts. The score is a count of papers: it does not weigh the size of a study, its system or how directly it tests the step.''')
VD_OLD='''const VD={"Supports":["✓","Supports the route","The result goes the way the route claims"],"Contradicts":["✕","Contradicts the route","The result goes the other way, or the route is ruled out"],"No difference":["=","No difference between variants","The two forms behave alike"]'''
VD_NEW='''const VD={"Supports":["✓","Supports the route","The result goes the way the route claims"],"Contradicts":["✕","Contradicts the route","The result goes the other way, or the route is ruled out"],"No difference":["=","No difference","The two forms behave alike on this step; counted against the route"]'''
post=rep(post,VD_OLD,VD_NEW)
# static method text of the other genes
for g,(nd,mx,nc) in {'SORL1':(1,0,4),'TREM2':(1,2,3)}.items():
    D=G[g]; n=len(D['P']); c=D['counts']['vd']
    import re
    m=re.search(r'<b>What is shown\.</b>.*?They are in the data table\.',D['method'],re.S)
    assert m,g; print(g,'old:',m.group(0))
    D['method']=D['method'].replace(m.group(0),f"<b>What is shown.</b> Of {D['counts']['ontopic']} direct papers on a route, the map shows the {n} that make the comparison: {c['Supports']} support the claim, {c['Contradicts']} contradict it, {c['No difference']} found no difference and {c['Mixed']} are mixed. A finding of no difference counts against the claim, so it is subtracted in the score like a contradiction; a mixed result is shown and not scored. Not shown: {c['Not compared']} that made no such comparison. They are in the data table.")
save(pre,G,post)
