import { select, zoom as d3zoom, zoomIdentity, zoomTransform } from "./vendor/d3-zoom.js";
import { boot, showLoadError } from "./boot.js";
import { I, lockScroll, unlockScroll } from "./core.js";

boot().then(run).catch(showLoadError);

function run({ model: KM, ui }) {
const {nodes,edges,ARMS,SCALES,ETYPES,STATUS,byId,stats}=KM;
const {esc,I,armColor,armName,open,reach,reachCausal}=ui;
const $=s=>document.querySelector(s);
const NS='http://www.w3.org/2000/svg';
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ms=n=>still?0:n;
const el=(t,a={},p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p&&p.append(e);return e};

$('#ver').textContent=KM.version;
$('#v-map').innerHTML=I.map+'<span class="tg-label">Map</span>';$('#v-list').innerHTML=I.list+'<span class="tg-label">List</span>';
$('#v-map').setAttribute('aria-label','Map');$('#v-list').setAttribute('aria-label','List');
$('#s-ic').outerHTML=I.search;
const deeps=edges.filter(e=>e.deep); // steps with a report of their own (deep_dive in kg.json), listed in the panel and opened in the drawer
$('#deep-sec').hidden=$('#deep-go').hidden=!deeps.length;
$('#deep-go').textContent=`${deeps.length} deep dive${deeps.length===1?'':'s'}`;
$('#deeps').innerHTML=deeps.map(e=>`<article class="deep" style="--c:${armColor(e.arm)}"><h3>${esc(e.deep.title)}</h3><p>One step in depth: ${esc(byId[e.from].short)} ${e.sign>0?I.to:I.inh}<span class="sr-only">to</span> ${esc(byId[e.to].short)}</p><p>${esc(e.deep.summary)}</p><div class="dd-act"><button class="btn sm" type="button" data-deep="${esc(e.id)}">Read the deep dive</button><a class="btn sm" href="${esc(e.deep.href)}">Open as a full page</a></div></article>`).join('');
$('#deeps').querySelectorAll('[data-deep]').forEach(b=>b.onclick=()=>open('deep',b.dataset.deep));
$('#stats').innerHTML=[['Arms',stats.arms],['States',stats.states],['Causal steps',stats.steps],['Quotes',stats.quotes],['Papers',stats.papers],['Therapies',stats.therapies]].map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');

/* ---------- Filter state ---------- */
const VIEWS=['map','list'];
function savedView(){try{const v=localStorage.getItem('km-view');return VIEWS.includes(v)?v:'map'}catch{return 'map'}}
function saveView(v){try{localStorage.setItem('km-view',v)}catch{/* private mode: the view is just not remembered */}}
const F={arms:new Set(ARMS.map(a=>a.id)),status:new Set(Object.keys(STATUS)),types:new Set(),rx:true,outside:true,trace:null,view:savedView()};
const edgeVisible=e=>e.defines||((!e.armIds.length||e.armIds.some(a=>F.arms.has(a)))&&F.status.has(e.status)&&(!F.types.size||e.types.some(t=>F.types.has(t)))&&(F.outside||e.knopman)); // the defining link is not a causal step and is never filtered out
const nodeVisible=n=>{const live=n.in.concat(n.out).some(edgeVisible);return (n.arm?n.arms.some(a=>F.arms.has(a)):true)&&(F.outside||n.knopman||live)&&(live||(!n.in.length&&!n.out.length))}; // an outside-review state stays when an in-review step touches it

$('#arms').innerHTML=ARMS.map(a=>{const c=edges.filter(e=>e.armIds.includes(a.id)).length;return `<div class="arm-row" style="--c:${armColor(a.id)}" title="${esc(a.desc)}"><label><input type="checkbox" value="${a.id}" checked><span class="sw">${I.check}</span><span>${esc(a.name)}</span><span class="ct">${c}</span></label><button class="only" data-only="${a.id}" type="button" aria-label="Show only ${esc(a.name)}">Only</button></div>`}).join('');
$('#arms').querySelectorAll('input').forEach(i=>i.onchange=()=>{i.checked?F.arms.add(i.value):F.arms.delete(i.value);apply()});
$('#arms').querySelectorAll('[data-only]').forEach(b=>b.onclick=e=>{e.preventDefault();F.arms=new Set([b.dataset.only]);syncArms();apply()});
$('#arms-all').onclick=()=>{F.arms=new Set(ARMS.map(a=>a.id));syncArms();apply()};
const syncArms=()=>$('#arms').querySelectorAll('input').forEach(i=>i.checked=F.arms.has(i.value));
const dash={E:'',S:'',P:'6 4',C:'1 4.5'};
$('#status').innerHTML=Object.entries(STATUS).map(([k,s])=>`<button class="tg" aria-pressed="true" data-s="${k}"><svg viewBox="0 0 22 8"><path d="M1 4h20" stroke="currentColor" stroke-width="${k==='C'?2.4:k==='E'?2.4:1.5}" stroke-linecap="round" stroke-dasharray="${dash[k]}"/></svg>${s.label} <span class="muted">${edges.filter(e=>!e.defines&&e.status===k).length}</span></button>`).join('');
$('#status').querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{const k=b.dataset.s;F.status.has(k)?F.status.delete(k):F.status.add(k);b.setAttribute('aria-pressed',F.status.has(k));apply()});
$('#types').innerHTML=ETYPES.map(t=>`<button class="tg" aria-pressed="false" data-t="${esc(t)}">${esc(t)}</button>`).join('');
const syncTypes=()=>$('#types').querySelectorAll('[data-t]').forEach(b=>b.setAttribute('aria-pressed',F.types.has(b.dataset.t)));
$('#types').querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{const t=b.dataset.t;F.types.has(t)?F.types.delete(t):F.types.add(t);syncTypes();apply()});
$('#types-all').onclick=()=>{F.types.clear();syncTypes();apply()};
$('#opt-rx').onchange=e=>{F.rx=e.target.checked;apply()};
$('#opt-out').onchange=e=>{F.outside=e.target.checked;apply()};
$('#map-empty-clear').onclick=()=>{resetFilters('All filters cleared.');fbtn.focus()};
/* ---------- Filters panel: docked column, left side sheet or bottom sheet (the media query is mirrored in index.html) ---------- */
const DOCK=matchMedia('(min-width:901px) and (min-height:501px)');
const side=$('#side'),fbtn=$('#filters-btn'),sscrim=$('#side-scrim'),mapapp=document.querySelector('.mapapp');
const readPref=()=>{try{return localStorage.getItem('km-filters')!=='closed'}catch{return true}};
const writePref=o=>{try{localStorage.setItem('km-filters',o?'open':'closed')}catch{/* private mode: the choice is just not remembered */}};
let sideOpen=false,sideLocked=false;
function paintSide(){
  const dock=DOCK.matches,modal=!dock&&sideOpen;
  mapapp.classList.toggle('is-collapsed',dock&&!sideOpen);
  side.classList.toggle('open',modal);
  side.inert=!sideOpen;
  if(dock)['role','aria-modal','aria-labelledby'].forEach(a=>side.removeAttribute(a));
  else{side.setAttribute('role','dialog');side.setAttribute('aria-modal','true');side.setAttribute('aria-labelledby','side-title')}
  sscrim.classList.toggle('on',modal);
  ['#stage','[data-km-header]','.skip'].forEach(q=>{const el=document.querySelector(q);if(el)el.inert=modal});
  fbtn.setAttribute('aria-expanded',String(sideOpen));
  $('#side-close').setAttribute('aria-label',dock?'Collapse filters':'Close filters');
  if(modal!==sideLocked){sideLocked=modal;modal?lockScroll():unlockScroll()}
}
// the saved choice (open or collapsed) belongs to the docked layout only; sheets always start closed and never write it
function setSide(open,{user=false,focus=false}={}){
  sideOpen=open;if(open&&!DOCK.matches)document.dispatchEvent(new Event('km-close-menus'));paintSide();
  if(user&&DOCK.matches)writePref(open);
  if(focus)(open?(DOCK.matches?fbtn:$('#side-title')):fbtn).focus();
}
DOCK.addEventListener('change',()=>{const had=side.contains(document.activeElement);sideOpen=DOCK.matches?readPref():false;paintSide();if(had&&!(sideOpen&&DOCK.matches))fbtn.focus()});
sideOpen=DOCK.matches?readPref():false;paintSide();
fbtn.onclick=()=>setSide(!sideOpen,{user:true,focus:true});
$('#side-close').onclick=()=>setSide(false,{user:true,focus:true});
$('#deep-go').onclick=()=>{setSide(true);$('#deep-h').focus()};
$('#side-done').onclick=()=>setSide(false,{focus:true});
sscrim.onclick=()=>setSide(false,{focus:true});
$('#side-reset').onclick=()=>{if(activeFilters())resetFilters()};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.defaultPrevented&&sideOpen&&!DOCK.matches&&!document.querySelector('.drawer.on'))setSide(false,{focus:true})});
const activeFilters=()=>[F.arms.size<ARMS.length,F.status.size<Object.keys(STATUS).length,F.types.size>0,!F.outside].filter(Boolean).length; // the therapies switch only changes what is drawn, so it is not counted
function syncBadge(){const n=activeFilters(),b=$('#filters-n');b.hidden=!n;b.textContent=n;fbtn.setAttribute('aria-label',n?`Filters, ${n} active`:'Filters');$('#side-reset').setAttribute('aria-disabled',String(!n));renderBar()}
/* Applied filters: one chip per active group, shown only while something differs from the default. A chip is a single button that removes its filter; the Filters button is the way to edit. */
let announce='',announceTimer; // said by the existing live region (#vis-count) together with the count; kept for a few seconds because a second repaint often follows at once
const say=m=>{announce=m;clearTimeout(announceTimer);announceTimer=setTimeout(()=>{announce=''},4000)};
function setCountText(vc){const el=$('#vis-count'),html=(announce?`<span class="sr-only">${esc(announce)} </span>`:'')+esc(vc);if(el.dataset.last!==html){el.innerHTML=html;el.dataset.last=html}}
const names=(all,on,label)=>{const sel=all.filter(x=>on.has(x.id)),off=all.filter(x=>!on.has(x.id));const list=(a,n=2)=>a.slice(0,n).map(label).join(' · ')+(a.length>n?` +${a.length-n}`:'');return !sel.length?'none':sel.length<=all.length/2?list(sel):`all except ${list(off)}`};
const FGROUPS=[
  {k:'arms',active:()=>F.arms.size<ARMS.length,text:()=>'Arms: '+names(ARMS,F.arms,a=>a.name),reset:()=>{F.arms=new Set(ARMS.map(a=>a.id));syncArms()}},
  {k:'status',active:()=>F.status.size<Object.keys(STATUS).length,text:()=>{const all=Object.keys(STATUS).map(k=>({id:k})),sel=all.filter(x=>F.status.has(x.id));return 'Status: '+(!sel.length?'none':sel.length<=all.length/2?sel.map(x=>STATUS[x.id].label).join(' · '):'hiding '+all.filter(x=>!F.status.has(x.id)).map(x=>STATUS[x.id].label).join(' · '))},reset:()=>{F.status=new Set(Object.keys(STATUS));$('#status').querySelectorAll('[data-s]').forEach(b=>b.setAttribute('aria-pressed','true'))}},
  {k:'types',active:()=>F.types.size>0,text:()=>{const t=[...F.types];return 'Evidence: '+t.slice(0,2).join(' · ')+(t.length>2?` +${t.length-2}`:'')},reset:()=>{F.types.clear();syncTypes()}},
  {k:'outside',active:()=>!F.outside,text:()=>'Outside-review steps hidden',reset:()=>{F.outside=true;$('#opt-out').checked=true}}
];
function renderBar(){
  const bar=$('#fbar'),on=FGROUPS.filter(g=>g.active());bar.hidden=!on.length;
  bar.innerHTML=on.length?on.map(g=>`<button class="fchip" type="button" data-f="${g.k}" aria-label="Remove filter ${esc(g.text())}">${esc(g.text())}${I.x}</button>`).join('')+'<button class="fclear" type="button" id="fclear">Clear all</button>':'';
}
$('#fbar').addEventListener('click',e=>{
  const chip=e.target.closest('.fchip');
  if(chip){const chips=[...$('#fbar').querySelectorAll('.fchip')],i=chips.indexOf(chip),g=FGROUPS.find(x=>x.k===chip.dataset.f);say(`${g.text()} filter removed.`);g.reset();apply();const next=$('#fbar').querySelectorAll('.fchip');(next[Math.min(i,next.length-1)]||fbtn).focus();return}
  if(e.target.closest('#fclear')){resetFilters('All filters cleared.');fbtn.focus()}
});

