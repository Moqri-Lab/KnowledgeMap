from patchlib import *
pre,G,post,raw=load()
assert dump(G)==raw, 'roundtrip differs'
# a) star only for a positive, real maximum
post=rep(post,'''stroke:${n==gmax?"var(--ink)":"var(--axis)"};stroke-width:${n==gmax?2.5:1}"/>''','''stroke:${n==gmax&&gmax>0?"var(--ink)":"var(--axis)"};stroke-width:${n==gmax&&gmax>0?2.5:1}"/>''')
post=rep(post,'''style="fill:var(--ink2)${n==gmax?";font-weight:650;fill:var(--ink)":""}">${n==gmax?"★ highest group · ":""}score''','''style="fill:var(--ink2)${n==gmax&&gmax>0?";font-weight:650;fill:var(--ink)":""}">${n==gmax&&gmax>0?"★ highest group · ":""}score''')
# b) filter options with no paper are left out
post=rep(post,'''["vd","Verdict on the claim",["Supports","Contradicts"],"Either"]].filter(d=>d[2].length);''','''["vd","Verdict on the claim",["Supports","Contradicts"],"Either"]].filter(d=>d[2].length);
  const FI={sys:6,cmp:7,cau:8,av:15,vd:17}, has=(k,i)=>D.P.some(p=>p[FI[k]]==i);''')
post=rep(post,'''${opts.map((o,i)=>`<option value="${i}">${esc(o)}</option>`).join("")}</select></label>`).join("");''','''${opts.map((o,i)=>has(k,i)?`<option value="${i}">${esc(o)}</option>`:"").join("")}</select></label>`).join("");''')
# c) headline counts follow the filters
post=rep(post,'''function stats(){
  const c=D.counts;
  $("stats").innerHTML=[[D.P.filter(p=>p[17]==0).length,"papers support a route's claim"],[D.P.filter(p=>p[17]==1).length,"contradict it"],[c.screened,"papers screened"]]''','''function stats(F){
  const c=D.counts, on=F.length<D.P.length?" (with these filters)":"";
  $("stats").innerHTML=[[F.filter(p=>p[17]==0).length,"papers support a route's claim"+on],[F.filter(p=>p[17]==1).length,"contradict it"],[c.screened,"papers screened"]]''')
post=rep(post,'''function render(){const F=filtered();routes(F);chart(F);timeline(F)}''','''function render(){const F=filtered();stats(F);routes(F);chart(F);timeline(F)}''')
post=rep(post,'''  stats();filters();method();render();''','''  filters();method();render();
  const base="https://moqri-lab.org/KnowledgeMap/ad/apoe4-amyloid-theory-map/data/", file={APOE4:"candidates_screened.csv",SORL1:"sorl1_candidates_screened.csv",TREM2:"trem2_candidates_screened.csv"}[g];
  $("dataLinks").innerHTML=`Every screened paper, shown or not, with each reader's call: <a href="${base}${file}">data table for ${esc(g)} (CSV)</a> · <a href="https://github.com/Moqri-Lab/KnowledgeMap/tree/main/ad/apoe4-amyloid-theory-map">page and data on GitHub</a>`;''')
# d) phone: the route diagram keeps a readable size and scrolls sideways
pre=rep(pre,'''svg{display:block;width:100%;height:auto}''','''svg{display:block;width:100%;height:auto}#routes{overflow-x:auto}#routes svg{min-width:640px}''')
# e) links to the data table and the repository
pre=rep(pre,'''<div class="filters" id="filters"></div>''','''<p class="sub" id="dataLinks"></p>
<div class="filters" id="filters"></div>''')
# f) the three direct papers the page did not account for; hand-written files are not public
G['APOE4']['counts']['otherremoval']=3
post=rep(post,'''A finding of no difference also counts against a claim, so the ✕ count understates the evidence against each route.</p>''','''A finding of no difference also counts against a claim, so the ✕ count understates the evidence against each route. A further ${c.otherremoval} direct papers are on a removal step that fits none of the three exits; they are in the data table and not on the map.</p>''')
post=rep(post,'''low-rated journals and items that were not peer reviewed. Calls near a boundary are soft, and papers judged not relevant had one reader.</p>''','''low-rated journals and items that were not peer reviewed. Calls near a boundary are soft, and papers judged not relevant had one reader. The build scripts and the hand-written files named above (<code>manual/…</code>) are not in the public repository; the data table is.</p>''')
save(pre,G,post)
