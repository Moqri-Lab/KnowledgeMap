// Browser checks for the pages. Not run by CI (it needs Chrome). Run it by hand:
//   python3 -m http.server -d ad 8791 &   then   node tests/km/browser/smoke.mjs   (set CHROME_BIN and KM_URL if needed)
import { launch } from "./cdp.mjs";
import { readFileSync } from "node:fs";
const B = process.env.KM_URL || "http://127.0.0.1:8791/";
const kg = JSON.parse(readFileSync(new URL("../../../ad/kg.json", import.meta.url), "utf8"));
const b = await launch();
const results = [];
const ok = (name, cond, extra = "") => { const s = cond ? "PASS" : "FAIL"; results.push([s, name, extra]); console.log(s, name, !cond && extra ? extra : ""); };
const viewIs = (v) => b.eval(`document.getElementById('v-${v}').getAttribute('aria-pressed')==='true'`);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const TAB = ["Tab", "Tab", 9], ENTER = ["Enter", "Enter", 13], ESC = ["Escape", "Escape", 27], DOWN = ["ArrowDown", "ArrowDown", 40];

await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
ok("96 nodes, 182 edges drawn", await b.eval(`document.querySelectorAll('.nd').length===96&&document.querySelectorAll('.edge').length===182`));
ok("no console errors or CSP violations", b.logs.filter((l) => /error|Refused|EXCEPTION/i.test(l) && !/favicon/.test(l)).length === 0, b.logs.join(" | ").slice(0, 200));
// open a node by click, check the drawer and the focus trap
await b.eval(`const g=document.querySelector('.nd[data-n="h_tau"]');g.focus();g.dispatchEvent(new MouseEvent('click',{bubbles:true}))`);
await sleep(400);
ok("drawer opens with the state name", await b.eval(`document.querySelector('.drawer.on #dr-title')?.textContent.includes('au')`));
ok("drawer is not inert when open", await b.eval(`document.querySelector('.drawer').inert===false`));
let trapped = true;
for (let i = 0; i < 45; i++) { await b.key(...TAB); if (!(await b.eval(`document.querySelector('.drawer').contains(document.activeElement)`))) { trapped = false; break; } }
ok("Tab stays inside the open drawer for 45 presses", trapped);
await b.key(...ESC); await sleep(400);
ok("Escape closes the drawer and makes it inert", await b.eval(`!document.querySelector('.drawer').classList.contains('on')&&document.querySelector('.drawer').inert===true`));
ok("focus returns to the node that opened the drawer", await b.eval(`document.activeElement===document.querySelector('.nd[data-n="h_tau"]')`));
// open a step from a hub and check quotes render, escaped
await b.eval(`document.querySelector('.hit[data-e="g_e2"]')?.dispatchEvent(new MouseEvent('click',{bubbles:true}))`);
await sleep(400);
ok("step drawer shows quotes with PMID links", await b.eval(`(()=>{const qs=[...document.querySelectorAll('.drawer.on .quote')],as=[...document.querySelectorAll('.drawer.on .quote a')];return qs.length>0&&as.length>0&&qs.every(q=>q.querySelector('a'))&&as.every(a=>/^https:\\/\\/pubmed\\.ncbi\\.nlm\\.nih\\.gov\\/\\d+\\/$/.test(a.href)&&a.rel.includes('noopener'))})()`));
ok("quotes keep their verified mark", await b.eval(`document.querySelectorAll('.drawer.on .ok-mark').length>0`));
await b.key(...ESC); await sleep(300);
// same-page hash link traces
await b.eval(`location.hash='#trace=h_tau'`); await sleep(800);
ok("a same-page #trace link turns on the trace bar", await b.eval(`document.getElementById('trace-bar').classList.contains('on')`));
await b.eval(`document.getElementById('trace-clear').click()`);
// filters and list view agree
await b.eval(`document.querySelector('[data-only="el"]').click()`); await sleep(300);
const mapCount = await b.eval(`+/(\\d+) steps/.exec(document.getElementById('vis-count').textContent)[1]`);
await b.eval(`document.getElementById('v-list').click()`); await sleep(300);
ok("the List view is on before counting its rows", await viewIs("list"));
const listCount = await b.eval(`document.querySelectorAll('#listview .lrow').length`);
ok("map and list show the same steps after filtering to one arm", mapCount === listCount, `map ${mapCount}, list ${listCount}`);
await b.eval(`document.getElementById('arms-all').click();document.getElementById('v-map').click()`); await sleep(300);
// status chips: all four present
ok("four status chips", await b.eval(`document.querySelectorAll('#status [data-s]').length===4`));
await b.eval(`document.querySelector('#status [data-s="S"]').click()`); await sleep(200);
ok("the map draws Supported edges to hide", await b.eval(`document.querySelectorAll('.edge.S').length>0`));
ok("hiding Supported hides its edges", await b.eval(`document.querySelectorAll('.edge.S.hide').length===document.querySelectorAll('.edge.S').length&&document.querySelectorAll('.edge.E.hide').length===0`));
await b.eval(`document.querySelector('#status [data-s="S"]').click()`);
// search combobox
await b.eval(`const q=document.getElementById('q');q.focus();q.value='tau';q.dispatchEvent(new Event('input'))`); await sleep(200);
await b.key(...DOWN); await sleep(100);
ok("search options have ids and the input names the active one", await b.eval(`(()=>{const q=document.getElementById('q');const id=q.getAttribute('aria-activedescendant');return !!id&&!!document.getElementById(id)&&document.querySelectorAll('#sugg [role=option]').length>0})()`));
await b.key(...ESC);
// keyboard: tab order follows columns (the first nodes are Cause-column nodes)
const firstCol = await b.eval(`(()=>{const xs=[...document.querySelectorAll('.nd')].slice(0,5).map(g=>g.getAttribute('transform'));return xs.length===5&&xs.every(t=>t.startsWith('translate(30,'))})()`);
ok("DOM order starts with the Cause column", firstCol);
// dark theme and phone width screenshots
await b.eval(`document.querySelector('[data-theme-toggle]').click()`); await sleep(300);
ok("theme toggle sets dark", await b.eval(`document.documentElement.dataset.theme==='dark'`));
await b.eval(`document.querySelector('[data-theme-toggle]').click()`);
// deep dives (deep_dive on a step in kg.json)
const deeps = kg.edges.filter((e) => e.deep_dive);
const nodeShort = (id) => { const n = kg.nodes.find((x) => x.id === id); return n.short || n.label; };
// what the report itself says it is, read from its file, so an error page or the wrong page in the frame fails
const reportFile = readFileSync(new URL("../../../ad/" + deeps[0].deep_dive.href, import.meta.url), "utf8");
const reportTitle = /<title>(.*?)<\/title>/.exec(reportFile)[1], reportH1 = /<h1>(.*?)<\/h1>/.exec(reportFile)[1];
const deepOpen = () => b.eval(`JSON.stringify((()=>{const d=document.querySelector('.drawer.on');const f=d?.querySelector('iframe');const doc=f?.contentDocument;const r=f?.getBoundingClientRect();return {title:d?.querySelector('#dr-title').textContent,wide:!!d?.classList.contains('wide'),ft:f?.title,h1:doc?.querySelector('h1')?.textContent,dtitle:doc?.title,fw:r?.width,fh:r?.height,bg:doc?.body&&getComputedStyle(doc.body).backgroundColor,theme:doc?.documentElement.dataset.theme,sw:doc?.documentElement.scrollWidth,vw:doc?.documentElement.clientWidth,pageSw:document.documentElement.scrollWidth,pageVw:document.documentElement.clientWidth}})())`).then(JSON.parse);
ok("the map page lists every deep dive with its title, summary and a full-page link", await b.eval(`(()=>{const d=${JSON.stringify(deeps.map((e) => [e.id, e.deep_dive]))};const cards=[...document.querySelectorAll('#deeps .deep')];return cards.length===d.length&&d.every(([id,x],i)=>{const c=cards[i];return c.querySelector('h3').textContent===x.title&&c.querySelector('p').textContent===x.summary&&c.querySelector('a').getAttribute('href')===x.href&&c.querySelector('[data-deep]').dataset.deep===id})})()`));
await b.eval(`document.getElementById('deep-go').click()`); await sleep(400);
ok("the deep-dive link under the title opens the panel at the Deep dives section", await b.eval(`document.activeElement.id==='deep-h'&&!document.getElementById('side').inert`));
const deepLoaded = () => b.waitFor(`document.querySelector('.drawer.on iframe')?.contentDocument?.documentElement?.dataset.theme`, 5000);
await b.eval(`document.querySelector('#deeps [data-deep]').click()`); await deepLoaded();
let dd = await deepOpen();
const stepCaption = await b.eval(`document.querySelector('.drawer.on .dd-step').textContent`);
ok("the drawer identifies the linked step without limiting the report to it", stepCaption.startsWith("Linked step: " + nodeShort(deeps[0].source)) && stepCaption.endsWith(nodeShort(deeps[0].target)), stepCaption);
ok("Read the deep dive opens the report in a wide drawer, in a titled iframe that loads", dd.title === deeps[0].deep_dive.title && dd.wide && dd.ft === deeps[0].deep_dive.title && dd.theme === "light", JSON.stringify(dd));
ok("the iframe shows the real report, not an error page", dd.dtitle === reportTitle && dd.h1 === reportH1, JSON.stringify(dd));
const lightBg = dd.bg;
await b.eval(`document.querySelector('[data-theme-toggle]').click()`); await sleep(200);
dd = await deepOpen();
ok("the embedded report follows the theme toggle and repaints", dd.theme === "dark" && dd.bg !== lightBg, `${lightBg} -> ${dd.bg}`);
await b.eval(`document.querySelector('[data-theme-toggle]').click()`);
await b.key(...ESC); await sleep(400);
await b.eval(`location.hash='#step=${deeps[0].id}'`); await sleep(600);
await b.eval(`document.querySelector('.drawer.on [data-deep]').click()`); await sleep(1200);
const fromStep = (await deepOpen()).title;
await b.eval(`document.querySelector('.drawer.on [data-back]').click()`); await sleep(400);
ok("a step's evidence drawer links to its deep dive, and Back returns to the step", fromStep === deeps[0].deep_dive.title && await b.eval(`document.querySelector('.drawer.on .dd-title')?.textContent===${JSON.stringify(deeps[0].deep_dive.title)}&&!document.querySelector('.drawer.on').classList.contains('wide')`));
await b.key(...ESC); await sleep(300);
await b.emulate(375, 812, true); await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('deep-go').click()`); await sleep(500);
await b.eval(`document.querySelector('#deeps [data-deep]').click()`); await deepLoaded();
dd = await deepOpen();
ok("at 375px the deep dive opens from the title row with no sideways scroll on the page or in the report", dd.h1 === reportH1 && dd.fw > 200 && dd.fh > 200 && dd.pageSw <= dd.pageVw + 1 && dd.sw <= dd.vw + 1, JSON.stringify(dd));
await b.key(...ESC); await sleep(300);
await b.emulate(1440, 900);

// explore
await b.goto(B + "explore.html", 2000);
ok("tabs show 181, 96, 293, 31", (await b.eval(`[...document.querySelectorAll('#tabs .n')].map(e=>e.textContent).join(',')`)) === "181,96,293,31");
await b.eval(`document.querySelector('[data-tab="papers"]').click()`); await sleep(300);
await b.eval(`document.querySelector('#tbl [data-sort="pmid"]').click()`); await sleep(200);
const pmids = () => b.eval(`[...document.querySelectorAll('#tbl tbody tr td:nth-child(3)')].map(e=>+e.textContent.replace(/\\D/g,''))`);
const direction = (a) => a.every((v, i) => i === 0 || v >= a[i - 1]) ? "ascending" : a.every((v, i) => i === 0 || v <= a[i - 1]) ? "descending" : "unsorted";
const pm = await pmids();
ok("PMID sorts as a number", pm.length>1 && direction(pm) !== "unsorted", pm.slice(0,4).join(','));
await b.eval(`document.querySelector('#tbl [data-sort="pmid"]').focus()`);
await b.key(...ENTER); await sleep(300);
const pm2 = await pmids();
ok("a real Enter on a sort button reverses the sort and keeps the focus on it", direction(pm2) !== "unsorted" && direction(pm2) !== direction(pm) && await b.eval(`document.activeElement?.dataset?.sort==='pmid'`), `${direction(pm)} then ${direction(pm2)}`);
await b.eval(`document.querySelector('[data-tab="steps"]').click()`); await sleep(300);
await b.eval(`document.querySelector('#tbl tbody tr').click()`); await sleep(400);
ok("clicking a row opens the step drawer", await b.eval(`document.querySelector('.drawer.on')!==null`));
await b.key(...ESC);
// gaps
await b.goto(B + "gaps.html", 2000);
ok("the unfiltered gaps list has steps", await b.eval(`document.querySelectorAll('#gaps .card .tag.mono').length>0`));
const gapN = await b.eval(`+(/of (\\d+) steps/.exec(document.getElementById('gap-note').textContent)||[])[1]`);
const nonDefining = kg.edges.filter((e) => e.relation !== "defines").length;
ok("the gaps list counts every step except the defining link", gapN === nonDefining && gapN !== kg.edges.length, `note ${gapN}, expected ${nonDefining}, all ${kg.edges.length}`);
ok("no definitional link in the gaps list", await b.eval(`![...document.querySelectorAll('#gaps .card .tag.mono')].some(t=>t.textContent==='h_def1')`));
await b.eval(`document.querySelector('#gfilter [data-g="contested"]').click()`); await sleep(300);
ok("contested filter lists only contested steps", await b.eval(`[...document.querySelectorAll('#gaps .card')].every(c=>c.textContent.includes('Contested'))&&document.querySelectorAll('#gaps .card').length>0`));
ok("matrix cells have text alternatives", await b.eval(`document.querySelectorAll('#matrix td .sr-only').length>0`));
// phone widths
for (const w of [360, 390]) {
  await b.emulate(w, 800, true);
  for (const p of ["index.html", "explore.html", "gaps.html", "about.html"]) {
    await b.goto(B + p, 1500);
    const r = await b.eval(`({sw:document.documentElement.scrollWidth,vw:document.documentElement.clientWidth})`);
    ok(`no sideways scroll at ${w}px on ${p}`, r.sw <= r.vw + 1, JSON.stringify(r));
  }
}

// --- regressions found by the judges
await b.emulate(1440, 900);
await b.goto(B + "index.html#trace=constructor", 2500);
ok("#trace=constructor does not break the map", await b.eval(`document.querySelectorAll('.nd').length===96&&!document.getElementById('trace-bar').classList.contains('on')`));
await b.eval(`document.querySelector('#status [data-s="P"]').click()`); await sleep(200);
ok("filters still work afterwards", await b.eval(`document.querySelectorAll('.edge.P.hide').length>0`));
await b.goto(B + "explore.html?tab=constructor", 2000);
ok("?tab=constructor falls back to Steps", await b.eval(`document.querySelector('#tabs [aria-pressed="true"]').dataset.tab==='steps'&&document.querySelectorAll('#tbl tbody tr').length>0`));
await b.eval(`const sw=document.querySelector('[data-f="single"]');sw.click();const q=document.querySelector('[data-f="q"]');q.value='tau';q.dispatchEvent(new Event('input'))`); await sleep(300);
await b.eval(`document.querySelector('#active [data-k="q"]').click()`); await sleep(300);
ok("removing the search chip keeps the switch in step with the filter", await b.eval(`(()=>{const sw=document.querySelector('[data-f="single"]');return sw.checked===true&&!!document.querySelector('#active [data-k="single"]')})()`));
await b.eval(`document.querySelector('#active [data-k="single"]').click()`); await sleep(300);
ok("removing the switch chip turns the switch off", await b.eval(`document.querySelector('[data-f="single"]').checked===false`));
await b.eval(`document.querySelector('[data-tab="papers"]').click()`); await sleep(300);
await b.eval(`const a=document.querySelector('#tbl tbody a');a.focus()`);
await b.key("Enter","Enter",13); await sleep(300);
ok("Enter on a PMID link does not also open the drawer", await b.eval(`!document.querySelector('.drawer.on')`));
await b.emulate(390, 800, true);
await b.goto(B + "index.html", 2000);
ok("closed filter panel is inert on a phone", await b.eval(`document.getElementById('side').inert===true`));
await b.eval(`document.getElementById('filters-btn').click()`); await sleep(300);
ok("open filter panel is not inert", await b.eval(`document.getElementById('side').inert===false`));
await b.key("Escape","Escape",27); await sleep(300);
ok("Escape closes the filter panel and returns focus to its button", await b.eval(`!document.getElementById('side').classList.contains('open')&&document.activeElement===document.getElementById('filters-btn')&&document.getElementById('side').inert===true`));
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2000);
ok("filter panel is never inert on a wide screen", await b.eval(`document.getElementById('side').inert===false`));
ok("arm counts include shared steps (Tau)", await b.eval(`+[...document.querySelectorAll('#arms .arm-row')].find(r=>r.textContent.includes('Tau')).querySelector('.ct').textContent>=19`));

// --- found by later reviews
await b.goto(B + "explore.html?tab=states", 2000);
await b.eval(`const sel=document.querySelector('[data-f="scale"]');sel.value='3';sel.dispatchEvent(new Event('change'))`); await sleep(300);
ok("filtering states by the Cell scale gives 18", await b.eval(`/18 of 96/.test(document.getElementById('active').textContent)`));
await b.eval(`document.querySelector('#active [data-k="scale"]').focus()`);
await b.key(...ENTER); await sleep(300);
ok("removing the Scale chip with Enter shows all 96 states", await b.eval(`/96 of 96/.test(document.getElementById('active').textContent)&&document.querySelector('[data-f="scale"]').value===''`));
ok("focus moves to the filter whose chip was removed, not to the page", await b.eval(`document.activeElement?.dataset?.f==='scale'`));
await b.goto(B + "explore.html", 2000);
ok("the Steps arm filter lists its arms", await b.eval(`document.querySelectorAll('[data-f="arm"] option').length>1`));
ok("the Steps arm filter has no empty Shared option", await b.eval(`![...document.querySelectorAll('[data-f="arm"] option')].some(o=>/shared/i.test(o.textContent))`));

await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
await b.eval(`document.documentElement.dataset.theme='light'`);
await b.eval(`const g=document.querySelector('.nd[data-n="h_tau"]');g.focus();g.dispatchEvent(new MouseEvent('click',{bubbles:true}))`); await sleep(400);
ok("the backdrop covers the page in the light theme", await b.eval(`(()=>{const s=document.querySelector('.scrim');const c=getComputedStyle(s);return c.position==='fixed'&&s.getBoundingClientRect().height>=window.innerHeight-1})()`));
await b.key(...ESC); await sleep(300);
await b.eval(`document.querySelector('[data-only="ta"]').click();document.getElementById('v-list').click()`); await sleep(300);
ok("the List view is on before checking the Tau list", await viewIs("list"));
ok("with only Tau on, the list has only the Tau heading and 21 steps", await b.eval(`(()=>{const h=[...document.querySelectorAll('#listview .arm-sec h2')].map(x=>x.textContent);return h.length===1&&h[0].includes('Tau')&&document.querySelectorAll('#listview .lrow').length===21})()`));
await b.eval(`document.getElementById('arms-all').click();document.getElementById('v-map').click()`);
await b.goto(B + "explore.html?tab=therapies", 2000);
ok("a therapy shows its own arm, not Hub", await b.eval(`(()=>{const r=[...document.querySelectorAll('#tbl tbody tr')].find(x=>x.textContent.includes('Lecanemab'));return !!r&&r.textContent.includes('Amyloid')&&!r.textContent.includes('Hub')})()`));
await b.goto(B + "explore.html?q=apoe%20e4", 2000);
await b.eval(`location.reload()`); await sleep(1800);
ok("?q= survives a reload and filters", await b.eval(`document.querySelector('[data-f="q"]').value.toLowerCase()==='apoe e4'&&document.querySelectorAll('#tbl tbody tr').length>0&&document.querySelectorAll('#tbl tbody tr').length<25`));
await b.emulate(360, 800, true);
await b.goto(B + "index.html", 2000);
await b.eval(`document.getElementById('v-list').click()`); await sleep(300);
ok("the List view is on in the phone list", await viewIs("list"));
ok("inhibiting steps are labelled in the phone list", await b.eval(`[...document.querySelectorAll('#listview .lrow')].some(r=>r.textContent.includes('inhibits'))`));
await b.emulate(1440, 900);
await b.goto(B + "gaps.html", 2000);
ok("the matrix says no arm reaches the disease hub by a causal step", await b.eval(`(()=>{const f=[...document.querySelectorAll('#matrix tfoot td')];return f[f.length-1].textContent.trim()==='0 of 8'})()`));
ok("the metabolism arm reaches the mitochondria hub", await b.eval(`(()=>{const hdr=[...document.querySelectorAll('#matrix thead th')];const i=hdr.findIndex(h=>/Mitochondrial/.test(h.textContent));const row=[...document.querySelectorAll('#matrix tbody tr')].find(r=>/Metabolism/.test(r.textContent));return i>0&&row.children[i].classList.contains('y')})()`));

// --- third round of reviews
await b.emulate(1440, 900);
await b.goto(B + "explore.html", 2000);
await b.eval(`document.querySelector('#pager [aria-label="Next page"]').focus()`);
for (let i = 0; i < 3; i++) { await b.key(...ENTER); await sleep(200); }
ok("Enter on Next page moves one page each time (page 4 after three presses)", await b.eval(`document.querySelector('#pager [aria-current="page"]').textContent==='4'&&document.activeElement.getAttribute('aria-label')==='Next page'`));
await b.eval(`const q=document.querySelector('[data-f="q"]');q.value='tau';q.dispatchEvent(new Event('input'))`); await sleep(300);
ok("a live region announces the filtered count and the page range", await b.eval(`(()=>{const t=document.getElementById('live').textContent;const m=/^(\\d+) of 181 steps, showing 1 to (\\d+)$/.exec(t);return !!m&&+m[1]<181&&+m[2]===Math.min(25,+m[1])&&document.getElementById('live').getAttribute('role')==='status'})()`));
ok("the evidence sections are buttons, not a half-built tab widget", await b.eval(`!document.querySelector('[role="tab"]')&&document.querySelectorAll('#tabs [aria-pressed]').length===4`));
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(300);
ok("the Map view is on before the Shift+T check", await viewIs("map"));
await b.waitFor(`!!document.querySelector('.nd[data-n="h_tau"]')`, 8000);
await b.eval(`document.querySelector('.nd[data-n="h_tau"]').focus()`);
await b.eval(`window.__shiftT=null;addEventListener('keydown',(e)=>{if(e.key==='T')window.__shiftT=e.shiftKey},{once:true})`);
await b.key("T", "KeyT", 84, 8); await sleep(500);
ok("Shift+T traces as well as t", await b.eval(`window.__shiftT===true&&document.getElementById('trace-bar').classList.contains('on')`));
await b.goto(B + "index.html#step=h_def1", 2500);
ok("the defining link is described as one, with no status badge", await b.eval(`(()=>{const d=document.querySelector('.drawer.on');return !!d&&/Defining link/.test(d.textContent)&&!d.querySelector('.dr-head .badge')})()`));

// --- fourth round
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(200);
await b.waitFor(`!!document.querySelector('[data-only="mi"]')`, 8000);
await b.eval(`document.querySelector('[data-only="mi"]').click();document.getElementById('v-list').click()`); await sleep(400);
ok("the List view is on before counting the Metabolism rows", await viewIs("list"));
const chip = await b.eval(`+[...document.querySelectorAll('#arms .arm-row')].find(r=>r.textContent.includes('Metabolism')).querySelector('.ct').textContent`);
const listed = await b.eval(`document.querySelectorAll('#listview .lrow').length`);
ok("with only Metabolism on, the list shows as many steps as the arm chip counts", chip === listed, `chip ${chip}, list ${listed}`);
await b.eval(`document.getElementById('arms-all').click();document.getElementById('v-map').click()`);
await b.goto(B + "index.html#node=h_ad", 2500);
ok("the disease state is 'Defined by' cognitive decline, with no status badge", await b.eval(`(()=>{const d=document.querySelector('.drawer.on');return !!d&&/Defined by/.test(d.textContent)&&!/Caused by/.test(d.textContent)&&!d.querySelector('.step-list .badge')})()`));
await b.goto(B + "index.html#node=am_a673t", 2500);
ok("a protective variant's drawer shows that its step decreases the next state", await b.eval(`/decreases/.test(document.querySelector('.drawer.on .step-list')?.textContent||'')`));

// --- fifth round: the defining link
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(200);
await b.eval(`document.querySelector('#status [data-s="E"]').click()`); await sleep(300);
ok("switching Established off keeps the Alzheimer disease state on the map", await b.eval(`!document.querySelector('.nd[data-n="h_ad"]').classList.contains('hide')`));
await b.eval(`document.querySelector('#status [data-s="E"]').click()`);
await b.eval(`document.querySelector('.nd[data-n="h_ad"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))`); await sleep(400);
ok("the disease state says Defined by, offers no dead search link and counts 0 causes", await b.eval(`(()=>{const d=document.querySelector('.drawer.on');return /Defined by/.test(d.textContent)&&!/All steps with this state/.test(d.textContent)})()`));
ok("the disease state's label counts 0 causes", await b.eval(`/0 causes/.test(document.querySelector('.nd[data-n="h_ad"]').getAttribute('aria-label'))`));
await b.key(...ESC);
await b.goto(B + "index.html#node=h_cog", 2500);
ok("cognitive decline says Defines, not Leads to", await b.eval(`/Defines/.test(document.querySelector('.drawer.on').textContent)&&!/Leads to/.test(document.querySelector('.drawer.on').textContent)`));

// --- found by a last review: step ids with capital letters
await b.goto(B + "explore.html?q=g_eT1", 2000);
ok("a step id with a capital letter can be found by its id", await b.eval(`document.querySelectorAll('#tbl tbody tr').length===1&&/g_eT1/.test(document.querySelector('#tbl tbody tr').textContent)`));

// --- the numbers leave out the defining link
await b.goto(B + "index.html#trace=h_ad", 2500);
ok("tracing the disease state counts 0 downstream and no states reached only through the defining link", await b.eval(`/0 downstream/.test(document.getElementById('trace-text').textContent)&&!/ 95 upstream/.test(document.getElementById('trace-text').textContent)`));
await b.eval(`document.getElementById('trace-clear').click()`);
await b.goto(B + "index.html#node=h_neur", 2500);
ok("a state's downstream count agrees with its list of effects when there is one chain", await b.eval(`(()=>{const d=document.querySelector('.drawer.on').textContent;return /Leads to\\s*1/.test(d)&&/Downstream states\\s*1/.test(d)})()`));

// --- last low findings
await b.goto(B + "index.html#trace=h_tau", 2500);
await b.eval(`window.__w=0;new MutationObserver(m=>{window.__w+=m.length}).observe(document.getElementById('vis-count'),{childList:true,characterData:true,subtree:true})`);
await b.eval(`document.querySelector('.nd[data-n="h_tau"]').focus()`);
for (let i = 0; i < 4; i++) await b.key(...TAB);
ok("the live regions of the map are not rewritten when their text is the same", await b.eval(`window.__w<=1`));
await b.goto(B + "explore.html?tab=papers", 2000);
const therapyOnly = kg.evidence.find((v) => !kg.edges.some((e) => (e.evidence || []).includes(v.id)));
await b.eval(`[...document.querySelectorAll('#tbl tbody tr')].length`);
await b.goto(B + "explore.html?tab=papers&q=" + therapyOnly.pmid, 2000);
await b.eval(`document.querySelector('#tbl tbody tr').click()`); await sleep(500);
await b.eval(`document.querySelector('.drawer.on [data-node]')?.click()`); await sleep(500);
ok("a quote that backs only a therapy leads to that therapy's state, which lists the quote under the therapy", await b.eval(`[...document.querySelectorAll('.drawer.on .ther-ev')].some((d)=>d.textContent.includes('PMID '+${JSON.stringify(therapyOnly.pmid)}))`));
ok("the table says that a row can be opened", await b.eval(`/press Enter on it/.test(document.getElementById('row-hint').textContent)&&document.getElementById('tbl').getAttribute('aria-describedby')==='row-hint'`));

// --- last review of the redesign
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(200);
await b.eval(`document.querySelector('[data-only="am"]').click()`); await sleep(300);
await b.eval(`const q=document.getElementById('q');q.focus();q.value='sleep loss';q.dispatchEvent(new Event('input'))`); await sleep(200);
await b.key(...DOWN); await b.key(...ENTER); await sleep(900);
ok("a state found by search is shown even when a filter hid it", await b.eval(`(()=>{const n=document.querySelector('.nd[data-n="cv_sleep"]');return !!n&&!n.classList.contains('hide')&&document.getElementById('trace-bar').classList.contains('on')})()`));
await b.goto(B + "explore.html?tab=papers&q=8705854", 2000);
await b.eval(`document.querySelector('#tbl tbody tr').click()`); await sleep(500);
ok("a quote used by several steps lists all of them", await b.eval(`(()=>{const d=document.querySelector('.drawer.on');return !!d&&/Steps that cite it/.test(d.textContent)&&d.querySelectorAll('.step-list [data-step]').length>=3})()`));
await b.emulate(360, 800, true);
await b.goto(B + "explore.html?tab=papers", 2000);
ok("phone quote cards say when a quote contradicts", await b.eval(`document.querySelectorAll('#cards .badge.cont').length>0`));
await b.goto(B + "explore.html?tab=therapies", 2000);
ok("phone therapy cards name the arm", await b.eval(`/Amyloid/.test([...document.querySelectorAll('#cards .ecard')].find(c=>/Lecanemab/.test(c.textContent)).textContent)`));
await b.goto(B + "index.html", 2000);
await b.eval(`document.getElementById('filters-btn').click()`); await sleep(300);
let stayed = true;
for (let i = 0; i < 45; i++) { await b.key(...TAB); if (!(await b.eval(`document.getElementById('side').contains(document.activeElement)||document.activeElement===document.body`))) { stayed = false; break; } }
ok("with the filter panel open on a phone, Tab never reaches the page behind it", stayed);
await b.eval(`document.getElementById('side-close').click()`); await sleep(300);
ok("the Close button closes the panel and frees the page", await b.eval(`!document.getElementById('side').classList.contains('open')&&document.getElementById('stage').inert===false`));
await b.emulate(1440, 900);
await b.goto(B + "gaps.html", 2000);
ok("the gaps list says how many steps there are", await b.eval(`/first 12 of \\d+ steps/.test(document.getElementById('gap-note').textContent)`));

// --- last findings of the sixth round
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(200);
await b.eval(`document.querySelector('[data-only="am"]').click()`); await sleep(300);
await b.eval(`location.hash='#trace=cv_sleep'`); await sleep(900);
ok("a #trace link to a hidden state shows the state", await b.eval(`(()=>{const n=document.querySelector('.nd[data-n="cv_sleep"]');return !n.classList.contains('hide')&&document.getElementById('trace-bar').classList.contains('on')})()`));
await b.goto(B + "about.html", 2000);
await b.eval(`Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(new Error('denied'))},configurable:true})`);
await b.eval(`document.getElementById('copy-cite').click()`); await sleep(400);
ok("the Copy button does not say Copied when the copy was refused", await b.eval(`document.getElementById('copy-cite').textContent==='Copy failed'`));
await b.emulate(390, 800, true);
await b.goto(B + "explore.html?tab=states", 2000);
ok("phone state cards carry the Outside review badge", await b.eval(`document.querySelectorAll('#cards .badge.flag').length>0`));
await b.emulate(1440, 900);
await b.goto(B + "explore.html", 2000);
await b.eval(`window.__w=0;new MutationObserver(m=>{window.__w+=m.length}).observe(document.getElementById('live'),{childList:true,characterData:true,subtree:true})`);
await b.eval(`document.querySelector('#tbl [data-sort="id"]').click()`); await sleep(300);
await b.eval(`document.querySelector('#tbl [data-sort="id"]').click()`); await sleep(300);
ok("sorting does not rewrite the live region when its text is the same", await b.eval(`window.__w===0`));

// --- seventh round
await b.emulate(390, 844, true);
await b.goto(B + "index.html#trace=h_tau", 2500);
ok("on a phone the trace bar is inside the first screen", await b.eval(`(()=>{const r=document.getElementById('trace-bar').getBoundingClientRect();const z=document.querySelector('.zoom').getBoundingClientRect();return r.bottom<=innerHeight&&r.bottom<=z.top+1})()`));
await b.goto(B + "index.html", 2000);
await b.eval(`document.getElementById('filters-btn').focus();document.getElementById('filters-btn').click()`); await sleep(300);
ok("opening the phone filter panel puts focus inside it", await b.eval(`document.getElementById('side').contains(document.activeElement)`));
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(200);
await b.eval(`(()=>{const q=document.getElementById('q');q.focus();q.value='BBB';q.dispatchEvent(new Event('input'))})()`); await sleep(200);
ok("search also finds the short name of a state", await b.eval(`document.querySelectorAll('#sugg [role=option]').length>0`));
await b.eval(`(()=>{const q=document.getElementById('q');q.value='tau';q.dispatchEvent(new Event('input'))})()`); await sleep(200);
ok("search says when more states match than it lists", await b.eval(`/Showing 8 of \\d+/.test(document.getElementById('sugg').textContent)`));
const expandedBefore = await b.eval(`document.getElementById('q').getAttribute('aria-expanded')`);
await b.key(...DOWN); await b.key(...ENTER); await sleep(500);
ok("the search box is marked expanded while suggestions show", expandedBefore === "true", String(expandedBefore));
ok("after choosing a suggestion the search box is not marked expanded", await b.eval(`document.getElementById('q').getAttribute('aria-expanded')==='false'`));
await b.goto(B + "explore.html?q=g_eT1", 2000);
ok("a step outside the anchor review says so in the table", await b.eval(`/Outside review/.test(document.querySelector('#tbl tbody').textContent)`));
await b.emulate(390, 844, true);
await b.goto(B + "explore.html", 2000);
ok("the row hint is hidden when the table is", await b.eval(`getComputedStyle(document.getElementById('row-hint')).display==='none'`));

// --- round 7 of Grok
await b.emulate(1440, 900);
await b.goto(B + "explore.html?tab=states&q=BBB", 2000);
ok("Evidence search finds a state by its short name", await b.eval(`document.querySelectorAll('#tbl tbody tr').length>0`));
await b.goto(B + "explore.html?q=BBB", 2000);
ok("Evidence search finds steps by the short name of a state", await b.eval(`document.querySelectorAll('#tbl tbody tr').length>=5`));
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(200);
ok("the Map and List buttons have a name when their text is hidden", await b.eval(`document.getElementById('v-map').getAttribute('aria-label')==='Map'&&document.getElementById('v-list').getAttribute('aria-label')==='List'`));
await b.eval(`const q=document.getElementById('q');q.focus();q.value='tau';q.dispatchEvent(new Event('input'))`.replace("const q=","(()=>{const q=")+"})()"); await sleep(150);
const expandedOpen = await b.eval(`document.getElementById('q').getAttribute('aria-expanded')`);
await b.key(...TAB); await sleep(400);
ok("the search box is marked expanded before leaving it", expandedOpen === "true", String(expandedOpen));
ok("leaving the search box marks it as not expanded", await b.eval(`document.getElementById('q').getAttribute('aria-expanded')==='false'`));
await b.emulate(390, 844, true);
await b.goto(B + "explore.html", 2000);
ok("phone cards are announced as buttons", await b.eval(`document.querySelector('#cards .ecard').getAttribute('role')==='button'`));

// --- round 8 of Opus
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
await b.eval(`document.getElementById('v-map').click()`); await sleep(200);
ok("the arm filter has no button inside its label", await b.eval(`document.querySelectorAll('#arms label button').length===0&&document.querySelectorAll('#arms [data-only]').length>0`));
await b.eval(`location.hash='#trace=h_infl'`); await sleep(700);
await b.eval(`document.querySelector('.nd[data-n="h_infl"]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))`); await sleep(500);
await b.eval(`document.querySelector('.drawer.on a[href="index.html#trace=h_infl"]').click()`); await sleep(500);
ok("Trace paths on map closes the drawer even when the hash is already the same", await b.eval(`!document.querySelector('.drawer.on')`));
await b.goto(B + "about.html", 2000);
await b.eval(`scrollTo(0, document.documentElement.scrollHeight)`); await sleep(500);
ok("the About contents marks the last section at the end of the page", await b.eval(`(()=>{const on=document.querySelector('.toc a.on');return !!on&&on===[...document.querySelectorAll('.toc a')].pop()})()`));
await b.emulate(390, 844, true);
await b.goto(B + "index.html", 2000);
await b.eval(`document.querySelector('[data-menu]').click()`); await sleep(300);
ok("opening the phone menu puts focus on its first link", await b.eval(`document.getElementById('site-nav').contains(document.activeElement)`));
await b.key(...ESC); await sleep(300);
ok("Escape closes the phone menu and returns focus to its button", await b.eval(`!document.getElementById('site-nav').classList.contains('open')&&document.activeElement===document.querySelector('[data-menu]')`));
await b.eval(`document.querySelector('[data-menu]').click()`); await sleep(200);
ok("the phone menu is open before focus leaves it", await b.eval(`document.getElementById('site-nav').classList.contains('open')`));
await b.eval(`document.querySelector('.theme-btn').focus()`); await sleep(300);
ok("the phone menu closes when focus leaves it", await b.eval(`!document.getElementById('site-nav').classList.contains('open')`));

// quotes with < > & characters are shown as text, not markup
const odd = kg.evidence.find((v) => /[<>&]/.test(v.quote) && kg.edges.some((e) => (e.evidence || []).includes(v.id)));
const oddStep = kg.edges.find((e) => (e.evidence || []).includes(odd.id));
await b.emulate(1440, 900);
await b.goto(B + "index.html#step=" + oddStep.id, 2500);
ok("a quote with < > & is shown as plain text", await b.eval(`(()=>{const q=[...document.querySelectorAll('.drawer.on blockquote')].find(x=>x.textContent===${JSON.stringify(odd.quote)});return !!q&&q.children.length===0})()`));

// round-9 regressions
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
await b.eval(`const c=document.querySelector('#opt-out');c.checked=false;c.dispatchEvent(new Event('change',{bubbles:true}))`);
await sleep(400);
const inReview = kg.edges.filter((e) => e.relation !== "defines" && e.review_section !== "beyond_review").length;
ok("excluding outside-review steps keeps every in-review step", await b.eval(`(document.querySelector('#vis-count').textContent.match(/(\\d+) steps/)||[])[1]==='${inReview}'`));
await b.goto(B + "explore.html?tab=therapies&q=" + encodeURIComponent("Aβ"), 2000);
ok("therapy search matches the target's short name", await b.eval(`!/^0 of/.test(document.body.innerText.match(/\\d+ of \\d+ therapies/)?.[0]||'0 of')`));
for (const w of [360, 768]) {
  await b.emulate(w, 800, true);
  await b.goto(B + "gaps.html", 2000);
  ok(`convergence headers are short and the arm column sticks at ${w}px`, await b.eval(`(()=>{const m=document.querySelector('#matrix'),h=m.querySelector('thead th:nth-child(2)').getBoundingClientRect().height,w=m.closest('.matrix-wrap');w.scrollLeft=220;const r=m.querySelector('th.row').getBoundingClientRect();return h<=170&&r.left>=w.getBoundingClientRect().left-1})()`));
}
await b.emulate(360, 800, true);
await b.goto(B + "explore.html", 2000);
ok("every tab fits in the viewport at 360px", await b.eval(`(()=>{const t=[...document.querySelectorAll('#tabs button')];return t.length>0&&t.every(x=>x.getBoundingClientRect().right<=360)})()`));
await b.emulate(1440, 900);

// round-9 review fixes
for (const w of [360, 768]) {
  await b.emulate(w, 800, true);
  await b.goto(B + "gaps.html", 2000);
  ok(`arm names stay inside the sticky column and the header and footer stick with it at ${w}px`, await b.eval(`(()=>{const c=document.querySelector('#matrix th.row').getBoundingClientRect().right;const ns=[...document.querySelectorAll('#matrix th.row span')],names=ns.length>0&&ns.every(x=>x.getBoundingClientRect().right<=c+1);const m=document.querySelector('#matrix'),hs=[...m.querySelectorAll('thead th:not(:first-child)')];return names&&hs.length>0&&['thead th:first-child','tfoot th'].every(q=>getComputedStyle(m.querySelector(q)).position==='sticky')&&hs.every(h=>h.scrollWidth<=h.clientWidth+1)})()`));
}
await b.emulate(1440, 900);
await b.goto(B + "about.html", 1500);
for (const id of ["cite", "limits"]) {
  await b.eval(`document.querySelector('.toc a[href="#${id}"]').click()`);
  await sleep(900);
  ok(`About: choosing "${id}" highlights it even at the end of the page`, await b.eval(`document.querySelector('.toc a.on')?.getAttribute('href')==='#${id}'`));
}
// a section the reader already scrolled past must not stay highlighted at the end of the page
await b.eval(`document.querySelector('.toc a[href="#reading"]').click()`);
await sleep(700);
await b.eval(`scrollTo(0, document.documentElement.scrollHeight)`);
await sleep(700);
ok("About: a chosen section that has scrolled off screen is not kept at the page end", await b.eval(`(()=>{const on=document.querySelector('.toc a.on');return !!on&&on.getAttribute('href')!=='#reading'&&on===[...document.querySelectorAll('.toc a')].pop()})()`));
await b.emulate(500, 800, true);
await b.goto(B + "explore.html", 2000);
ok("every tab fits in the viewport at 500px", await b.eval(`(()=>{const t=[...document.querySelectorAll('#tabs button')];return t.length>0&&t.every(x=>x.getBoundingClientRect().right<=500)})()`));
await b.emulate(1440, 900);

// arrows and lines are drawn as SVG and sit on the centre line, not on a fallback font's baseline
for (const [w, h, mobile] of [[1440, 900, false], [390, 844, true]]) {
  await b.emulate(w, h, mobile);
  await b.goto(B + "index.html#step=ta_e1", 3000);
  ok(`step drawer arrow is centred between the two state cards at ${w}px`, await b.eval(`(()=>{const f=document.querySelector('.drawer.on .step-flow');const sv=f.querySelector('.ar svg').getBoundingClientRect(),c=[...f.querySelectorAll('.nd')].map(x=>x.getBoundingClientRect()),fr=f.getBoundingClientRect();const cx=sv.left+sv.width/2,cy=sv.top+sv.height/2;return ${mobile}?Math.abs(cx-(fr.left+fr.width/2))<=1&&cy>c[0].bottom&&cy<c[1].top:Math.abs(cy-(c[0].top+c[0].height/2))<=1&&cx>c[0].right&&cx<c[1].left})()`));
}
await b.emulate(1440, 900);
await b.goto(B + "explore.html", 2000);
ok("Evidence table has no text arrow characters, and an inline arrow sits on the x-height centre", await b.eval(`(()=>{const t=document.querySelector('table, [role=table]')||document.body;if(/[\u2192\u22A3]/.test(t.innerText))return false;const ic=document.querySelector('td svg.ic');if(!ic)return false;const p=ic.parentElement,fs=parseFloat(getComputedStyle(p).fontSize);const m=document.createElement('span');m.style.cssText='display:inline-block;width:0;height:0';p.appendChild(m);const base=m.getBoundingClientRect().bottom;m.remove();const r=ic.getBoundingClientRect();return Math.abs((r.top+r.height/2)-(base-0.258*fs))<=1.2})()`));
await b.goto(B + "gaps.html", 2000);
ok("convergence cells use SVG marks centred in their cells", await b.eval(`(()=>{if(/[\u2713]/.test(document.querySelector('#matrix').innerText))return false;const cells=[...document.querySelectorAll('#matrix tbody td')];return cells.length>0&&cells.every(td=>{const sv=td.querySelector('svg');if(!sv)return false;const a=sv.getBoundingClientRect(),c=td.getBoundingClientRect();return Math.abs(a.left+a.width/2-(c.left+c.width/2))<=1&&Math.abs(a.top+a.height/2-(c.top+c.height/2))<=1})})()`));

// the tooltip arrow stays icon sized (a rule meant for the map svg once stretched it to fill the tooltip)
await b.emulate(1440, 900);
await b.goto(B + "index.html", 2500);
ok("hovering a wire shows a small arrow in the tooltip", await b.eval(`(()=>{const h=document.querySelector('[data-e]');const r=h.getBoundingClientRect();h.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerType:'mouse',clientX:r.left+r.width/2,clientY:r.top+r.height/2}));const sv=document.querySelector('#tip svg');if(!sv)return false;const a=sv.getBoundingClientRect();return a.width<=24&&a.height<=24})()`));

// filters panel: docked column, left side sheet, bottom sheet
const side = () => b.eval(`(()=>{const s=document.querySelector('#side'),f=document.querySelector('#filters-btn'),r=s.getBoundingClientRect();return JSON.stringify({inert:s.inert,role:s.getAttribute('role'),modal:s.getAttribute('aria-modal'),expanded:f.getAttribute('aria-expanded'),focus:document.activeElement.id,stageInert:document.querySelector('#stage').inert,headerInert:document.querySelector('[data-km-header]').inert,overflow:document.body.style.overflow,left:r.left,bottom:r.bottom,w:innerWidth,h:innerHeight,svgW:document.querySelector('#svg').getBoundingClientRect().width,badge:document.querySelector('#filters-n').hidden?'':document.querySelector('#filters-n').textContent,name:f.getAttribute('aria-label'),pref:(()=>{try{return localStorage.getItem('km-filters')}catch{return null}})(),h1:document.querySelectorAll('h1').length,reset:document.querySelector('#side-reset').getAttribute('aria-disabled')==='true',count:document.querySelector('#side-count').textContent})})()`).then(JSON.parse);
const clearPref = () => b.eval(`try{localStorage.removeItem('km-filters')}catch{}`);
// docked: collapse, the map keeps its centre, focus lands on the toggle, the choice is remembered
await b.emulate(1440, 900); await b.goto(B + "index.html", 600); await clearPref(); await b.goto(B + "index.html", 3000);
let d0 = await side();
const mid = () => b.eval(`(()=>{const n=document.querySelector('.nd[data-n="h_tau"]').getBoundingClientRect(),v=document.querySelector('#svg').getBoundingClientRect();return n.left+n.width/2-(v.left+v.width/2)})()`);
const m0 = await mid();
await b.eval(`document.querySelector('#side-close').click()`); await sleep(500);
const d1 = await side(), m1 = await mid();
ok("docked: the chevron collapses the panel, the map gets the width and keeps its centre, focus moves to Filters", d0.expanded === "true" && !d0.inert && d0.role === null && d1.expanded === "false" && d1.inert && d1.svgW > d0.svgW + 200 && Math.abs(m1 - m0) < 3 && d1.focus === "filters-btn" && d1.h1 === 1 && d1.pref === "closed", JSON.stringify({ m0, m1, d1 }));
await b.goto(B + "index.html", 3000);
ok("docked: a collapsed panel stays collapsed after a reload", (await side()).expanded === "false");
// tablet: closed by default whatever the saved choice, opens as a dialog, Escape returns focus, nothing is saved
await b.emulate(768, 1024, true); await b.goto(B + "index.html", 3000);
let t0 = await side();
await b.eval(`document.querySelector('#filters-btn').click()`); await sleep(500);
let t1 = await side();
ok("tablet: starts closed, opens as a modal dialog, locks the page and focuses the title", t0.expanded === "false" && t0.inert && t1.role === "dialog" && t1.modal === "true" && !t1.inert && t1.focus === "side-title" && t1.stageInert && t1.headerInert && t1.overflow === "hidden" && t1.left === 0);
await b.key(...ESC); await sleep(400);
let t2 = await side();
ok("tablet: Escape closes the sheet, releases the page and returns focus to Filters; the saved choice is untouched", t2.expanded === "false" && t2.inert && !t2.stageInert && t2.overflow === "" && t2.focus === "filters-btn" && t2.pref === "closed");
// resizing across the breakpoint while a sheet is open
await b.eval(`document.querySelector('#filters-btn').click()`); await sleep(400);
await b.emulate(1440, 900); await sleep(500);
let r1 = await side();
ok("resizing to a wide window turns the open sheet into the docked panel and frees the page", r1.role === null && !r1.stageInert && !r1.headerInert && r1.overflow === "" && r1.left === 0);
// phone: bottom sheet with a count, a badge and a working Reset
await b.emulate(390, 844, true); await b.goto(B + "index.html", 3000);
await b.eval(`document.querySelector('#filters-btn').click()`); await sleep(500);
let p1 = await side();
await b.eval(`document.querySelector('#arms input').click()`); await sleep(700);
let p2 = await side();
ok("phone: the panel is a bottom sheet with a count and a disabled Reset until a filter changes", p1.role === "dialog" && Math.abs(p1.bottom - p1.h) < 2 && /^\d+ of \d+ states/.test(p1.count) && p1.reset);
ok("phone: one changed filter shows a badge of 1 with an accessible name, enables Reset and updates the count", p2.badge === "1" && p2.name === "Filters, 1 active" && !p2.reset && p2.count !== p1.count);
await b.eval(`document.querySelector('#side-reset').click()`); await sleep(700);
let p3 = await side();
ok("phone: Reset restores every filter and clears the badge", p3.badge === "" && p3.reset && p3.name === "Filters" && p3.count === p1.count);
await b.eval(`document.querySelector('#side-done').click()`); await sleep(500);
ok("phone: Done closes the sheet and returns focus to Filters", (await side()).focus === "filters-btn");
await b.emulate(1440, 900); await clearPref();

// review round 10: focus is never dropped, menus close behind a sheet, the About line is right
await b.emulate(768, 1024, true); await b.goto(B + "index.html", 3000);
await b.eval(`document.querySelector('.disease>button').click()`); await sleep(200);
await b.eval(`document.querySelector('#filters-btn').click()`); await sleep(500);
ok("opening a sheet closes the disease menu and stacks the sheet over the dimmed header", await b.eval(`!document.querySelector('.disease .menu.open')&&+getComputedStyle(document.querySelector('#side')).zIndex>+getComputedStyle(document.querySelector('#side-scrim')).zIndex&&+getComputedStyle(document.querySelector('#side-scrim')).zIndex>+getComputedStyle(document.querySelector('[data-km-header]')).zIndex`));
await b.eval(`document.querySelector('#status [data-s]').click()`); await sleep(500);
await b.eval(`const r=document.querySelector('#side-reset');r.focus();r.click()`); await sleep(500);
ok("Reset keeps keyboard focus inside the sheet", await b.eval(`document.activeElement.id==='side-reset'`));
await b.emulate(1440, 900); await b.goto(B + "index.html", 3000);
await b.eval(`document.querySelector('[data-view=list]').click()`); await sleep(500);
await b.eval(`const o=document.querySelector('[data-only-arm]');o.focus();o.click()`); await sleep(600);
ok("Show only this arm on the map moves focus to the Map button", await b.eval(`document.activeElement.id==='v-map'`));
await b.goto(B + "index.html", 3000); await clearPref();
await b.eval(`document.querySelector('#arms-all').focus()`);
await b.emulate(768, 1024, true); await sleep(600);
ok("docked to sheet while focus is inside the panel moves focus to Filters", await b.eval(`document.activeElement.id==='filters-btn'`));
await b.emulate(1440, 900); await b.goto(B + "about.html", 2000);
ok("About prints the disease codes once, without a doubled prefix", await b.eval(`/Disease codes: MONDO:0004975, ICD10 G30/.test(document.querySelector('#build-meta').textContent)&&!/MONDO MONDO/.test(document.body.innerText)`));
await b.emulate(390, 844, true); await b.goto(B + "index.html", 3000);
await b.eval(`document.querySelector('#filters-btn').click()`); await sleep(500);
ok("the sheet's count is filled the first time it opens", await b.eval(`/^\\d+ of \\d+ states/.test(document.querySelector('#side-count').textContent)`));
await b.emulate(1440, 900); await clearPref();

// the List view scrolls inside the window at every size, with every arm and with one
for (const [w, h, mobile] of [[1440, 900, false], [390, 844, true]]) {
  await b.emulate(w, h, mobile); await b.goto(B + "index.html", 2500);
  await b.eval(`document.querySelector('[data-view=list]').click()`); await sleep(600);
  await b.eval(`document.querySelector('#arm-all').click()`); await sleep(300);
  ok(`List view at ${w}px shows all 8 arms and scrolls inside the window`, await b.eval(`(()=>{const l=document.querySelector('#listview');if(document.querySelectorAll('.arm-sec').length!==8)return false;if(!(l.scrollHeight>l.clientHeight+200&&l.clientHeight<=innerHeight))return false;l.scrollTop=600;return l.scrollTop>=590})()`));
}
await b.emulate(1440, 900); await b.goto(B + "index.html", 2500);
await b.eval(`document.querySelector('[data-view=list]').click()`); await sleep(500);
await b.eval(`document.querySelector('[data-only-arm]').click()`); await sleep(400);
await b.eval(`document.querySelector('[data-view=list]').click()`); await sleep(500);
await b.eval(`const a=document.querySelector('#arm-all');if(a&&a.textContent==='Expand all')a.click()`); await sleep(300);
ok("List view with one arm still scrolls at 1440px and the Filters badge says why only one arm shows", await b.eval(`(()=>{const l=document.querySelector('#listview');l.scrollTop=300;return document.querySelectorAll('.arm-sec').length===1&&l.scrollTop>=290&&document.querySelector('#filters-n').textContent==='1'})()`));
await b.goto(B + "index.html", 2500);

// wires: geometry checked for EVERY wire, so a data change cannot reintroduce a misaligned or hidden arrowhead
await b.emulate(1440, 900); await b.goto(B + "index.html", 3000);
await b.eval(`document.querySelector('[data-view=map]').click()`); await sleep(700);
ok("the Map view is on before the wire geometry is measured", await viewIs("map"));
const wires = JSON.parse(await b.eval(`JSON.stringify((()=>{
  const LEAD=12,ARROW_H=7,out={n:0,bent:[],offNode:[],offPort:[],noArrow:[],ports:{}};
  const nodes={};document.querySelectorAll('.nd').forEach(g=>{const m=g.transform.baseVal[0].matrix,r=g.querySelector('.box');nodes[g.dataset.n]={x:m.e,y:m.f,w:+r.getAttribute('width'),h:+r.getAttribute('height')}});
  document.querySelectorAll('.edge').forEach(p=>{
    out.n++;const len=p.getTotalLength(),e=p.getPointAtLength(len),a=p.getPointAtLength(len-0.5),m=Math.hypot(e.x-a.x,e.y-a.y)||1,ux=(e.x-a.x)/m,uy=(e.y-a.y)/m;
    for(const back of [1,4,8,11]){const q=p.getPointAtLength(len-back);const off=Math.abs((q.x-e.x)*uy-(q.y-e.y)*ux);if(off>0.35){out.bent.push(p.dataset.from+'>'+p.dataset.to);break}}
    if(!p.getAttribute('marker-end')||!document.querySelector(p.getAttribute('marker-end').slice(4,-1)))out.noArrow.push(p.dataset.to);
    const t=nodes[p.dataset.to];if(!t){out.offNode.push('?');return}
    const side=Math.abs(e.x-t.x)<=Math.abs(e.x-(t.x+t.w))?'L':'R',edgeX=side==='L'?t.x:t.x+t.w;
    if(Math.abs(e.x-edgeX)>3.5)out.offNode.push(p.dataset.to);
    if(e.y<t.y+ARROW_H/2||e.y>t.y+t.h-ARROW_H/2)out.offPort.push(p.dataset.to);
    const k=p.dataset.to+side;(out.ports[k]=out.ports[k]||[]).push(e.y);
    const rx=document.querySelector('.nd[data-n="'+p.dataset.to+'"] .rx');if(rx){const c=p.getScreenCTM(),pt=p.ownerSVGElement.createSVGPoint();pt.x=e.x;pt.y=e.y;const q=pt.matrixTransform(c),k=c.a,r=rx.getBoundingClientRect(),h=ARROW_H/2*k,w=9*k,x0=side==='L'?q.x-w:q.x,x1=side==='L'?q.x:q.x+w;if(x1>r.left&&x0<r.right&&q.y+h>r.top&&q.y-h<r.bottom)out.offPort.push('rx:'+p.dataset.to)}
  });
  let overlap=0;for(const k in out.ports){const a=out.ports[k].sort((x,y)=>x-y);for(let i=1;i<a.length;i++)if(a[i]-a[i-1]<ARROW_H-0.01)overlap++}
  out.overlap=overlap;delete out.ports;return out})())`));
ok(`all ${wires.n} wires end in a straight run, so each arrowhead sits on its wire's axis`, wires.n > 150 && wires.bent.length === 0, wires.bent.slice(0, 5).join(" "));
ok("every wire has an arrowhead marker that exists", wires.noArrow.length === 0);
ok("every arrowhead tip lands on its node's edge, inside the node's height", wires.offNode.length === 0 && wires.offPort.length === 0, JSON.stringify([wires.offNode.slice(0, 3), wires.offPort.slice(0, 3)]));
ok("no two arrowheads on the same node side overlap", wires.overlap === 0, String(wires.overlap));

// applied filters, empty states and the List accordion
const bar = () => b.eval(`JSON.stringify((()=>{const f=document.querySelector('#fbar'),c=[...f.querySelectorAll('.fchip')];return {hidden:f.hidden,chips:c.map(x=>x.textContent.trim()),labels:c.map(x=>x.getAttribute('aria-label')),focus:document.activeElement.className||document.activeElement.id,badge:document.querySelector('#filters-n').hidden?'':document.querySelector('#filters-n').textContent,armsOn:[...document.querySelectorAll('#arms input')].filter(i=>i.checked).length,count:document.querySelector('#vis-count').textContent,h:f.getBoundingClientRect().height,sw:f.scrollWidth,cw:f.clientWidth,ox:getComputedStyle(f).overflowX,emptyMap:!document.querySelector('#map-empty').hidden}})())`).then(JSON.parse);
await b.emulate(1440, 900); await b.eval(`try{localStorage.clear()}catch{}`); await b.goto(B + "index.html", 3000);
let f0 = await bar();
await b.eval(`document.querySelectorAll('#arms input')[0].click()`); await b.eval(`document.querySelector('#status [data-s]').click()`); await sleep(500);
let f1 = await bar();
ok("the filter bar appears only while a filter is on, with one chip per active group", f0.hidden && !f1.hidden && f1.chips.length === 2 && /^Arms:/.test(f1.chips[0]) && /^Status:/.test(f1.chips[1]) && f1.labels.every((l) => /^Remove filter /.test(l)) && f1.badge === "2", JSON.stringify(f1));
await b.eval(`document.querySelector('.fchip').click()`); await sleep(500);
let f2 = await bar();
ok("removing a chip resets its group, says so, and moves focus to the next chip", f2.chips.length === 1 && /^Status:/.test(f2.chips[0]) && f2.armsOn === 8 && /filter removed/.test(f2.count) && /fchip/.test(f2.focus) && f2.badge === "1", JSON.stringify(f2));
await b.eval(`document.querySelector('.fchip').click()`); await sleep(500);
let f3 = await bar();
ok("removing the last chip hides the bar and returns focus to the Filters button", f3.hidden && f3.badge === "" && f3.focus === "btn sm filters-btn", JSON.stringify(f3));
await b.eval(`document.querySelectorAll('#arms input')[0].click();document.querySelector('#status [data-s]').click()`); await sleep(400);
await b.eval(`document.querySelector('#fclear').click()`); await sleep(500);
let f4 = await bar();
ok("Clear all resets every filter and returns focus to the Filters button", f4.hidden && f4.armsOn === 8 && f4.focus === "btn sm filters-btn" && /All filters cleared/.test(f4.count), JSON.stringify(f4));
// empty states
await b.eval(`document.querySelectorAll('#arms input').forEach(i=>i.click())`); await sleep(500);
let e1 = await bar();
await b.eval(`document.querySelector('#map-empty-clear').click()`); await sleep(500);
let e2 = await bar();
ok("with nothing left to show the map says so and Clear filters restores everything", e1.emptyMap && !e2.emptyMap && e2.hidden && e2.armsOn === 8);
await b.eval(`document.querySelector('[data-view=list]').click()`); await sleep(400);
await b.eval(`document.querySelectorAll('#arms input').forEach(i=>i.click())`); await sleep(500);
ok("the List view empty state has a Clear filters button that works", await b.eval(`!!document.querySelector('#empty-clear')`));
await b.eval(`document.querySelector('#empty-clear').click()`); await sleep(500);
ok("Clear filters in the List view removes the empty state and lists steps", await b.eval(`!document.querySelector('#empty-clear')&&document.querySelectorAll('#listview .lrow').length>0`));
ok("Clear filters in the List view restores the arms and focus", await b.eval(`document.querySelectorAll('.arm-sec').length===8&&document.activeElement.id==='filters-btn'`));
// a reset that happens by itself is announced
await b.eval(`[...document.querySelectorAll('#arms [data-only]')].pop().click()`); await sleep(400);
await b.eval(`document.querySelector('[data-view=map]').click()`); await sleep(300);
await b.eval(`location.hash='#trace='+document.querySelector('.nd[aria-hidden="true"]').dataset.n`); await sleep(900);
ok("a link that clears the filters says that the filters were cleared", /Filters cleared/.test((await bar()).count));
// accordion
await b.goto(B + "index.html", 2500); await b.eval(`document.querySelector('[data-view=list]').click()`); await sleep(600);
const acc = () => b.eval(`JSON.stringify((()=>{const s=[...document.querySelectorAll('.arm-sec')];const b0=s[0].querySelector('.arm-btn'),p0=s[0].querySelector('.arm-panel');return {n:s.length,closed:s.filter(x=>x.querySelector('.arm-btn').getAttribute('aria-expanded')==='false').length,until:s.every(x=>x.querySelector('.arm-panel').getAttribute('hidden')==='until-found'),nameLen:b0.textContent.length,metaInside:b0.contains(s[0].querySelector('.meta')),rowsShown:p0.getBoundingClientRect().height>50,open0:b0.getAttribute('aria-expanded'),panelHidden:p0.hasAttribute('hidden'),focus:document.activeElement.id,all:document.querySelector('#arm-all').textContent,h:document.querySelector('#listview').scrollHeight,sw:document.querySelector('.hint').textContent}})())`).then(JSON.parse);
let a0 = await acc();
ok("every arm starts collapsed, the page is short, and a collapsed panel can still be found by the browser", a0.n === 8 && a0.closed === 8 && a0.until && a0.h < 2400 && !a0.rowsShown && a0.sw === "Show steps", JSON.stringify(a0));
ok("the arm button holds only the name, count and hint, not the summary", a0.nameLen < 80 && !a0.metaInside, String(a0.nameLen));
await b.eval(`document.querySelector('.arm-sec .meta').click()`); await sleep(300);
let a1 = await acc();
ok("clicking anywhere on the arm header opens it, keeps focus on the button and shows its steps", a1.open0 === "true" && !a1.panelHidden && a1.rowsShown && a1.focus === "ab-" + (await b.eval(`document.querySelector('.arm-sec').dataset.arm`)));
await b.eval(`document.querySelector('.arm-sec .arm-btn').click()`); await sleep(300);
ok("clicking the button again closes it", (await acc()).open0 === "false");
await b.eval(`document.querySelector('.arm-sec .arm-panel').dispatchEvent(new Event('beforematch'))`); await sleep(300);
ok("browser find opens a collapsed arm (beforematch)", (await acc()).open0 === "true");
await b.eval(`document.querySelector('#arm-all').click()`); await sleep(300);
let a2 = await acc();
await b.eval(`document.querySelector('#arm-all').click()`); await sleep(300);
let a3 = await acc();
ok("Expand all and Collapse all work and the button label follows the state", a2.closed === 0 && a2.all === "Collapse all" && a3.closed === 8 && a3.all === "Expand all");
await b.eval(`document.querySelector('.arm-sec .arm-btn').click()`); await sleep(200);
await b.eval(`document.querySelector('#status [data-s]').click()`); await sleep(500);
ok("an open arm stays open when a filter changes", (await acc()).open0 === "true");
await b.eval(`document.querySelector('#fclear').click()`); await sleep(400);
await b.eval(`document.querySelectorAll('#arms [data-only]')[2].click()`); await sleep(500);
ok("a single arm left by the filters starts open", await b.eval(`(()=>{const s=document.querySelectorAll('.arm-sec');return s.length===1&&s[0].classList.contains('open')})()`));
await b.emulate(390, 844, true); await b.goto(B + "index.html", 2500);
await b.eval(`document.querySelectorAll('#arms input')[0].click();document.querySelector('#status [data-s]').click();document.getElementById('opt-out').click()`); await sleep(500);
let ph = await bar();
ok("on a phone the filter bar is one row that scrolls sideways instead of wrapping", !ph.hidden && ph.h < 64 && ph.chips.length >= 3 && ph.sw > ph.cw && /^(auto|scroll)$/.test(ph.ox), JSON.stringify({ chips: ph.chips.length, h: ph.h, sw: ph.sw, cw: ph.cw, ox: ph.ox }));
await b.emulate(1440, 900); await b.eval(`try{localStorage.clear()}catch{}`);

await b.close();
const failed = results.filter((r) => r[0] === "FAIL").length;
console.log(failed, "failed of", results.length);
process.exit(failed ? 1 : 0);