let sideCountTimer;const sideCount=t=>{clearTimeout(sideCountTimer);const c=$('#side-count');if(!c.textContent){c.textContent=t;return}sideCountTimer=setTimeout(()=>setIfChanged(c,'textContent',t),300)};
syncBadge();

/* ---------- Layout ---------- */
const COLW=262,NW=196,GAP=14,TOP=78;
/* Wires. Every wire ends in a straight run of LEAD px, so its arrowhead sits on the wire's own axis (orient=auto is unreliable on curves). Wires attach to a node side at slots PORT px apart, which is the arrowhead height plus 1 px, so two arrowheads never overlap; a node grows when it has more slots than its box holds. */
const ARROW_L=9,ARROW_H=7,LEAD=12,PORT=8,PORT_PAD=10,RX_RESERVE=14; // RX_RESERVE keeps the right-hand slots clear of the therapy badge that straddles a node's bottom-right corner
const wrap=(s,n=25)=>{const w=s.split(' ');const L=[];let c='';w.forEach(x=>{if((c+' '+x).trim().length>n&&c){L.push(c);c=x}else c=(c+' '+x).trim()});L.push(c);return L};
const sideOf=e=>{const a=byId[e.from],b=byId[e.to];return b.scale>a.scale?{out:'R',in:'L'}:b.scale===a.scale?{out:'R',in:'R'}:{out:'L',in:'R'}}; // the node side a wire leaves from and the side it arrives at
const slots=n=>{const c={L:0,R:0};n.out.forEach(e=>c[sideOf(e).out]++);n.in.forEach(e=>c[sideOf(e).in]++);return c};
nodes.forEach(n=>{n.lines=wrap(n.label+(n.knopman?'':' *'));n.h=(n.kind==='p'||n.kind==='g'||n.kind==='n'?16:0)+n.lines.length*16+20;const c=slots(n),rx=n.therapies.length?RX_RESERVE:0;n.h=Math.max(n.h,(c.L-1)*PORT+2*PORT_PAD,(c.R-1)*PORT+2*PORT_PAD+rx)});
const armIdx=Object.fromEntries(ARMS.map((a,i)=>[a.id,i]));
nodes.forEach(n=>{const as=n.arm?[n.arm]:n.in.concat(n.out).map(e=>e.arm).filter(Boolean);n.key=as.length?as.reduce((s,a)=>s+armIdx[a],0)/as.length:3.5});
const cols=SCALES.map((_,i)=>nodes.filter(n=>n.scale===i).sort((a,b)=>a.key-b.key));
const place=()=>cols.forEach(c=>{let y=0;c.forEach(n=>{n.y=y;y+=n.h+GAP});c.H=y-GAP});
place();
for(let it=0;it<6;it++){
  const fwd=it%2===0;
  (fwd?cols.slice(1):cols.slice(0,-1).reverse()).forEach(c=>{
    c.forEach(n=>{const nb=(fwd?n.in.map(e=>byId[e.from]):n.out.map(e=>byId[e.to])).filter(o=>o.scale!==n.scale);n.bc=nb.length?nb.reduce((s,o)=>s+o.y+o.h/2,0)/nb.length:n.y+n.h/2});
    c.sort((a,b)=>(a.bc*.7+a.key*40*.3)-(b.bc*.7+b.key*40*.3));
  });
  place();
}
cols[5].sort((a,b)=>nodes.indexOf(a)-nodes.indexOf(b));place();
const maxH=Math.max(...cols.map(c=>c.H));
cols.forEach((c,i)=>{const off=(maxH-c.H)/2;c.forEach(n=>{n.x=i*COLW+30;n.y+=off+TOP})});
const W=SCALES.length*COLW+20,H=maxH+TOP+40;

