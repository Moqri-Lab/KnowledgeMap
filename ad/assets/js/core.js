// Shared page chrome: header, footer, theme, and the evidence drawer. createUI(model) returns the helpers a page needs.
import { reach as reachFrom } from "./model.js";

const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ESC[c]);

const REPO = "https://github.com/Moqri-Lab/KnowledgeMap";
const PUBMED = "https://pubmed.ncbi.nlm.nih.gov/";
const THEME_KEY = "km-theme";

export const I = {
  x: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>',
  ext: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
  check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"/></svg>',
  back: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="m15 6-6 6 6 6"/></svg>',
  arr: '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5m0 0-6 6m6-6 6 6"/></svg>',
  chevL: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="m15 6-6 6 6 6"/></svg>',
  chevR: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="m9 6 6 6-6 6"/></svg>',
  search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
  map: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="4" width="6" height="5" rx="1.5"/><rect x="15" y="4" width="6" height="5" rx="1.5"/><rect x="9" y="15" width="6" height="5" rx="1.5"/><path d="M9 6.5h6M6 9v3.5a2.5 2.5 0 0 0 2.5 2.5H9M18 9v3.5a2.5 2.5 0 0 1-2.5 2.5H15"/></svg>',
  to: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15m-5-5 5 5-5 5"/></svg>',
  inh: '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 12h13M18 6v12"/></svg>',
  dash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M7 12h10"/></svg>',
  list: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/></svg>',
};

const KIND_LABEL = { g: "Genetic cause", n: "Non-genetic cause", p: "Modifier variant (protective)", s: "Biological state" };
const NAV = [["map", "index.html", "Map"], ["explore", "explore.html", "Evidence"], ["gaps", "gaps.html", "Gaps"], ["about", "about.html", "About"]];

let scrollLocks = 0; // overlays share one lock, so closing one does not release the page under another
export function lockScroll() { if (scrollLocks++ === 0) document.body.style.overflow = "hidden"; }
export function unlockScroll() { if (scrollLocks > 0 && --scrollLocks === 0) document.body.style.overflow = ""; }

export function readTheme(storage = localStorage) {
  try { return storage.getItem(THEME_KEY); } catch { return null; }
}
export function saveTheme(value) {
  try { localStorage.setItem(THEME_KEY, value); } catch { /* private mode: the theme just is not remembered */ }
}

