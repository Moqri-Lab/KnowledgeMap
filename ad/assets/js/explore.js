import { boot, showLoadError } from "./boot.js";
import { I } from "./core.js";

boot().then(run).catch(showLoadError);

function run({ model: KM, ui }) {
const {nodes,edges,quotes,therapies,ARMS,SCALES,ETYPES,STATUS,STAGE,byId}=KM;
const {esc,I,armColor,armTag,statusBadge,open}=ui;
const $=s=>document.querySelector(s);
$('#ver').textContent=KM.version;
const qs=new URLSearchParams(location.search);
const sel=(id,label,opts)=>`<label class="field"><span>${label}</span><select class="select" data-f="${id}"><option value="">All</option>${opts.map(([v,l])=>`<option value="${esc(v)}">${esc(l)}</option>`).join('')}</select></label>`;
const sw=(id,label)=>`<label class="switch"><input type="checkbox" data-f="${id}"><span class="track"></span>${label}</label>`;
const armOpts=ARMS.map(a=>[a.id,a.name]);
const stateTxt=n=>`${n.label} ${n.short}`.toLowerCase();
const stepTxt=e=>`${stateTxt(byId[e.from])} ${stateTxt(byId[e.to])}`;

const TABS={
  steps:{label:'Steps',rows:edges.filter(e=>!e.defines),
    filters:sel('arm','Arm',armOpts)+sel('status','Status',Object.entries(STATUS).map(([k,s])=>[k,s.label]))+sel('type','Evidence type',ETYPES.map(t=>[t,t]))+`<div class="toggles">${sw('single','Single source only')}${sw('contra','Has contradicting evidence')}${sw('outside','Outside the anchor review')}</div>`,
    match:(e,f)=>(!f.q||stepTxt(e).includes(f.q)||e.id.toLowerCase().includes(f.q))&&(!f.arm||(f.arm==='core'?!e.armIds.length:e.armIds.includes(f.arm)))&&(!f.status||e.status===f.status)&&(!f.type||e.types.includes(f.type))&&(!f.single||e.singleSource)&&(!f.contra||e.ev.some(p=>p.stance!=='supports'))&&(!f.outside||!e.knopman),
    cols:[
      {k:'step',l:'Causal step',s:e=>byId[e.from].label,r:e=>`<div class="cell-step"><strong>${esc(byId[e.from].label)}</strong><span class="to ${e.sign<0?'neg':''}">${esc(byId[e.to].label)}</span></div>`},
      {k:'arm',l:'Arm',s:e=>e.arm?KM.armById[e.arm].name:'~',r:e=>armTag(e.arm)},
      {k:'status',l:'Status',s:e=>'ESPC'.indexOf(e.status),r:e=>statusBadge(e.status)+(e.knopman?'':' <span class="badge flag">Outside review</span>')},
      {k:'scale',l:'Scale',s:e=>byId[e.from].scale,r:e=>`<span class="muted" style="white-space:nowrap">${SCALES[byId[e.from].scale]} ${I.to} ${SCALES[byId[e.to].scale]}</span>`},
      {k:'types',l:'Evidence types',s:e=>e.types.length,r:e=>`<div class="types">${e.types.map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</div>`},
      {k:'quotes',l:'Quotes',num:1,s:e=>e.ev.length,r:e=>`<span class="qbar" title="${e.ev.filter(p=>p.stance==='supports').length} supporting, ${e.ev.filter(p=>p.stance!=='supports').length} contradicting"><i>${e.ev.map(p=>`<b class="${p.stance==='supports'?'':'c'}"></b>`).join('')}</i>${e.ev.length}</span>`},
      {k:'flags',l:'Flags',num:1,s:e=>e.flags.length,r:e=>e.defines?'<span class="muted">n/a</span>':`<span class="flags" title="${esc(e.flags.join('; ')||'No flags')}">${e.flags.length}</span>`},
      {k:'id',l:'ID',s:e=>e.id,r:e=>`<span class="mono muted">${esc(e.id)}</span>`}
    ],
    card:e=>`<div class="top"><div class="cell-step" style="min-width:0"><strong>${esc(byId[e.from].label)}</strong><span class="to ${e.sign<0?'neg':''}">${esc(byId[e.to].label)}</span></div>${statusBadge(e.status)}</div><div class="meta">${armTag(e.arm)}${e.knopman?'':'<span class="badge flag">Outside review</span>'}<span>${e.ev.length} quote${e.ev.length>1?'s':''}</span><span>${e.defines?'':'· '+e.flags.length+' flag'+(e.flags.length===1?'':'s')}</span></div>`,
    open:e=>open('step',e.id),
    summary:()=>{const causal=edges.filter(e=>!e.defines),n=causal.length,c={E:0,S:0,P:0,C:0};causal.forEach(e=>c[e.status]++);
      return `<div class="summary"><div class="card sum"><dt>Step status</dt><dd>${n} steps</dd><div class="sbar">${['E','S','P','C'].map(k=>`<i style="width:${c[k]/n*100}%;background:var(--${STATUS[k].cls})"></i>`).join('')}</div><div class="slegend">${['E','S','P','C'].map(k=>`<span><i style="background:var(--${STATUS[k].cls})"></i>${STATUS[k].label} ${c[k]}</span>`).join('')}</div></div>
      <div class="card sum"><dt>Single source</dt><dd>${edges.filter(e=>e.singleSource).length}</dd><small>Steps resting on one quote</small></div>
      <div class="card sum"><dt>Contradicted</dt><dd>${edges.filter(e=>e.ev.some(p=>p.stance!=='supports')).length}</dd><small>Steps with a contradicting quote</small></div>
      <div class="card sum"><dt>Outside the review</dt><dd>${edges.filter(e=>!e.knopman).length}</dd><small>Not in Knopman et al. 2021</small></div></div>`},
    sort:'flags',dir:-1},
  states:{label:'States',rows:nodes,
    filters:sel('arm','Arm',armOpts.concat([['core','Hubs (shared)']]))+sel('scale','Scale',SCALES.map((s,i)=>[i,s]))+sel('kind','Kind',[['g','Genetic cause'],['n','Non-genetic cause'],['p','Protective variant'],['s','Biological state']])+`<div class="toggles">${sw('hub','Hubs only')}${sw('rx','Has a therapy')}</div>`,
    match:(n,f)=>(!f.q||stateTxt(n).includes(f.q))&&(!f.arm||(f.arm==='core'?n.hub:n.arms.includes(f.arm)))&&(f.scale===''||f.scale===undefined||f.scale===false||n.scale===+f.scale)&&(!f.kind||n.kind===f.kind)&&(!f.hub||n.hub)&&(!f.rx||n.therapies.length),
    cols:[
      {k:'label',l:'State',s:n=>n.label,r:n=>`<strong>${esc(n.label)}</strong>${n.knopman?'':' <span class="badge flag" style="margin-left:6px">Outside review</span>'}`},
      {k:'scale',l:'Scale',s:n=>n.scale,r:n=>SCALES[n.scale]},
      {k:'arms',l:'Arms',s:n=>n.arms.length,r:n=>`<div style="display:flex;gap:4px;flex-wrap:wrap;align-items:center">${n.hub?'<span class="badge hub">Hub</span>':''}${n.arms.slice(0,3).map(armTag).join('')}${n.arms.length>3?`<span class="muted">+${n.arms.length-3}</span>`:''}</div>`},
      {k:'in',l:'Causes',num:1,s:n=>n.causeCount,r:n=>n.causeCount},
      {k:'out',l:'Effects',num:1,s:n=>n.effectCount,r:n=>n.effectCount},
      {k:'rx',l:'Therapies',num:1,s:n=>n.therapies.length,r:n=>n.therapies.length||'<span class="muted">—</span>'}
    ],
    card:n=>`<div class="top"><strong>${esc(n.label)}</strong>${n.hub?'<span class="badge hub">Hub</span>':''}${n.knopman?'':'<span class="badge flag">Outside review</span>'}</div><div class="meta">${SCALES[n.scale]} · ${n.causeCount} causes · ${n.effectCount} effects${n.therapies.length?` · ${n.therapies.length} therapies`:''}</div>`,
    open:n=>open('node',n.id),sort:'arms',dir:-1},
  papers:{label:'Quotes',rows:quotes,
    filters:sel('type','Evidence type',ETYPES.map(t=>[t,t]))+sel('stance','Stance',[['supports','Supports'],['contradicts','Contradicts']]),
    match:(p,f)=>(!f.q||(p.quote+' '+p.cite+' '+p.pmid).toLowerCase().includes(f.q))&&(!f.type||p.type===f.type)&&(!f.stance||p.stance===f.stance),
    cols:[
      {k:'quote',l:'Verbatim quote',s:p=>p.quote,r:p=>`<div class="qt">“${esc(p.quote)}”</div>`},
      {k:'cite',l:'Paper',s:p=>p.cite,r:p=>`<div>${esc(p.cite)}</div>`},
      {k:'pmid',l:'PMID',num:1,s:p=>+p.pmid,r:p=>`<a class="mono" href="https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(p.pmid)}/" target="_blank" rel="noopener noreferrer" data-stop>${esc(p.pmid)}</a>`},
      {k:'type',l:'Type',s:p=>p.type,r:p=>`<span class="tag">${esc(p.type)}</span>`},
      {k:'stance',l:'Stance',s:p=>p.stance,r:p=>p.stance==='supports'?'<span class="badge est">Supports</span>':'<span class="badge cont">Contradicts</span>'},
      {k:'year',l:'Year',num:1,s:p=>p.year,r:p=>p.year??'<span class="muted" aria-hidden="true">-</span><span class="sr-only">no year</span>'},
      {k:'steps',l:'Steps',num:1,s:p=>p.steps.length,r:p=>p.steps.length||'<span class="muted">therapy</span>'}
    ],
    card:p=>`<div class="qt" style="min-width:0">“${esc(p.quote)}”</div><div class="meta">${p.stance==='contradicts'?'<span class="badge cont">Contradicts</span>':''}<span>${esc(p.cite)} · PMID ${esc(p.pmid)}</span></div>`,
    open:p=>open('quote',p.id),sort:'year',dir:-1},
  therapies:{label:'Therapies',rows:therapies,
    filters:sel('stage','Status',Object.entries(STAGE).map(([k,v])=>[k,v.label])),
    match:(t,f)=>(!f.q||(t.name+t.mech+stateTxt(byId[t.target])).toLowerCase().includes(f.q))&&(!f.stage||t.stage===f.stage),
    cols:[
      {k:'name',l:'Therapy',s:t=>t.name,r:t=>`<strong>${esc(t.name)}</strong><div class="muted" style="font-size:12.5px">${esc(t.mech)}</div>`},
      {k:'target',l:'Acts on state',s:t=>byId[t.target].label,r:t=>esc(byId[t.target].label)},
      {k:'arm',l:'Arm',s:t=>t.arm?KM.armById[t.arm].name:'~',r:t=>armTag(t.arm)},
      {k:'stage',l:'Status',s:t=>t.stage,r:t=>`<span class="stage ${STAGE[t.stage].cls}">${STAGE[t.stage].label}</span>`},
      {k:'outcome',l:'Outcome',s:t=>t.outcome,r:t=>`<span style="color:var(--ink-2)">${esc(t.outcome)}</span>`}
    ],
    card:t=>`<div class="top"><strong>${esc(t.name)}</strong><span class="stage ${STAGE[t.stage].cls}">${STAGE[t.stage].label}</span></div><div class="meta">${armTag(t.arm)}<span>${esc(t.mech)} · acts on ${esc(byId[t.target].label)}</span></div>${t.outcome?`<div class="meta"><span>${esc(t.outcome)}</span></div>`:''}`,
    open:t=>open('node',t.target),sort:'stage',dir:1}
};

const S={tab:Object.hasOwn(TABS,qs.get('tab')||'')?qs.get('tab'):'steps',f:{q:(qs.get('q')||'').toLowerCase()},page:1,size:25,sort:null,dir:1};
$('#tabs').innerHTML=Object.entries(TABS).map(([k,t])=>`<button aria-pressed="${k===S.tab}" data-tab="${k}">${t.label}<span class="n">${t.rows.length}</span></button>`).join('');
$('#tabs').querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{S.tab=b.dataset.tab;S.f={q:''};S.page=1;S.sort=null;setup()});