/* ---------- Draw ---------- */
const svg=$('#svg'),root=el('g',{},svg);
const defs=el('defs',{},svg);
['core',...ARMS.map(a=>a.id)].forEach(a=>{const m=el('marker',{id:'ah-'+a,viewBox:`0 0 ${ARROW_L} ${ARROW_H}`,refX:ARROW_L-1,refY:ARROW_H/2,markerWidth:ARROW_L,markerHeight:ARROW_H,markerUnits:'userSpaceOnUse',orient:'auto'},defs);el('path',{d:`M0,0 L${ARROW_L},${ARROW_H/2} L0,${ARROW_H} z`,style:`fill:var(--a-${a})`},m)});
const bg=el('g',{},root);
SCALES.forEach((s,i)=>{
  if(i%2===0)el('rect',{class:'col-band',x:i*COLW+12,y:10,width:COLW-6,height:H-20,rx:14},bg);
  const t=el('text',{class:'col-label',x:i*COLW+30,y:40},bg);t.textContent=s;
  const st=el('text',{class:'col-sub',x:i*COLW+30,y:57},bg);st.textContent=`${cols[i].length} states`;
});
const gE=el('g',{class:'g-edges'},root),gH=el('g',{},root),gN=el('g',{class:'g-nodes'},root);
// attachment slots: each node side lists the wires that leave or arrive there, ordered by the other end's height, PORT px apart and centred
nodes.forEach(n=>{
  const side={L:[],R:[]};
  n.out.forEach(e=>side[sideOf(e).out].push({e,k:'oy',other:byId[e.to]}));
  n.in.forEach(e=>side[sideOf(e).in].push({e,k:'iy',other:byId[e.from]}));
  for(const list of Object.values(side)){const lift=list===side.R&&n.therapies.length?RX_RESERVE/2:0;list.sort((p,q)=>p.other.y-q.other.y);list.forEach((p,i)=>{p.e[p.k]=(i-(list.length-1)/2)*PORT-lift})}
});
function edgePath(e){
  const a=byId[e.from],b=byId[e.to];
  const y1=a.y+a.h/2+e.oy,y2=b.y+b.h/2+e.iy;
  if(b.scale>a.scale){const x1=a.x+NW,x2=b.x-2,xe=x2-LEAD,dx=(xe-x1)*.5;return `M${x1},${y1} C${x1+dx},${y1} ${xe-dx},${y2} ${xe},${y2} L${x2},${y2}`}
  if(b.scale===a.scale){const x=a.x+NW,bul=44+Math.abs(y2-y1)*.12;return `M${x},${y1} C${x+bul},${y1} ${x+bul},${y2} ${x+2+LEAD},${y2} L${x+2},${y2}`}
  const x1=a.x,x2=b.x+NW+2,xe=x2+LEAD,dx=Math.max(50,(x1-xe)*.35);return `M${x1},${y1} C${x1-dx},${y1} ${xe+dx},${y2} ${xe},${y2} L${x2},${y2}`;
}
const eEls={},nEls={};
edges.forEach(e=>{
  const d=edgePath(e);
  const p=el('path',{d,class:`edge ${e.status}`,'data-from':e.from,'data-to':e.to,'marker-end':`url(#ah-${e.arm||'core'})`,style:`stroke:var(--a-${e.arm||'core'})`},gE);
  const h=el('path',{d,class:'hit','data-e':e.id},gH);
  eEls[e.id]={p,h};
});
cols.flat().forEach(n=>{
  const g=el('g',{class:`nd${n.hub?' hub':''}${n.kind==='n'?' ng':''}${n.kind==='p'?' pr':''}`,transform:`translate(${n.x},${n.y})`,tabindex:0,role:'button','aria-label':`${n.label}${n.knopman?'':' (outside the anchor review)'}, ${SCALES[n.scale]}${n.hub?', hub':''}. ${n.causeCount} causes, ${n.effectCount} effects.`,'data-n':n.id,style:`--c:${armColor(n.arm)}`},gN);
  el('rect',{class:'bg',width:NW,height:n.h,rx:9},g);
  if(!n.hub){el('rect',{width:NW,height:n.h,rx:9},el('clipPath',{id:'nb-'+n.id},defs));el('rect',{class:'bar',x:0,y:0,width:4,height:n.h,'clip-path':`url(#nb-${n.id})`},g)} // the stripe follows the rounded corners, and the outline is drawn over it
  el('rect',{class:'box',width:NW,height:n.h,rx:9},g);
  let y=17;
  if(n.kind!=='s'){const k=el('text',{class:'kind',x:13,y:y},g);k.textContent=n.kind==='g'?'Genetic':n.kind==='n'?'Non-genetic':'Protective variant';y+=16}
  n.lines.forEach((l,i)=>{const t=el('text',{x:13,y:y+i*16},g);t.textContent=l});
  if(n.therapies.length){
    const rx=el('g',{class:'rx',transform:`translate(${NW-38},${n.h-9})`},g);
    el('rect',{width:44,height:18,rx:9},rx);
    const t=el('text',{x:22,y:12.5,'text-anchor':'middle'},rx);t.textContent=`Rx ${n.therapies.length}`;
    n.rxEl=rx;
  }
  nEls[n.id]=g;
});

