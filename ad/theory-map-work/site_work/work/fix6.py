import sys; sys.path.insert(0,'.')
from patchlib import *
pre,G,post,raw=load()
# the outcome (deposits) is not drawn on the map; its papers stay in the timeline, chart and data table
post=rep(post,'''  D.groups.forEach(g=>{const a=o; o+=hd; g[1].forEach(r=>{Y[r]=o+rowH/2; o+=rowH});''','''  D.groups.forEach(g=>{if(g[2]){GB.push(null);return} const a=o; o+=hd; g[1].forEach(r=>{Y[r]=o+rowH/2; o+=rowH});''')
post=rep(post,'''D.groups.forEach((g,k)=>{const [a,b]=GB[k], n=g[1].reduce((x,r)=>x+sc[r],0);
    if(g[2]){s+=''','''D.groups.forEach((g,k)=>{if(g[2])return; const [a,b]=GB[k], n=g[1].reduce((x,r)=>x+sc[r],0);
    if(g[2]){s+=''')
post=rep(post,'''  for(let i=0;i<NT;i++){
    const yy=y(i)-BH/2, cls=''','''  for(let i=0;i<NT;i++){
    if(OUT.has(i)) continue;
    const yy=y(i)-BH/2, cls=''')
post=rep(post,'''The last box is not a route: papers that compare how much deposit builds up measure the outcome that every route predicts, so they are shown and not scored. Click a box''','''Papers that only compare how much deposit builds up measure the outcome that every route predicts, so deposits are not a route on this map; those papers are in the timeline below. Click a box''')
post=rep(post,'''function stats(F){
  const c=D.counts,''','''function stats(F){
  const OUT=new Set(D.groups.filter(g=>g[2]).flatMap(g=>g[1])); F=F.filter(p=>!OUT.has(p[10]));
  const c=D.counts,''')
post=rep(post,'''on=F.length<D.P.length?" (with these filters)":"";''','''on=F.length<D.P.filter(p=>!OUT.has(p[10])).length?" (with these filters)":"";''')
post=rep(post,'''So <i>${esc(TH[2])}</i> is drawn apart from the routes, its papers are shown with their verdicts, and it has no score and cannot carry the ★.''','''So <i>${esc(TH[2])}</i> is not drawn on the map and has no score. Its papers are in the timeline and the chart with their verdicts, and are not in the counts at the top of the page.''')
post=rep(post,'''Because the box is the outcome, a paper that only compares how much plaque there is belongs in it as well.''','''Because deposits are the outcome, a paper that only compares how much plaque there is belongs with them as well.''')
post=rep(post,'''and these nine are now in the box;''','''and these nine are now in the timeline under deposits;''')
post=rep(post,'''`${K.length-nL} papers that test a route's claim${nL?''','''`${K.length-nL} papers that test a route's claim or compare deposits, the outcome${nL?''')
for g in ('SORL1','TREM2'):
    a="So <i>More Aβ deposits</i> is drawn apart from the routes, its papers are shown with their verdicts, and it has no score and cannot carry the ★."
    assert G[g]['method'].count(a)==1; G[g]['method']=G[g]['method'].replace(a,"So <i>More Aβ deposits</i> is not drawn on the map and has no score. Its papers are in the timeline and the chart with their verdicts, and are not in the counts at the top of the page.")
save(pre,G,post)