function syncUrl(){const p=new URLSearchParams();if(S.tab!=='steps')p.set('tab',S.tab);if(S.f.q)p.set('q',S.f.q);history.replaceState(null,'',p.toString()?'?'+p:location.pathname)}
function setup(focusFilter){
  const T=TABS[S.tab];
  $('#tabs').querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.tab===S.tab));
  if(!S.sort){S.sort=T.sort;S.dir=T.dir}
  $('#summary').innerHTML=T.summary?T.summary():'';
  $('#filters').innerHTML=`<label class="field search"><span>Search</span><span style="position:relative;display:block">${I.search.replace('<svg','<svg style="position:absolute;left:12px;top:50%;translate:0 -50%;width:16px;height:16px;color:var(--muted)"')}<input class="input" data-f="q" type="search" placeholder="Search ${T.label.toLowerCase()}" value="${esc(S.f.q||'')}" style="padding-left:36px"></span></label>`+T.filters;
  $('#filters').querySelectorAll('[data-f]').forEach(i=>{
    if(i.type==='checkbox')i.checked=!!S.f[i.dataset.f];
    else if(i.dataset.f!=='q')i.value=S.f[i.dataset.f]||'';
    const h=()=>{S.f[i.dataset.f]=i.type==='checkbox'?i.checked:(i.dataset.f==='q'?i.value.trim().toLowerCase():i.value);S.page=1;render()};
    i.addEventListener(i.dataset.f==='q'?'input':'change',h);
  });
  syncUrl();
  render();
  if(focusFilter){const c=document.querySelector(focusFilter==='*'?'#filters [data-f="q"]':'#filters [data-f="'+focusFilter+'"]');c&&c.focus()}
}
function render(){
  const T=TABS[S.tab];
  syncUrl();
  const kept=document.activeElement&&document.activeElement.closest&&document.activeElement.closest('#tbl thead,#pager,#active')?{...document.activeElement.dataset,label:document.activeElement.getAttribute('aria-label')||''}:null;
  const col=T.cols.find(c=>c.k===S.sort)||T.cols[0];
  const rows=T.rows.filter(r=>T.match(r,S.f)).sort((a,b)=>{const x=col.s(a),y=col.s(b);return (x<y?-1:x>y?1:0)*S.dir});
  // chips
  const labels=[];$('#filters').querySelectorAll('[data-f]').forEach(i=>{const v=S.f[i.dataset.f];if(!v)return;
    const l=i.dataset.f==='q'?`“${v}”`:i.type==='checkbox'?i.parentElement.textContent.trim():i.options[i.selectedIndex].text;labels.push([i.dataset.f,l])});
  const liveText=`${rows.length} of ${T.rows.length} ${T.label.toLowerCase()}${rows.length?`, showing ${(S.page-1)*S.size+1} to ${Math.min(S.page*S.size,rows.length)}`:''}`;
  if($('#live').textContent!==liveText)$('#live').textContent=liveText; // a live region is only written when its text changes
  $('#active').innerHTML=`<span class="count"><strong>${rows.length}</strong> of ${T.rows.length} ${T.label.toLowerCase()}</span>`+labels.map(([k,l])=>`<button class="chip" data-k="${k}" aria-label="Remove filter ${esc(l)}">${esc(l)}${I.x}</button>`).join('')+(labels.length>1?'<button class="btn ghost sm" data-k="*">Clear all</button>':'');
  $('#active').querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{if(b.dataset.k==='*')S.f={q:''};else{const c=document.querySelector('#filters [data-f="'+b.dataset.k+'"]');S.f[b.dataset.k]=c&&c.type==='checkbox'?false:''}setup(b.dataset.k)});
  const pages=Math.max(1,Math.ceil(rows.length/S.size));if(S.page>pages)S.page=pages;
  const slice=rows.slice((S.page-1)*S.size,S.page*S.size);
  const tbl=$('#tbl');
  tbl.tHead.innerHTML='<tr>'+T.cols.map(c=>`<th scope="col" class="${c.num?'num':''}" ${c.k===S.sort?`aria-sort="${S.dir>0?'ascending':'descending'}"`:''}><button data-sort="${c.k}">${c.l}${I.arr}</button></th>`).join('')+'</tr>';
  tbl.tHead.querySelectorAll('[data-sort]').forEach(b=>b.onclick=()=>{const k=b.dataset.sort;if(S.sort===k)S.dir*=-1;else{S.sort=k;S.dir=T.cols.find(c=>c.k===k).num?-1:1}render()});
  tbl.tBodies[0].innerHTML=slice.map((r,i)=>`<tr tabindex="0" data-i="${i}">${T.cols.map(c=>`<td class="${c.num?'num':''}">${c.r(r)}</td>`).join('')}</tr>`).join('')||`<tr><td colspan="${T.cols.length}"><div class="empty"><h3>Nothing matches these filters</h3>Remove a filter to see more.</div></td></tr>`;
  $('#cards').innerHTML=slice.map((r,i)=>`<article class="ecard" tabindex="0" role="button" data-i="${i}">${T.card(r)}</article>`).join('')||'<div class="empty"><h3>Nothing matches these filters</h3></div>';
  document.querySelectorAll('[data-stop]').forEach(a=>a.addEventListener('click',e=>e.stopPropagation()));
  document.querySelectorAll('#tbl tbody [data-i],#cards [data-i]').forEach(el=>{const r=slice[+el.dataset.i];el.onclick=()=>T.open(r);el.onkeydown=e=>{if(e.target===el&&(e.key==='Enter'||e.key===' ')){e.preventDefault();T.open(r)}}});
  const p=S.page;let nums=[1,p-1,p,p+1,pages].filter((n,i,a)=>n>=1&&n<=pages&&a.indexOf(n)===i).sort((a,b)=>a-b);
  let h='';nums.forEach((n,i)=>{if(i&&n-nums[i-1]>1)h+='<span class="muted">…</span>';h+=`<button data-p="${n}" ${n===p?'aria-current="page"':''}>${n}</button>`});
  $('#pager').innerHTML=`<span>${rows.length?(p-1)*S.size+1:0}–${Math.min(p*S.size,rows.length)} of ${rows.length}</span><div class="pages"><button data-p="${p-1}" ${p<=1?'disabled':''} aria-label="Previous page">${I.chevL}</button>${h}<button data-p="${p+1}" ${p>=pages?'disabled':''} aria-label="Next page">${I.chevR}</button></div>`;
  $('#pager').querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{S.page=+b.dataset.p;render()});
  if(kept){const k=Object.entries(kept)[0];const sel=k&&({sort:'#tbl [data-sort="',p:'#pager [data-p="',k:'#active [data-k="'}[k[0]]);const all=sel?[...document.querySelectorAll(sel+CSS.escape(k[1])+'"]')]:[];const byLabel=kept.label?[...document.querySelectorAll('#pager [aria-label]')].find(x=>x.getAttribute('aria-label')===kept.label):null;const t=byLabel&&!byLabel.disabled?byLabel:all.find(x=>(x.getAttribute('aria-label')||'')===kept.label)||all[0];if(t&&!t.disabled)t.focus()}
}
setup();
}