/* ---------- Zoom ---------- */
const zoom=d3zoom().scaleExtent([.25,2.6]).on('zoom',ev=>root.setAttribute('transform',ev.transform));
const sel=select(svg).call(zoom).on('dblclick.zoom',null);
function fit(dur=0,all=true){
  const r=svg.getBoundingClientRect();if(!r.width)return;
  let k=Math.min(r.width/W,r.height/H)*.98;
  if(!all)k=Math.max(k,Math.min(r.width/W*.98,.8));  // first view: readable text, scroll for the rest
  let t=zoomIdentity.translate((r.width-W*k)/2,Math.max(4,(r.height-H*k)/2)).scale(k);
  if(!all&&H*k>r.height)t=zoomIdentity.translate((r.width-W*k)/2,4).scale(k);
  if(r.width<700&&k<.55){k=.55;t=zoomIdentity.translate(4,4).scale(k)}
  (dur?sel.transition().duration(ms(dur)):sel).call(zoom.transform,t);
}
function keepInView(n){
  const r=svg.getBoundingClientRect(),t=zoomTransform(svg);
  const x=t.applyX(n.x),y=t.applyY(n.y),w=NW*t.k,h=n.h*t.k;
  if(x>=0&&y>=0&&x+w<=r.width&&y+h<=r.height)return;
  sel.call(zoom.translateTo,n.x+NW/2,n.y+n.h/2);
}
function focusNode(n){
  const r=svg.getBoundingClientRect();const k=Math.max(1,zoomTransform(svg).k);
  sel.transition().duration(ms(450)).call(zoom.transform,zoomIdentity.translate(r.width/2-(n.x+NW/2)*k,r.height/2-(n.y+n.h/2)*k).scale(k));
}
$('#z-in').onclick=()=>sel.transition().duration(ms(200)).call(zoom.scaleBy,1.3);
$('#z-out').onclick=()=>sel.transition().duration(ms(200)).call(zoom.scaleBy,1/1.3);
$('#z-fit').onclick=()=>fit(350);
let fitted=false;const tryFit=()=>{if(fitted||F.view!=='map')return;const r=svg.getBoundingClientRect();if(r.width>40&&r.height>40){fit(0,false);fitted=true}};
let lastW=0;new ResizeObserver(()=>{const w=svg.getBoundingClientRect().width;if(fitted&&lastW&&w&&Math.abs(w-lastW)>1)sel.call(zoom.translateBy,(w-lastW)/2/zoomTransform(svg).k,0);if(w)lastW=w;tryFit()}).observe(svg);
// collapsing the panel widens the map, so it is shifted by half the change to keep what the reader was looking at in the middle
addEventListener('load',tryFit);setTimeout(tryFit,300);

