// Regression checks, one fresh page load each. Run: KM_URL=http://127.0.0.1:8791/ node tests/km/browser/regress.mjs [--only "<check name>"]
// Exit 0 all pass, 1 any FAIL, 2 any ERROR (or --only matched nothing).
import { launch } from "./cdp.mjs";

const KM_URL = process.env.KM_URL || "http://127.0.0.1:8791/";
class CheckFailure extends Error {}
const fail = (reason) => { throw new CheckFailure(reason); };
const cases = [];
const check = (name, fn, page = "explore.html", ready = `document.querySelectorAll('#tbl tbody tr').length>0`, init = null) => cases.push({ name, fn, page, ready, init });
const READY_TIMEOUT_MS = 20000; // a loaded machine can take longer than 8 s to draw the map
const only = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1] : null;

check("drawer scroll lock released after moving inside the drawer", async (b) => {
  const heading = () => b.eval(`document.querySelector('.drawer.on #dr-title')?.textContent ?? null`);
  const overflow = () => b.eval(`document.body.style.overflow`);
  await b.eval(`document.querySelector('#tbl tbody tr').click()`);
  await b.waitFor(`document.querySelector('.drawer').classList.contains('on')`);
  if ((await overflow()) !== "hidden") fail("overflow not hidden with the drawer open");
  const h1 = await heading();
  await b.eval(`document.querySelector('.drawer.on [data-node]').click()`);
  await b.waitFor(`document.querySelector('.drawer.on #dr-title')?.textContent !== ${JSON.stringify(h1)}`);
  const h2 = await heading();
  if ((await overflow()) !== "hidden") fail("overflow not hidden after moving to a node");
  await b.eval(`document.querySelector('.drawer.on [data-step]').click()`);
  await b.waitFor(`document.querySelector('.drawer.on #dr-title')?.textContent !== ${JSON.stringify(h2)}`);
  await b.key("Escape", "Escape", 27);
  await b.waitFor(`!document.querySelector('.drawer').classList.contains('on')`);
  const o = await overflow();
  if (o !== "") fail(`overflow is "${o}" after the drawer closed, expected ""`);
});

const MAP_READY = `document.querySelectorAll('.nd').length>0`;
const FOCUSABLES = `[...document.querySelectorAll('.drawer.on a[href],.drawer.on button:not([disabled]),.drawer.on [tabindex]:not([tabindex="-1"])')]`;
const openDrawerFromRow = async (b) => {
  await b.eval(`document.querySelector('#tbl tbody tr').click()`);
  await b.waitFor(`document.querySelector('.drawer')?.classList.contains('on')`);
};

check("Shift+Tab on the first drawer control wraps to the last", async (b) => {
  await openDrawerFromRow(b);
  const n = await b.eval(`(()=>{const f=${FOCUSABLES};f[0]?.focus();return f.length})()`);
  if (!(n > 1)) fail(`drawer has ${n} focusable controls, need at least 2`);
  await b.key("Tab", "Tab", 9, 8);
  const where = await b.eval(`(()=>{const f=${FOCUSABLES};return document.activeElement===f[f.length-1]?"last":document.querySelector('.drawer').contains(document.activeElement)?"inside":"outside"})()`);
  if (where !== "last") fail(`Shift+Tab from the first control left focus ${where === "inside" ? "on a middle control" : "outside the drawer"}, expected the last control`);
});

check("closing the drawer with Escape returns focus to the row that opened it", async (b) => {
  await b.eval(`(()=>{const r=document.querySelector('#tbl tbody tr');r.id='opener-probe';r.focus()})()`);
  await b.key("Enter", "Enter", 13);
  await b.waitFor(`document.querySelector('.drawer')?.classList.contains('on')`);
  await b.key("Escape", "Escape", 27);
  await b.waitFor(`!document.querySelector('.drawer').classList.contains('on')`);
  const id = await b.eval(`document.activeElement?.id || document.activeElement?.tagName`);
  if (id !== "opener-probe") fail(`focus is on ${id} after Escape, expected the row that opened the drawer`);
}, "explore.html");