export function createUI(KM) {
  const root = document.documentElement;
  const armColor = (a) => `var(--a-${a || "core"})`;
  const armName = (a) => (a ? KM.armById[a].name : "Shared");
  const armTag = (a) => `<span class="arm-tag" style="--c:${armColor(a)}"><i></i>${esc(armName(a))}</span>`;
  const statusBadge = (s) => `<span class="badge ${KM.STATUS[s].cls}">${KM.STATUS[s].label}</span>`;
  const N = (id) => KM.byId[id];
  const reach = (id, dir) => reachFrom(KM, id, dir);
  const reachCausal = (id, dir) => reachFrom(KM, id, dir, (e) => !e.defines); // the numbers shown leave out the defining link
  const issueUrl = (title) => `${REPO}/issues/new?template=report-issue.yml&title=${encodeURIComponent(title)}`;

  /* header and footer */
  const page = document.body.dataset.page;
  const h = document.querySelector("[data-km-header]");
  if (h) {
    h.className = "site-header" + (h.dataset.full !== undefined ? " full" : "");
    h.innerHTML = `<div class="wrap">
    <a class="brand" href="index.html" aria-label="KnowledgeMap home">
      <svg class="brand-mark" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="var(--ink)"/><circle cx="9" cy="10" r="3" fill="var(--a-am)"/><circle cx="9" cy="22" r="3" fill="var(--a-mg)"/><circle cx="23" cy="16" r="4" fill="var(--bg)"/><path d="M12 10.5 19.5 15M12 21.5 19.5 17" stroke="var(--bg)" stroke-width="1.6" stroke-linecap="round"/></svg>
      <b>KnowledgeMap</b></a>
    <div class="disease"><button aria-haspopup="true" aria-expanded="false" aria-controls="disease-menu">Alzheimer disease <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="m6 9 6 6 6-6"/></svg></button>
      <div class="menu" id="disease-menu">
        <a href="index.html" aria-current="true"><strong>Alzheimer disease</strong><small>${esc(KM.version)} · ${KM.stats.arms} arms, ${KM.stats.states} states</small></a>
        <a href="${REPO}"><strong>Solved genetic diseases</strong><small>Earlier prototype in the repository</small></a>
      </div></div>
    <nav class="nav" id="site-nav" aria-label="Main">${NAV.map(([k, href, l]) => `<a href="${href}" ${k === page ? 'aria-current="page"' : ""}>${l}</a>`).join("")}</nav>
    <button class="icon-btn menu-btn" data-menu aria-controls="site-nav" aria-expanded="false" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    <a class="icon-btn gh-btn" href="${REPO}" aria-label="GitHub repository"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.45-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.9 1.52 2.34 1.08 2.91.83.09-.65.35-1.09.63-1.34-2.22-.25-4.55-1.11-4.55-4.94 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.64 0 0 .84-.27 2.75 1.02a9.6 9.6 0 0 1 5 0c1.91-1.3 2.75-1.02 2.75-1.02.55 1.37.2 2.39.1 2.64.64.7 1.03 1.59 1.03 2.68 0 3.84-2.34 4.68-4.57 4.93.36.31.68.92.68 1.85v2.74c0 .27.18.58.69.48A10 10 0 0 0 12 2z"/></svg></a>
    <button class="icon-btn theme-btn" data-theme-toggle><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg></button>
  </div>`;
    const dBtn = h.querySelector(".disease>button"), dMenu = h.querySelector(".disease .menu");
    const setMenu = (open) => { dMenu.classList.toggle("open", open); dBtn.setAttribute("aria-expanded", String(open)); };
    dBtn.onclick = (e) => { e.stopPropagation(); setMenu(!dMenu.classList.contains("open")); };
    document.addEventListener("click", (e) => { if (!dMenu.contains(e.target)) setMenu(false); });
    const mb = h.querySelector("[data-menu]"), nv = h.querySelector("#site-nav");
    const setNav = (open) => { nv.classList.toggle("open", open); mb.setAttribute("aria-expanded", String(open)); };
    mb.onclick = () => { const o = !nv.classList.contains("open"); setNav(o); if (o) nv.querySelector("a").focus(); };
    h.addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      if (nv.classList.contains("open")) { setNav(false); mb.focus(); }
      if (dMenu.classList.contains("open")) { setMenu(false); dBtn.focus(); }
    });
    h.addEventListener("focusout", (e) => { if (nv.classList.contains("open") && !nv.contains(e.relatedTarget) && e.relatedTarget !== mb) setNav(false); });
    document.addEventListener("km-close-menus", () => { setMenu(false); setNav(false); });
    const tb = h.querySelector("[data-theme-toggle]");
    const sync = () => tb.setAttribute("aria-label", root.dataset.theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    sync();
    tb.onclick = () => {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      saveTheme(root.dataset.theme);
      sync();
      document.dispatchEvent(new Event("themechange"));
    };
  }
  const f = document.querySelector("[data-km-footer]");
  if (f) {
    f.className = "site-footer";
    f.innerHTML = `<div class="wrap"><span>Moqri Lab · Brigham and Women's Hospital / Harvard Medical School. Quotes are short title or abstract excerpts cited to PubMed.</span><nav aria-label="Footer"><a href="about.html#cite">How to cite</a><a href="about.html#contribute">Report an error</a><a href="${REPO}">GitHub</a></nav></div>`;
  }

  /* evidence drawer, with history so a reader can walk from a state to a step and back */
  let drawer, scrim, stack = [], lastFocus;
  const focusables = () => [...drawer.querySelectorAll('a[href],button:not([disabled]),iframe,[tabindex]:not([tabindex="-1"])')];
  function ensure() {
    if (drawer) return;
    scrim = document.createElement("div"); scrim.className = "scrim"; document.body.append(scrim);
    drawer = document.createElement("aside"); drawer.className = "drawer";
    drawer.setAttribute("role", "dialog"); drawer.setAttribute("aria-modal", "true");
    drawer.setAttribute("aria-labelledby", "dr-title"); drawer.setAttribute("aria-hidden", "true"); drawer.inert = true;
    document.body.append(drawer);
    scrim.onclick = close;
    document.addEventListener("themechange", frameTheme);
    // keys pressed inside a deep-dive iframe never reach this document, so tabbing out of the report lands on the page behind it
    document.addEventListener("focusin", (e) => { if (drawer.classList.contains("on") && !drawer.contains(e.target)) drawer.querySelector("[data-close]").focus(); });
    document.addEventListener("keydown", (e) => {
      if (!drawer.classList.contains("on")) return;
      if (e.key === "Escape") close();
      if (e.key === "Tab") { // keep focus inside the open drawer
        const f = focusables();
        if (!f.length) return;
        const first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }
  function open(kind, id, push = true) {
    ensure();
    const subject = kind === "node" ? N(id) : kind === "quote" ? KM.quotes.find((q) => q.id === id) : KM.edges.find((e) => e.id === id);
    if (!subject || (kind === "deep" && !subject.deep)) return;
    const wasClosed = !drawer.classList.contains("on");
    if (wasClosed) { lastFocus = document.activeElement; stack = []; }
    if (push) stack.push([kind, id]);
    drawer.innerHTML = kind === "node" ? nodeHTML(subject) : kind === "quote" ? quoteDrawerHTML(subject) : kind === "deep" ? deepHTML(subject) : stepHTML(subject);
    drawer.classList.toggle("wide", kind === "deep");
    drawer.querySelectorAll("iframe").forEach((f) => (f.onload = () => { // Escape pressed inside the report closes the drawer; a cross-origin report has no contentDocument
      f.contentDocument?.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
      frameTheme();
    }));
    drawer.inert = false; drawer.classList.add("on"); scrim.classList.add("on"); drawer.setAttribute("aria-hidden", "false");
    if (wasClosed) lockScroll();
    drawer.querySelector(".dr-body").scrollTop = 0;
    drawer.querySelector("[data-close]").onclick = close;
    const b = drawer.querySelector("[data-back]");
    if (b) b.onclick = () => { stack.pop(); const p = stack[stack.length - 1]; open(p[0], p[1], false); };
    drawer.querySelectorAll("[data-node]").forEach((el) => (el.onclick = () => open("node", el.dataset.node)));
    drawer.querySelectorAll("[data-step]").forEach((el) => (el.onclick = () => open("step", el.dataset.step)));
    drawer.querySelectorAll("[data-deep]").forEach((el) => (el.onclick = () => open("deep", el.dataset.deep)));
    drawer.querySelectorAll("[data-copy]").forEach((el) => (el.onclick = () => {
      if (!navigator.clipboard) return toast("Copy is not available here");
      navigator.clipboard.writeText(el.dataset.copy).then(() => toast("Copied"), () => toast("Copy failed"));
    }));
    drawer.querySelector("[data-close]").focus();
    document.dispatchEvent(new CustomEvent("km:open", { detail: { kind, id } }));
  }
  // a deep-dive report is a page of its own in an iframe; it reads data-theme like these pages do, so it follows the toggle
  function frameTheme() {
    drawer.querySelectorAll("iframe").forEach((f) => { const d = f.contentDocument; if (d?.documentElement) d.documentElement.dataset.theme = root.dataset.theme; });
  }
  function close() {
    if (!drawer || !drawer.classList.contains("on")) return;
    drawer.classList.remove("on"); scrim.classList.remove("on"); drawer.setAttribute("aria-hidden", "true"); drawer.inert = true;
    unlockScroll();
    lastFocus?.focus?.();
    document.dispatchEvent(new Event("km:close"));
  }
  const head = (eyebrow, title, extra = "") => `<div class="dr-head"><div class="top"><div class="dr-nav">${stack.length > 1 ? `<button class="icon-btn sm" data-back aria-label="Back">${I.back}</button>` : ""}<span class="eyebrow">${eyebrow}</span></div><button class="icon-btn sm" data-close aria-label="Close panel">${I.x}</button></div><h2 id="dr-title">${title}</h2>${extra}</div>`;
  const stepRow = (e, dir) => {
    const o = N(dir === "in" ? e.from : e.to);
    const lead = e.defines ? (dir === "in" ? "Defined from " : "Defines ") : dir === "in" ? "From " : "To ";
    const sign = e.sign < 0 ? ' <span class="tag" title="This step decreases the next state">decreases</span>' : "";
    return `<li><button data-step="${esc(e.id)}"><span class="arm-dot" style="background:${armColor(e.arm)}"></span><span>${lead}<strong>${esc(o.label)}</strong>${sign}</span>${e.defines ? "" : statusBadge(e.status)}</button></li>`;
  };
  const therapyHTML = (t) => `<div class="ther"><div class="t1"><span>${esc(t.name)}</span><span class="stage ${KM.STAGE[t.stage].cls}">${KM.STAGE[t.stage].label}</span></div><small>${esc(t.mech)}${t.outcome ? " · " + esc(t.outcome) : ""}</small>${t.ev.length ? `<details class="ther-ev"><summary>${t.ev.length} quote${t.ev.length === 1 ? "" : "s"}</summary>${t.ev.map(quoteHTML).join("")}</details>` : ""}</div>`;
  function nodeHTML(n) {
    const kind = KIND_LABEL[n.kind];
    const down = reachCausal(n.id, "out"), up = reachCausal(n.id, "in");
    return head(`${KM.SCALES[n.scale]} · ${kind}`, esc(n.label),
      `<div style="display:flex;gap:6px;flex-wrap:wrap">${n.hub ? '<span class="badge hub">Hub</span>' : ""}${n.arms.map(armTag).join("")}${n.knopman ? "" : '<span class="badge flag" title="Not covered by Knopman et al. 2021">Outside the anchor review</span>'}</div>`) +
      `<div class="dr-body">
    <section class="dr-sec"><h3>Position in the map</h3><dl class="kv"><dt>Scale</dt><dd>${KM.SCALES[n.scale]}</dd><dt>Arms meeting here</dt><dd>${n.arms.length || "none"}</dd><dt>Upstream states</dt><dd>${up.size}</dd><dt>Downstream states</dt><dd>${down.size}</dd></dl></section>
    ${n.in.length ? `<section class="dr-sec"><h3>${n.in.every((e) => e.defines) ? "Defined by" : "Caused by"} <span>${n.in.length}</span></h3><ul class="step-list">${n.in.map((e) => stepRow(e, "in")).join("")}</ul></section>` : ""}
    ${n.out.length ? `<section class="dr-sec"><h3>${n.out.every((e) => e.defines) ? "Defines" : "Leads to"} <span>${n.out.length}</span></h3><ul class="step-list">${n.out.map((e) => stepRow(e, "out")).join("")}</ul></section>` : ""}
    ${n.therapies.length ? `<section class="dr-sec"><h3>Therapies acting here <span>${n.therapies.length}</span></h3>${n.therapies.map(therapyHTML).join("")}</section>` : ""}
    <section class="dr-sec"><h3>Use this state</h3><div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn sm" href="index.html#trace=${encodeURIComponent(n.id)}">Trace paths on map</a>${n.causeCount + n.effectCount ? `<a class="btn sm" href="explore.html?q=${encodeURIComponent(n.label)}">All steps with this state</a>` : ""}</div></section>
  </div>`;
  }
  const quoteHTML = (p) => `<article class="quote ${p.stance === "contradicts" ? "contra" : ""}">${p.stance === "contradicts" ? '<span class="badge cont" style="justify-self:start">Contradicting</span>' : ""}<blockquote>${esc(p.quote)}</blockquote>
    <div class="meta"><span>${esc(p.cite)}</span><a href="${PUBMED}${encodeURIComponent(p.pmid)}/" target="_blank" rel="noopener noreferrer">PMID ${esc(p.pmid)}</a><span class="tag" title="${esc(p.design.replace(/_/g, " "))}">${esc(p.type)}</span>${p.verified ? `<span class="ok-mark" title="Quote found verbatim in the Europe PMC title or abstract at the last build">${I.check}Verified</span>` : ""}</div></article>`;
  function quoteDrawerHTML(q) {
    const steps = q.steps.map((id) => KM.edges.find((e) => e.id === id));
    const therapies = KM.therapies.filter((t) => q.therapies.includes(t.id));
    return head(`Quote · <span class="mono">${esc(q.id)}</span>`, esc(q.cite)) +
      `<div class="dr-body">
    <section class="dr-sec">${quoteHTML(q)}</section>
    ${steps.length ? `<section class="dr-sec"><h3>Steps that cite it <span>${steps.length}</span></h3><ul class="step-list">${steps.map((e) => `<li><button data-step="${esc(e.id)}"><span class="arm-dot" style="background:${armColor(e.arm)}"></span><span>${esc(N(e.from).label)} ${e.sign > 0 ? I.to : I.inh} <strong>${esc(N(e.to).label)}</strong></span>${statusBadge(e.status)}</button></li>`).join("")}</ul></section>` : ""}
    ${therapies.length ? `<section class="dr-sec"><h3>Therapies it backs <span>${therapies.length}</span></h3>${therapies.map((t) => `<div class="ther"><div class="t1"><span>${esc(t.name)}</span><span class="stage ${KM.STAGE[t.stage].cls}">${KM.STAGE[t.stage].label}</span></div><small>${esc(t.mech)}</small><div><button class="btn sm" data-node="${esc(t.target)}">Show the state it acts on</button></div></div>`).join("")}</section>` : ""}
  </div>`;
  }
  function stepHTML(e) {
    const a = N(e.from), b = N(e.to);
    const sup = e.ev.filter((p) => p.stance === "supports"), con = e.ev.filter((p) => p.stance !== "supports");
    return head(`${e.defines ? "Defining link" : "Causal step"} · <span class="mono">${esc(e.id)}</span>`, `${esc(a.label)} <span class="muted">${e.sign > 0 ? I.to : I.inh}</span> ${esc(b.label)}`,
      `<div style="display:flex;gap:6px;flex-wrap:wrap">${e.defines ? "" : statusBadge(e.status)}${e.defines ? "" : armTag(e.arm)}${e.singleSource ? '<span class="badge flag">Single source</span>' : ""}${e.knopman ? "" : '<span class="badge flag">Outside the anchor review</span>'}</div>`) +
      `<div class="dr-body">
    <section class="dr-sec"><div class="step-flow"><button class="nd" data-node="${esc(a.id)}"><small>${KM.SCALES[a.scale]}</small>${esc(a.label)}</button>
      <span class="ar"><svg viewBox="0 0 28 16" fill="none" stroke="${armColor(e.arm)}" stroke-width="2" stroke-linecap="round" ${e.status === "P" || e.status === "C" ? 'stroke-dasharray="4 3"' : ""}><path d="M2 8h22m-5-5 5 5-5 5"/></svg><span class="sg">${e.sign > 0 ? "+" : "−"}</span></span>
      <button class="nd" data-node="${esc(b.id)}"><small>${KM.SCALES[b.scale]}</small>${esc(b.label)}</button></div>
      ${e.note ? `<p class="muted" style="margin:12px 0 0;font-size:13.5px">${esc(e.note)}</p>` : ""}</section>
    ${e.deep ? `<section class="dr-sec"><h3>Deep dive</h3><p class="dd-title">${esc(e.deep.title)}</p><p class="dd-sum">${esc(e.deep.summary)}</p><div class="dd-act"><button class="btn sm" data-deep="${esc(e.id)}">Read the deep dive</button><a class="btn sm" href="${esc(e.deep.href)}">Open as a full page</a></div></section>` : ""}
    ${e.defines ? '<section class="dr-sec"><p class="muted" style="margin:0">This link defines the end of the map. It is not a causal claim, so it has no quotes.</p></section>' : ""}
    ${e.types.length ? `<section class="dr-sec"><h3>Evidence types</h3><div style="display:flex;gap:6px;flex-wrap:wrap">${e.types.map((t) => `<span class="tag">${esc(t)}</span>`).join("")}</div></section>` : ""}
    ${e.defines ? "" : `<section class="dr-sec"><h3>Supporting quotes <span>${sup.length}</span></h3>${sup.map(quoteHTML).join("") || '<p class="muted" style="margin:0">None yet.</p>'}</section>`}
    ${con.length ? `<section class="dr-sec"><h3>Contradicting evidence <span>${con.length}</span></h3>${con.map(quoteHTML).join("")}<p class="muted" style="font-size:13px;margin:10px 0 0">Contradicting studies and failed trials are kept on purpose.</p></section>` : ""}
    ${b.therapies.length ? `<section class="dr-sec"><h3>Therapies acting on the target state</h3>${b.therapies.map(therapyHTML).join("")}</section>` : ""}
    <section class="dr-sec"><h3>Cite or report</h3><div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn sm" data-copy="${esc(location.origin + location.pathname.replace(/[^/]*$/, ""))}index.html#step=${esc(e.id)}">Copy link to step</button><a class="btn sm" href="${esc(issueUrl("Step " + e.id + ": "))}" target="_blank" rel="noopener noreferrer">Report an issue ${I.ext}</a></div></section>
  </div>`;
  }
  function deepHTML(e) {
    const d = e.deep;
    return head("Deep dive", esc(d.title), `<p class="dd-step">One step in depth: ${esc(N(e.from).short)} ${e.sign > 0 ? I.to : I.inh}<span class="sr-only">to</span> ${esc(N(e.to).short)}</p>`) +
      `<div class="dr-body">
    <section class="dr-sec"><p class="dd-sum">${esc(d.summary)}</p><div class="dd-act"><a class="btn sm" href="${esc(d.href)}">Open as a full page</a><button class="btn sm" data-step="${esc(e.id)}">Evidence for this step</button></div></section>
    <section class="dr-sec"><iframe class="dd-frame" src="${esc(d.href)}" title="${esc(d.title)}"></iframe></section>
  </div>`;
  }
  function toast(m) {
    let t = document.querySelector(".toast");
    if (!t) { t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); document.body.append(t); }
    t.textContent = m; t.classList.add("on");
    clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove("on"), 1600);
  }

  return { esc, I, armColor, armName, armTag, statusBadge, open, close, reach, reachCausal, toast, issueUrl, therapyHTML };
}