/* ---------- Highlight ---------- */
function lineage(id){
  const up=reach(id,'in'),down=reach(id,'out');up.add(id);down.add(id);
  const ns=new Set([...up,...down]);
  const es=new Set(edges.filter(e=>(up.has(e.from)&&up.has(e.to))||(down.has(e.from)&&down.has(e.to))).map(e=>e.id));
  return {ns,es,up:reachCausal(id,'in').size,down:reachCausal(id,'out').size}; // the highlight follows the defining link, the numbers do not
}
let hoverId=null;
// a live region is only written when its text changes, or a screen reader would repeat it on every hover and Tab
function setIfChanged(el,prop,value){if(el.dataset.last!==value){el.dataset.last=value;el[prop]=value}}
function paint(){
  const focus=hoverId||F.trace;
  const L=focus?lineage(focus):null;
  let vis=0;
  edges.forEach(e=>{
    const v=edgeVisible(e)&&nodeVisible(byId[e.from])&&nodeVisible(byId[e.to]);
    const {p,h}=eEls[e.id];
    p.classList.toggle('hide',!v);h.style.display=v?'':'none';
    p.classList.toggle('dim',v&&!!L&&!L.es.has(e.id));
    p.classList.toggle('focus-edge',v&&!!L&&L.es.has(e.id));
  });
  nodes.forEach(n=>{
    const v=nodeVisible(n);if(v)vis++;
    const g=nEls[n.id];
    g.classList.toggle('hide',!v);
    g.classList.toggle('dim',v&&!!L&&!L.ns.has(n.id));
    g.classList.toggle('sel',n.id===F.trace);
    if(n.rxEl)n.rxEl.style.display=F.rx?'':'none';
    g.setAttribute('tabindex',v?0:-1);
    v?g.removeAttribute('aria-hidden'):g.setAttribute('aria-hidden','true');
  });
  const shownSteps=edges.filter(e=>!e.defines&&!eEls[e.id].p.classList.contains('hide')).length,vc=`${vis} of ${nodes.length} states · ${shownSteps} steps`;setCountText(vc);sideCount(vc);$('#map-empty').hidden=shownSteps>0; // the definition link keeps two states on screen, so test for steps
  if(F.trace){const t=lineage(F.trace);setIfChanged($('#trace-text'),'innerHTML',`Tracing <strong>${esc(byId[F.trace].label)}</strong> · ${t.up} upstream, ${t.down} downstream`);$('#trace-bar').classList.add('on')}
  else $('#trace-bar').classList.remove('on');
}
const stepVisible=e=>edgeVisible(e)&&nodeVisible(byId[e.from])&&nodeVisible(byId[e.to]);
function apply(){paint();renderList();syncBadge()}
function setTrace(id,center){if(!id)$('#trace-text').dataset.last='';F.trace=id;paint();if(id&&center)focusNode(byId[id]);history.replaceState(null,'',id?'#trace='+encodeURIComponent(id):location.pathname+location.search)}
$('#trace-clear').onclick=()=>setTrace(null);
$('#trace-open').onclick=()=>F.trace&&open('node',F.trace);

