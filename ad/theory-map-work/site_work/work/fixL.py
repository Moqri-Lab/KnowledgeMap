import sys; sys.path.insert(0,'.')
from patchlib import *
pre,G,post,raw=load()
# the diagram always fits its card; on a phone it switches to a compact stack with no side nodes
pre=rep(pre,'''#routes{overflow-x:auto}#routes svg{min-width:640px}''','''#routes svg{max-width:770px;margin:0 auto}''')
post=rep(post,'''const W=770,BH=50,rowH=58,top=6,gap=12,hd=26,pad=8,cx=150,cw=470,bx=cx+10,bw=cw-20,''','''const NAR=$("routes").clientWidth<440;
  const W=NAR?390:770,BH=50,rowH=58,top=6,gap=12,hd=26,pad=8,cx=NAR?5:150,cw=NAR?380:470,bx=cx+10,bw=cw-20,''')
post=rep(post,'''style="fill:var(--ink2)">what every route predicts · not scored</text></g>`;return}''','''style="fill:var(--ink2)">${NAR?"":"what every route predicts · not scored"}</text></g>`;return}''')
post=rep(post,'''    if(dir[i]&&!OUT.has(i)) s+=''','''    if(dir[i]&&!OUT.has(i)&&!NAR) s+=''')
post=rep(post,'''  s+=`<g><rect x="4" y="${cy-24}" width="100" height="48" rx="6"''','''  if(!NAR) s+=`<g><rect x="4" y="${cy-24}" width="100" height="48" rx="6"''')
post=rep(post,'''  s+=`<g><rect x="${W-104}" y="${cy-24}" width="100" height="48" rx="6"''','''  if(!NAR) s+=`<g><rect x="${W-104}" y="${cy-24}" width="100" height="48" rx="6"''')
post=rep(post,'''<g pointer-events="none"><rect x="${bx+bw-206}" y="${yy+3}" width="150" height="15" rx="7.5" fill="${col(i)}"/><text x="${bx+bw-131}" y="${yy+14}" text-anchor="middle" font-size="9.5" font-weight="700" style="fill:#fff">★ HIGHEST NET SUPPORT</text></g>''','''<g pointer-events="none"><rect x="${bx+bw-(NAR?126:206)}" y="${yy+3}" width="${NAR?70:150}" height="15" rx="7.5" fill="${col(i)}"/><text x="${bx+bw-(NAR?91:131)}" y="${yy+14}" text-anchor="middle" font-size="9.5" font-weight="700" style="fill:#fff">${NAR?"★ HIGHEST":"★ HIGHEST NET SUPPORT"}</text></g>''')
post=rep(post,'''setGene(Object.keys(GENES)[0]);''','''setGene(Object.keys(GENES)[0]);
let narrowWas=$("routes").clientWidth<440; addEventListener("resize",()=>{const n=$("routes").clientWidth<440;if(n!=narrowWas){narrowWas=n;render()}});''')
save(pre,G,post)
