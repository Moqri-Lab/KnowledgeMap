import sys,json; sys.path.insert(0,'.')
from patchlib import *
pre,G,post,raw=load()
G['APOE4']['prologue']={"title":"Prologue: how APOE came into the picture","items":[
 ["1991–1992","ApoE, a protein that carries fats, is found in the plaques and vessel amyloid of Alzheimer brains, and then in every kind of amyloid tested. It is proposed to help proteins fold into amyloid.",[["Namba 1991","2029618"],["Wisniewski 1992","1625800"]]],
 ["1993","The gene follows. The ε4 variant of APOE is far more common in families with late-onset Alzheimer's, and risk rises with each copy carried. ApoE in spinal fluid binds Aβ tightly.",[["Strittmatter 1993","8446617"],["Corder 1993","8346443"]]],
 ["1993","At autopsy, carriers of ε4 have more amyloid in the cortex. This is the observation the map sets out to explain.",[["Schmechel 1993","8415756"],["Rebeck 1993","8398148"]]],
 ["1994","The ε2 variant turns out to protect.",[["Corder 1994","7920638"]]]],
 "end":"The papers below start here: what does apoE4 do to Aβ that apoE3 and apoE2 do not?"}
G['SORL1']['prologue']={"title":"Prologue: how SORL1 came into the picture","items":[
 ["2004","SORLA (also called LR11), a receptor that sorts proteins inside neurons, is found to be reduced in Alzheimer brains.",[["Scherzer 2004","15313836"]]],
 ["2005","SORLA binds the precursor protein APP and holds it away from the enzymes that cut it into Aβ.",[["Andersen 2005","16174740"]]],
 ["2007","Inherited variants in its gene, SORL1, are tied to late-onset Alzheimer's.",[["Rogaeva 2007","17220890"]]],
 ["2012","Rare variants that are likely to disable the gene are found in families with early-onset disease.",[["Pottier 2012","22472873"]]]],
 "end":"The papers below ask what losing SORLA does to Aβ."}
G['TREM2']['prologue']={"title":"Prologue: how TREM2 came into the picture","items":[
 ["2002","People who inherit two disabled copies of TREM2, or of its signalling partner, develop Nasu-Hakola disease: bone cysts and dementia in mid-life.",[["Paloneva 2002","12080485"]]],
 ["2013","Two studies find that rare TREM2 variants, R47H above all, raise the risk of Alzheimer's about threefold, close to the effect of one copy of APOE4.",[["Guerreiro 2013","23150934"],["Jonsson 2013","23150908"]]],
 ["2013","TREM2 is a receptor on microglia, the brain's immune cells. The finding points at how the brain responds to amyloid, more than at how Aβ is made.",[]]],
 "end":"The papers below ask what losing TREM2 does to Aβ, starting with mice that lack it."}
pre=rep(pre,'''.tl .row{display:contents}''','''.tl .row{display:contents}
.pro{margin-top:14px;padding:12px 16px;border:1px solid var(--border);border-left:4px solid var(--accent);border-radius:10px;font-size:14.5px}
.pro b.t{display:block;font-size:16px;margin-bottom:6px}.pro .pi{display:grid;grid-template-columns:86px 1fr;gap:2px 12px;margin:5px 0}.pro .py{font-weight:700}.pro .src{color:var(--ink2);font-size:13px}.pro .end{margin-top:8px;color:var(--ink2)}''')
pre=rep(pre,''' <div id="timeline"></div>''',''' <div id="prologue"></div>
 <div id="timeline"></div>''')
post=rep(post,'''function render(){''','''function prologue(){
  const p=D.prologue; if(!p){$("prologue").innerHTML="";return}
  $("prologue").innerHTML=`<div class="pro"><b class="t">${esc(p.title)}</b>${p.items.map(([y,t,s])=>`<div class="pi"><div class="py">${esc(y)}</div><div>${esc(t)}${s.length?` <span class="src">${s.map(([n,id])=>`<a href="${pm(id)}" target="_blank" rel="noopener">${esc(n)}</a>`).join(", ")}</span>`:""}</div></div>`).join("")}<div class="end">${esc(p.end)}</div></div>`;
}
function render(){''')
post=rep(post,'''  filters();method();render();''','''  filters();method();prologue();render();''')
a=post.index('  <p><b>Timeline.</b>')
post=post[:a]+'''  <p><b>Prologue.</b> The box above the timeline is background I wrote on how the gene entered Alzheimer's research. Its papers are linked to PubMed. Most are studies of people or of human tissue, which the entry rules leave out, so they are not on the map and were not read by the readers.</p>
'''+post[a:]
save(pre,G,post); print('ok')