/* ---------- Pointer + keyboard ---------- */
const tip=$('#tip'),canvas=$('#canvas');
function showTip(ev,html){tip.innerHTML=html;tip.classList.add('on');const r=canvas.getBoundingClientRect();let x=ev.clientX-r.left+14,y=ev.clientY-r.top+14;if(x+tip.offsetWidth>r.width-8)x=ev.clientX-r.left-tip.offsetWidth-14;if(y+tip.offsetHeight>r.height-8)y=ev.clientY-r.top-tip.offsetHeight-14;tip.style.left=x+'px';tip.style.top=y+'px'}
const hideTip=()=>tip.classList.remove('on');
gN.addEventListener('pointerover',ev=>{const g=ev.target.closest('.nd');if(!g||ev.pointerType!=='mouse')return;hoverId=g.dataset.n;paint()});
gN.addEventListener('pointermove',ev=>{const g=ev.target.closest('.nd');if(!g||ev.pointerType!=='mouse')return;const n=byId[g.dataset.n];
  showTip(ev,`<strong>${esc(n.label)}</strong><div class="r">${SCALES[n.scale]}${n.hub?' · Hub':''} · ${n.causeCount} in · ${n.effectCount} out${n.therapies.length?` · ${n.therapies.length} therapies`:''}</div><div class="r" style="margin-top:4px">Click for evidence</div>`)});
gN.addEventListener('pointerout',ev=>{if(!ev.relatedTarget||!ev.relatedTarget.closest||!ev.relatedTarget.closest('.nd')){hoverId=null;hideTip();paint()}});
gN.addEventListener('click',ev=>{const g=ev.target.closest('.nd');if(!g)return;hideTip();const id=g.dataset.n;if(ev.pointerType!=='mouse'&&F.trace!==id){setTrace(id)}open('node',id)});
gN.addEventListener('keydown',ev=>{const g=ev.target.closest('.nd');if(!g)return;if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();open('node',g.dataset.n)}if(ev.key.toLowerCase()==='t'){setTrace(g.dataset.n)}});
gN.addEventListener('focusin',ev=>{const g=ev.target.closest('.nd');if(g){hoverId=g.dataset.n;paint();keepInView(byId[g.dataset.n])}});
gN.addEventListener('focusout',()=>{hoverId=null;paint()});
gH.addEventListener('pointermove',ev=>{const id=ev.target.dataset.e;if(!id)return;const e=edges.find(x=>x.id===id);
  eEls[id].p.classList.add('focus-edge');
  showTip(ev,`<strong>${esc(byId[e.from].label)} ${e.sign>0?I.to:I.inh} ${esc(byId[e.to].label)}</strong><div class="r"><span class="arm-dot" style="background:${armColor(e.arm)}"></span>${e.defines?'Defines the end of the map, not a causal claim':esc(armName(e.arm))+' · '+STATUS[e.status].label+' · '+e.ev.length+' quote'+(e.ev.length===1?'':'s')}</div>`)});