check("filter panel CSS mode matches the JS dock query at the 901 x 501 px edges", async (b) => {
  // JS mode: map.js sets aria-modal on #side only when it is not docked. CSS mode: the panel is fixed only as a sheet.
  const modes = () => b.eval(`(()=>{const s=document.getElementById('side');return {js:s.getAttribute('aria-modal')==='true'?'sheet':'dock',css:getComputedStyle(s).position==='fixed'?'sheet':'dock'}})()`);
  const seen = [];
  for (const [w, h] of [[900, 700], [901, 700], [1000, 700], [1000, 500], [1000, 501]]) {
    await b.emulate(w, h);
    await b.waitFor(`innerWidth===${w}&&innerHeight===${h}`);
    await b.eval(`new Promise((r)=>requestAnimationFrame(()=>requestAnimationFrame(r)))`); // let media-query listeners run
    const m = await modes();
    seen.push(`${w}x${h} js=${m.js} css=${m.css}`);
    if (m.js !== m.css) fail(`CSS and JS disagree: ${seen.join("; ")}`);
  }
}, "index.html", `document.querySelectorAll('.nd').length>0`);

check("the HTML escaper turns citation markup into text", async (b) => {
  const out = await b.eval(`import(new URL('assets/js/core.js', location.href).href).then(m=>{const raw='<b>x</b> & "q" \\'s';const e=m.esc(raw);const d=document.createElement('div');d.innerHTML=e;return {e,tag:!!d.querySelector('b'),text:d.textContent===raw}})`);
  if (/[<"']/.test(out.e) || !out.e.includes("&amp;") || out.tag || !out.text) fail(`escaper output ${JSON.stringify(out)}`);
});

check("Escape closes the filter sheet and returns focus to the Filters button", async (b) => {
  await b.emulate(800, 700);
  await b.waitFor(`matchMedia('(max-width:900px)').matches`);
  await b.eval(`document.getElementById('filters-btn').click()`);
  await b.waitFor(`document.getElementById('side').classList.contains('open')`);
  await b.key("Escape", "Escape", 27);
  await b.waitFor(`!document.getElementById('side').classList.contains('open')`);
  const id = await b.eval(`document.activeElement?.id`);
  if (id !== "filters-btn") fail(`focus is on "${id}" after Escape, expected the Filters button`);
}, "index.html", MAP_READY);

check("the / key moves focus to the state search box", async (b) => {
  await b.eval(`document.activeElement?.blur()`);
  await b.key("/", "Slash", 191);
  await b.waitFor(`document.activeElement?.id==='q'`);
}, "index.html", MAP_READY);

check("list view accordion buttons are keyboard focusable", async (b) => {
  await b.eval(`document.getElementById('v-list').click()`);
  await b.waitFor(`document.querySelectorAll('.arm-btn').length>0`);
  const r = await b.eval(`(()=>{const x=document.querySelector('.arm-btn');x.focus();return {tabIndex:x.tabIndex,disabled:x.disabled,focused:document.activeElement===x,tag:document.activeElement?.tagName,before:x.getAttribute('aria-expanded')}})()`);
  if (r.tabIndex < 0 || r.disabled || !r.focused || r.tag !== "BUTTON") fail(`accordion button not keyboard focusable: ${JSON.stringify(r)}`);
  await b.key("Enter", "Enter", 13);
  await b.waitFor(`document.querySelector('.arm-btn').getAttribute('aria-expanded')!==${JSON.stringify(r.before)}`);
}, "index.html", MAP_READY);

// A deep dive is a report in an iframe inside the drawer. Opened from the map's panel, from a focused opener.
const openDeepDive = async (b) => {
  await b.eval(`(()=>{const o=document.querySelector('#deeps [data-deep]');o.id='deep-opener';o.focus();o.click()})()`);
  await b.waitFor(`document.querySelector('.drawer.on iframe')?.contentDocument?.documentElement?.dataset.theme`); // set by the drawer's onload handler
};
const focusIs = (b) => b.eval(`(()=>{const a=document.activeElement;return a.tagName==='IFRAME'?'the report':a.matches('.drawer [data-close]')?'Close':a.matches('.drawer [data-back]')?'Back':a.closest('.drawer.on')?'another drawer control':'outside the drawer'})()`);

check("Tab and Shift+Tab reach the embedded deep-dive report from the drawer controls", async (b) => {
  await openDeepDive(b);
  await b.eval(`document.querySelector('.drawer.on .dd-act button').focus()`);
  await b.key("Tab", "Tab", 9);
  let at = await focusIs(b);
  if (at !== "the report") fail(`Tab from "Evidence for this step" put focus on ${at}, expected the report`);
  await b.eval(`document.querySelector('.drawer.on [data-close]').focus()`);
  await b.key("Tab", "Tab", 9, 8);
  at = await focusIs(b);
  if (at !== "the report") fail(`Shift+Tab from Close put focus on ${at}, expected the report`);
}, "index.html", MAP_READY);

// Tab through the whole report: focus must never leave the drawer and must come back to the drawer's first control
const tabOutOfReport = async (b, first) => {
  await b.eval(`document.querySelector('.drawer.on iframe').focus()`);
  let at;
  for (let i = 0; i < 300; i++) {
    await b.key("Tab", "Tab", 9);
    at = await focusIs(b);
    if (at === "outside the drawer") fail(`Tab ${i + 1} inside the report moved focus outside the drawer`);
    if (at !== "the report" && at !== "another drawer control") break;
  }
  if (at !== first) fail(`leaving the report put focus on ${at}, expected ${first}`);
};
check("Tab inside the deep-dive report stays in the drawer and comes back to Close", async (b) => {
  await openDeepDive(b);
  await tabOutOfReport(b, "Close");
}, "index.html", MAP_READY);

check("Tab out of the deep-dive report lands on Back when the drawer has a Back button", async (b) => {
  await b.eval(`location.hash='#step=ap_edg5'`);
  await b.waitFor(`document.querySelector('.drawer.on [data-deep]')`);
  await b.eval(`document.querySelector('.drawer.on [data-deep]').click()`);
  await b.waitFor(`document.querySelector('.drawer.on iframe')?.contentDocument?.documentElement?.dataset.theme`);
  await tabOutOfReport(b, "Back");
}, "index.html", MAP_READY);

check("Escape pressed inside the deep-dive report closes the drawer and returns focus to its opener", async (b) => {
  await openDeepDive(b);
  const focused = await b.eval(`(()=>{const f=document.querySelector('.drawer.on iframe');f.contentWindow.focus();return f.contentDocument.hasFocus()})()`);
  if (!focused) fail("could not put focus inside the report");
  await b.key("Escape", "Escape", 27);
  await b.waitFor(`!document.querySelector('.drawer').classList.contains('on')`);
  const id = await b.eval(`document.activeElement?.id`);
  if (id !== "deep-opener") fail(`focus is on "${id}" after Escape, expected the deep dive opener`);
}, "index.html", MAP_READY);

check("an old bare #<id> link opens that node or step, and an unknown hash opens nothing", async (b) => {
  const title = () => b.eval(`document.querySelector('.drawer.on #dr-title')?.textContent.replace(/\\s+/g,' ').trim() ?? null`);
  const want = await b.eval(`fetch('kg.json').then((r)=>r.json()).then((k)=>{const l=(id)=>k.nodes.find((n)=>n.id===id).label;const e=k.edges.find((x)=>x.id==='g_e2');return {node:l('h_tau'),from:l(e.source),to:l(e.target)}})`);
  await b.waitFor(`!!document.querySelector('.drawer.on')`, 1500).catch(() => fail("#h_tau opened no drawer"));
  const node = await title();
  if (node !== want.node) fail(`#h_tau opened "${node}", expected "${want.node}"`);
  await b.eval(`location.hash='#g_e2'`);
  await b.waitFor(`document.querySelector('.drawer.on #dr-title')?.textContent!==${JSON.stringify(want.node)}`);
  const step = await b.eval(`({title:document.querySelector('.drawer.on #dr-title').textContent.replace(/\\s+/g,' ').trim(),eyebrow:document.querySelector('.drawer.on .eyebrow').textContent})`);
  if (!/Causal step/.test(step.eyebrow)) fail(`#g_e2 eyebrow is "${step.eyebrow}", expected a causal step`);
  if (!step.title.startsWith(want.from) || !step.title.endsWith(want.to) || !step.eyebrow.includes("g_e2")) fail(`#g_e2 opened "${step.title}" (${step.eyebrow}), expected ${want.from} to ${want.to}`);
  await b.key("Escape", "Escape", 27);
  await b.waitFor(`!document.querySelector('.drawer').classList.contains('on')`);
  await b.eval(`location.hash='#no_such_id'`);
  await b.eval(`new Promise((r)=>setTimeout(r,300))`);
  if ((await title()) !== null) fail("an unknown hash opened a drawer");
}, "index.html#h_tau", MAP_READY);

check("the theme toggle still updates label, theme and the themechange event when localStorage throws", async (b) => {
  await b.eval(`window.__themechange=0;document.addEventListener('themechange',()=>window.__themechange++)`);
  const state = () => b.eval(`({theme:document.documentElement.dataset.theme,label:document.querySelector('[data-theme-toggle]').getAttribute('aria-label'),events:window.__themechange})`);
  const before = await state();
  await b.eval(`document.querySelector('[data-theme-toggle]').click()`);
  const after = await state();
  const want = after.theme === "dark" ? "Switch to light theme" : "Switch to dark theme";
  if (after.theme === before.theme) fail("the theme did not change");
  if (after.label !== want) fail(`aria-label is "${after.label}" after the toggle, expected "${want}"`);
  if (after.events !== 1) fail(`themechange fired ${after.events} times, expected 1`);
}, "index.html", MAP_READY, `Object.defineProperty(window,'localStorage',{get(){throw new DOMException('blocked','SecurityError')}})`);

check("the Quotes table shows a dash, not the word null, for a quote without a year", async (b) => {
  const cell = await b.eval(`[...document.querySelectorAll('#tbl tbody tr')].map((r)=>{const c=r.querySelector('td:nth-child(6)');return {dash:c.querySelector('[aria-hidden]')?.textContent,alt:c.querySelector('.sr-only')?.textContent,text:c.textContent}})`);
  if (cell.length !== 1 || cell[0].dash !== "-" || cell[0].alt !== "no year") fail(`year cell of the year-less quote: ${JSON.stringify(cell)}, expected a dash with the hidden text "no year"`);
}, "explore.html?tab=papers&q=zzyear", `document.querySelectorAll('#tbl tbody tr').length>0`,
`const f=window.fetch;window.fetch=async(u,o)=>{const r=await f(u,o);if(!String(u).endsWith('kg.json'))return r;const k=await r.json();k.evidence[0].year='Research';k.evidence[0].cite='Zzyear none';return new Response(JSON.stringify(k))}`);

check("arm filter rows and the Show all and Any buttons are 44 px touch targets, with the name centred on its swatch", async (b) => {
  await b.emulate(390, 844, true);
  await b.send("Emulation.setTouchEmulationEnabled", { enabled: true });
  await b.waitFor(`matchMedia('(pointer:coarse)').matches`);
  await b.eval(`document.getElementById('filters-btn').click()`);
  const m = await b.eval(`(()=>{
    const rows=[...document.querySelectorAll('.arm-row')];
    const text=(el)=>{const r=document.createRange();r.selectNodeContents(el);const x=r.getBoundingClientRect();return x.top+x.height/2};
    const mid=(el)=>{const x=el.getBoundingClientRect();return x.top+x.height/2};
    return {rows:rows.length,
      names:rows.map((r)=>r.querySelector('.sw+*').getBoundingClientRect().height),
      offset:rows.map((r)=>Math.abs(text(r.querySelector('.sw+*'))-mid(r.querySelector('.sw')))),
      buttons:['arms-all','types-all'].map((id)=>document.getElementById(id)?.getBoundingClientRect().height)}})()`);
  if (!m.rows) fail("no arm rows found");
  if (!m.names.every((h) => h >= 44)) fail(`arm name heights ${JSON.stringify(m.names)}, expected at least 44 each`);
  if (!m.offset.every((d) => d <= 1)) fail(`arm name text is off its swatch centre by ${JSON.stringify(m.offset)} px`);
  if (!m.buttons.every((h) => h >= 44)) fail(`Show all and Any buttons are ${JSON.stringify(m.buttons)} px high, expected at least 44`);
}, "index.html", MAP_READY);

check("the landing note opens the interactive gene map", async (b) => {
  const note = await b.eval(`document.querySelector('#deeps .deep').textContent`);
  for (const term of ['BIN1', 'CD33', 'tau']) if (!note.includes(term)) fail(`landing note omits ${term}`);
  if (note.includes('One step in depth')) fail('landing note describes the whole report as one step');
  await openDeepDive(b);
  const gene = await b.eval(`(()=>{const d=document.querySelector('.drawer.on iframe').contentDocument;const g=d.querySelector('.gaG[data-g="CD33"]');g?.dispatchEvent(new MouseEvent('click',{bubbles:true}));return d.querySelector('#h1')?.textContent})()`);
  if (!gene?.includes('CD33')) fail(`gene selection did not display CD33: ${gene}`);
}, "index.html", MAP_READY);

check("the embedded theme control names the next mode after the viewer theme changes", async (b) => {
  await openDeepDive(b);
  await b.eval(`document.querySelector('[data-theme-toggle]').click()`);
  const state = await b.eval(`(()=>{const d=document.querySelector('.drawer.on iframe').contentDocument;return [d.documentElement.dataset.theme,d.querySelector('#theme')?.getAttribute('aria-label')]})()`);
  const next = state[0] === 'dark' ? 'light' : 'dark';
  if (state[1] !== `Switch to ${next} mode`) fail(`embedded control: ${state.join(', ')}`);
}, "index.html", MAP_READY);

const selected = cases.filter((c) => !only || c.name === only);
if (!selected.length) { console.error(`no check matches --only ${JSON.stringify(only)}`); process.exit(2); }
let failed = 0, errored = 0, b;
try {
  b = await launch();
  for (const c of selected) {
    let initId;
    try {
      await b.emulate(1440, 900);
      await b.goto("about:blank", 50); // a link that differs only by hash would not reload the page
      if (c.init) initId = (await b.send("Page.addScriptToEvaluateOnNewDocument", { source: c.init })).result.identifier;
      await b.goto(KM_URL + c.page, 600);
      await b.waitFor(c.ready, READY_TIMEOUT_MS).catch((e) => { throw new Error(`page not ready: ${e.message}`); });
      await c.fn(b);
      console.log(`PASS ${c.name}`);
    } catch (e) {
      if (e instanceof CheckFailure || e.message.startsWith("timeout: ")) { failed++; console.log(`FAIL ${c.name}: ${e.message}`); }
      else { errored++; console.log(`ERROR ${c.name}: ${e.message}`); }
    }
    if (initId) await b.send("Page.removeScriptToEvaluateOnNewDocument", { identifier: initId });
  }
} catch (e) {
  errored++; console.log(`ERROR launch: ${e.message}`);
} finally { await b?.close(); }
process.exit(failed ? 1 : errored ? 2 : 0);
