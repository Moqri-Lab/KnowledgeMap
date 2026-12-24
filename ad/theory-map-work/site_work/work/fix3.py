import sys,json,re; sys.path.insert(0,'.')
from patchlib import *
pre,G,post,raw=load()
for g in G:
    assert G[g]['groups']==[["More Aβ made",[3]],["More Aβ aggregates",[0,2]],["Less Aβ removed",[4,1,5]]]
    G[g]['groups']=[["More Aβ made",[3]],["More Aβ aggregates",[0]],["Less Aβ removed",[4,1,5]],["The outcome, not a route",[2],1]]
# layout: taller boxes with a third line for the systems; outcome group is not scored and has no connector
post=rep(post,'''const W=770,rowH=44,top=6,gap=12,hd=26,pad=8,cx=150,cw=470,bx=cx+10,bw=cw-20,mx=Math.max(1,...sc.slice(0,NT));''','''const OUT=new Set(D.groups.filter(g=>g[2]).flatMap(g=>g[1])), scored=[...Array(NT).keys()].filter(i=>!OUT.has(i));
  const sysmix=i=>{const m={};F.forEach(p=>{if(p[10]==i)m[p[6]]=(m[p[6]]||0)+1});return Object.entries(m).sort((a,b)=>b[1]-a[1]).map(([k,n])=>`${n} ${D.sys[k].toLowerCase()}`).join(" · ")};
  const W=770,BH=50,rowH=58,top=6,gap=12,hd=26,pad=8,cx=150,cw=470,bx=cx+10,bw=cw-20,mx=Math.max(1,...scored.map(i=>sc[i]));''')
post=rep(post,'''o+=pad-(rowH-36); GB.push([a,o]); o+=gap});''','''o+=pad-(rowH-BH); GB.push([a,o]); o+=gap});''')
post=rep(post,'''const gmax=Math.max(...D.groups.map(g=>g[1].reduce((x,r)=>x+sc[r],0))), rmax=Math.max(...sc.slice(0,NT));''','''const gmax=Math.max(...D.groups.filter(g=>!g[2]).map(g=>g[1].reduce((x,r)=>x+sc[r],0))), rmax=Math.max(...scored.map(i=>sc[i]));''')
post=rep(post,'''D.groups.forEach((g,k)=>{const [a,b]=GB[k], n=g[1].reduce((x,r)=>x+sc[r],0);
    s+=`<g><rect''','''D.groups.forEach((g,k)=>{const [a,b]=GB[k], n=g[1].reduce((x,r)=>x+sc[r],0);
    if(g[2]){s+=`<g><rect x="${cx}" y="${a}" width="${cw}" height="${b-a}" rx="8" style="fill:none;stroke:var(--axis);stroke-dasharray:5 4"/><text x="${cx+12}" y="${a+17}" font-size="12.5" font-weight="650">${esc(g[0])}</text><text x="${cx+cw-12}" y="${a+17}" text-anchor="end" font-size="11" style="fill:var(--ink2)">what every route predicts · not scored</text></g>`;return}
    s+=`<g><rect''')
post=rep(post,'''    if(dir[i]) s+=`<g${d} fill="none"''','''    if(dir[i]&&!OUT.has(i)) s+=`<g${d} fill="none"''')
post=rep(post,'''const yy=y(i)-18, cls=''','''const yy=y(i)-BH/2, cls=''')
post=rep(post,'''<rect class="bg" x="${bx}" y="${yy}" width="${bw}" height="36" rx="5"/><rect x="${bx}" y="${yy}" width="5" height="36" rx="2" fill="${col(i)}"/>''','''<rect class="bg" x="${bx}" y="${yy}" width="${bw}" height="${BH}" rx="5"/><rect x="${bx}" y="${yy}" width="5" height="${BH}" rx="2" fill="${col(i)}"/>''')
post=rep(post,'''± ${vt[i][3]} mixed`:""}</text>${sc[i]==rmax&&rmax>0?`<rect x="${bx}" y="${yy}" width="${bw}" height="36" rx="5"''','''± ${vt[i][3]} mixed`:""}</text>
      <text x="${bx+14}" y="${yy+43}" font-size="11" style="fill:var(--ink2)">${dir[i]?"In: "+sysmix(i):"No paper"}</text>${sc[i]==rmax&&rmax>0&&!OUT.has(i)?`<rect x="${bx}" y="${yy}" width="${bw}" height="${BH}" rx="5"''')
post=rep(post,'''<text x="${bx+bw-10}" y="${yy+22}" font-size="14" font-weight="650" text-anchor="end">${sc[i]>0?"+":""}${sc[i]}</text></g>`;''','''${OUT.has(i)?`<text x="${bx+bw-10}" y="${yy+BH/2+4}" font-size="11" text-anchor="end" style="fill:var(--ink2)">not scored</text>`:`<text x="${bx+bw-10}" y="${yy+BH/2+5}" font-size="14" font-weight="650" text-anchor="end">${sc[i]>0?"+":""}${sc[i]}</text>`}</g>`;''')
post=rep(post,'''Each route is one step in the life of Aβ, and sits in the box for what happens to it: more is made, more aggregates, or less is removed. Click a box to select it; click again to clear.`;''','''Each route is one step in the life of Aβ, and sits in the box for what happens to it: more is made, more aggregates, or less is removed. Under each route is the kind of system its papers used. The last box is not a route: papers that compare how much deposit builds up measure the outcome that every route predicts, so they are shown and not scored. Click a box to select it; click again to clear.`;''')
# method text
post=rep(post,'''  <p><b>How the routes were set.</b>''','''  <p><b>Deposits are the outcome.</b> More deposit with APOE4 is what each route sets out to explain, and a paper that finds it is consistent with every route. So <i>${esc(TH[2])}</i> is drawn apart from the routes, its papers are shown with their verdicts, and it has no score and cannot carry the ★. The score of the group <i>More Aβ aggregates</i> now counts aggregation alone.</p>
  <p><b>How the routes were set.</b>''')
add=" <p><b>Deposits are the outcome.</b> More deposit is what each route sets out to explain, and a paper that finds it is consistent with every route. So <i>More Aβ deposits</i> is drawn apart from the routes, its papers are shown with their verdicts, and it has no score and cannot carry the ★.</p>"
for g in ('SORL1','TREM2'):
    m=G[g]['method']; k=m.index('<p><b>What is shown.</b>'); G[g]['method']=m[:k]+add.strip()+' '+m[k:]
save(pre,G,post)