gH.addEventListener('pointerout',ev=>{const id=ev.target.dataset.e;if(id&&!(F.trace&&lineage(F.trace).es.has(id)))eEls[id].p.classList.remove('focus-edge');hideTip()});
gH.addEventListener('click',ev=>{const id=ev.target.dataset.e;if(id){hideTip();open('step',id)}});
document.addEventListener('km:open',ev=>{if(ev.detail.kind==='node'&&window.innerWidth>900){F.trace=ev.detail.id;paint()}});

/* ---------- Search ---------- */
const q=$('#q'),sugg=$('#sugg');let si=-1,res=[];
function renderSugg(){
  const v=q.value.trim().toLowerCase();
  const hits=v?nodes.filter(n=>n.label.toLowerCase().includes(v)||n.short.toLowerCase().includes(v)):[];res=hits.slice(0,8);
  sugg.innerHTML=res.length?res.map((n,i)=>`<button role="option" id="sg-${i}" aria-selected="${i===si}" data-i="${i}" tabindex="-1"><span class="arm-dot" style="background:${n.hub?'var(--hub)':armColor(n.arm)}"></span><span>${esc(n.label)}</span><small>${SCALES[n.scale]}</small></button>`).join(''):(v?'<div class="muted" style="padding:10px;font-size:13.5px">No matching state</div>':'');
  if(hits.length>res.length)sugg.insertAdjacentHTML('beforeend',`<div class="muted" style="padding:8px 12px;font-size:12.5px">Showing ${res.length} of ${hits.length}. Type more to narrow.</div>`);
  sugg.classList.toggle('on',!!v);q.setAttribute('aria-expanded',!!v);
  si>=0&&res[si]?q.setAttribute('aria-activedescendant','sg-'+si):q.removeAttribute('aria-activedescendant');
  sugg.querySelectorAll('[data-i]').forEach(b=>b.onmousedown=e=>{e.preventDefault();choose(+b.dataset.i)});
}
function choose(i){const n=res[i];if(!n)return;q.value='';sugg.classList.remove('on');q.setAttribute('aria-expanded','false');q.removeAttribute('aria-activedescendant');setView('map');if(!nodeVisible(n))resetFilters(`Filters cleared to show ${n.label}.`);setTrace(n.id,true);q.blur()}
function resetFilters(msg=''){say(msg);F.arms=new Set(ARMS.map(a=>a.id));F.status=new Set(Object.keys(STATUS));F.types.clear();F.outside=true;$('#opt-out').checked=true;syncArms();syncTypes();$('#status').querySelectorAll('[data-s]').forEach(b=>b.setAttribute('aria-pressed','true'));apply()}
q.addEventListener('input',()=>{si=-1;renderSugg()});
q.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){si=Math.min(res.length-1,si+1);renderSugg();e.preventDefault()}if(e.key==='ArrowUp'){si=Math.max(0,si-1);renderSugg();e.preventDefault()}if(e.key==='Enter'){choose(si<0?0:si)}if(e.key==='Escape'){q.value='';renderSugg();e.stopPropagation()}});
q.addEventListener('blur',()=>setTimeout(()=>{sugg.classList.remove('on');q.setAttribute('aria-expanded','false');q.removeAttribute('aria-activedescendant')},120));
document.addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey||document.querySelector('.drawer.on')||/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName))return;if(e.key==='/'){e.preventDefault();q.focus()}});

/* ---------- List view ---------- */
const listArm=e=>e.armIds.find(a=>F.arms.has(a))||e.armIds[0]||null; // a step shared by two arms is listed under the first one that is switched on
const openArms=new Set();let lastShown=-1;
function setArm(id,open){
  open?openArms.add(id):openArms.delete(id);
  const sec=$('#listview').querySelector(`[data-arm="${id}"]`);if(!sec)return;
  sec.classList.toggle('open',open);
  const btn=sec.querySelector('.arm-btn'),panel=sec.querySelector('.arm-panel');
  btn.setAttribute('aria-expanded',String(open));open?panel.removeAttribute('hidden'):panel.setAttribute('hidden','until-found'); // until-found lets the browser's find open it
  sec.querySelector('.hint').textContent=open?'Hide steps':'Show steps';sec.querySelector('.teaser')?.setAttribute('aria-hidden',String(open));
  syncAllArms();
}
function syncAllArms(){const b=$('#arm-all');if(!b)return;const secs=[...$('#listview').querySelectorAll('.arm-sec')];b.textContent=secs.every(x=>x.classList.contains('open'))?'Collapse all':'Expand all'}
function renderList(){
  const groups=[...ARMS.map(a=>({id:a.id,name:a.name,desc:a.desc,arm:a})),{id:null,name:'Shared hub steps',desc:'Convergent steps from hubs to dementia'}];
  const rows=groups.map(g=>({g,es:edges.filter(e=>!e.defines&&listArm(e)===g.id&&stepVisible(e)).sort((a,b)=>byId[a.from].scale-byId[b.from].scale||byId[a.to].scale-byId[b.to].scale)})).filter(r=>r.es.length);
  if(rows.length===1&&lastShown!==1)openArms.add(String(rows[0].g.id)); // a single arm left by the filters starts open, once
  lastShown=rows.length;
  const lv=$('#listview'),key=g=>String(g.id);
  lv.innerHTML=rows.length?`<div class="listbar"><span>${rows.length===ARMS.length?`${rows.length} arms`:`${rows.length} of ${ARMS.length} arms`}</span><button class="btn sm" id="arm-all" type="button"></button></div>`+rows.map(({g,es})=>{
    const open=openArms.has(key(g)),n=es.length,tot=g.arm?g.arm.steps:n,shown=n===tot?`${n} steps`:`${n} of ${tot} steps shown`;
    return `<section class="card arm-sec${open?' open':''}" data-arm="${key(g)}" style="--c:${armColor(g.id)}"><div class="arm-head"><span class="sw"></span><div class="arm-main"><h2><button class="arm-btn" id="ab-${key(g)}" type="button" aria-expanded="${open}" aria-controls="ap-${key(g)}"><span class="nm">${esc(g.name)}</span><span class="ct">${shown}</span><span class="hint" aria-hidden="true">${open?'Hide steps':'Show steps'}</span><span aria-hidden="true">${I.chevR}</span></button></h2>${g.arm?`<p class="meta">${g.arm.steps} steps, ${g.arm.papers} papers, ${g.arm.fromReview} of ${g.arm.steps} steps from the review</p><p class="teaser" aria-hidden="${open}">${esc(g.arm.summary)}</p>`:`<p class="meta">${esc(g.desc)}</p>`}</div></div>
    <div class="arm-panel" id="ap-${key(g)}" role="region" aria-labelledby="ab-${key(g)}" ${open?'':'hidden="until-found"'}>${g.arm?`<div class="arm-intro"><p class="sum">${esc(g.arm.summary)}</p><button class="btn sm" type="button" data-only-arm="${g.id}">Show only this arm on the map</button></div>`:''}
    ${es.map(e=>{const a=byId[e.from],b=byId[e.to];return `<button class="lrow" data-step="${esc(e.id)}"><span class="s"><small>${SCALES[a.scale]}</small>${esc(a.label)}</span><span class="ar">${e.sign>0?I.to:I.inh}</span><span class="s"><small>${SCALES[b.scale]}</small>${esc(b.label)}</span><span class="b">${ui.statusBadge(e.status)}${e.sign<0?' <span class="tag" title="This step decreases the next state">inhibits</span>':''}</span><span class="n">${e.ev.length} quote${e.ev.length===1?'':'s'}</span></button>`}).join('')}</div></section>`}).join('')
    :'<div class="empty"><h3>No steps match these filters</h3><p>Turn an arm or status back on, or clear the filters.</p><button class="btn" id="empty-clear" type="button">Clear filters</button></div>';
  lv.querySelectorAll('[data-step]').forEach(b=>b.onclick=()=>open('step',b.dataset.step));
  lv.querySelectorAll('[data-only-arm]').forEach(b=>b.onclick=()=>{F.arms=new Set([b.dataset.onlyArm]);syncArms();setView('map');apply();$('#v-map').focus()});
  lv.querySelectorAll('.arm-head').forEach(h=>h.onclick=()=>{const sec=h.closest('.arm-sec');setArm(sec.dataset.arm,!sec.classList.contains('open'));sec.querySelector('.arm-btn').focus()});
  lv.querySelectorAll('.arm-panel').forEach(p=>p.addEventListener('beforematch',()=>setArm(p.closest('.arm-sec').dataset.arm,true)));
  const all=$('#arm-all');if(all){all.onclick=()=>{const open=all.textContent==='Expand all';lv.querySelectorAll('.arm-sec').forEach(x=>setArm(x.dataset.arm,open))};syncAllArms()}
  const ec=$('#empty-clear');if(ec)ec.onclick=()=>{resetFilters('All filters cleared.');fbtn.focus()};
}
function setView(v){F.view=v;saveView(v);$('#stage').classList.toggle('is-list',v==='list');document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===v));if(v==='map')requestAnimationFrame(()=>typeof tryFit==='function'&&tryFit())}
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>setView(b.dataset.view));

/* ---------- Init ---------- */
setView(F.view);apply();
function fromHash(){
  const hp=new URLSearchParams(location.hash.slice(1));
  if(hp.get('trace')&&byId[hp.get('trace')]){ui.close();setView('map');setTimeout(()=>{if(!nodeVisible(byId[hp.get('trace')]))resetFilters('Filters cleared to show the linked state.');setTrace(hp.get('trace'),true)},60)}
  if(hp.get('node')&&byId[hp.get('node')])open('node',hp.get('node'));
  if(hp.get('step')&&edges.find(e=>e.id===hp.get('step')))open('step',hp.get('step'));
  const bare=location.hash.slice(1); // links from the old viewer: #<node id>
  if(byId[bare])open('node',bare);else if(edges.find(e=>e.id===bare))open('step',bare);
}
fromHash();
addEventListener('hashchange',fromHash);
// a link to the hash the page already has fires no hashchange, so run it by hand
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="index.html#trace="]');if(a&&location.hash===a.getAttribute('href').slice('index.html'.length)){e.preventDefault();fromHash()}});
}
