// Mutation runner: breaks one line of ad/ at a time (served from memory, nothing on disk changes) and requires the named regress check to FAIL.
// Run: node tests/km/browser/mutants.mjs   Exit 0 only if the unmutated run passes and every mutant is KILLED.
import { createServer } from "node:http";
import { spawn } from "node:child_process";
import { readFile } from "node:fs/promises";
import { extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(fileURLToPath(new URL("../../../ad", import.meta.url)));
const REGRESS = fileURLToPath(new URL("./regress.mjs", import.meta.url));
const RUN_TIMEOUT_MS = 120000;
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".woff2": "font/woff2", ".ico": "image/x-icon" };

const MUTANTS = [
  { id: "drawer unlock removed", file: "assets/js/core.js", find: "    unlockScroll();\n", replace: "", check: "drawer scroll lock released after moving inside the drawer" },
  { id: "Shift+Tab wrap removed", file: "assets/js/core.js", find: "e.shiftKey && document.activeElement === first", replace: "false", check: "Shift+Tab on the first drawer control wraps to the last" },
  { id: "focus restored to the wrong element", file: "assets/js/core.js", find: "lastFocus?.focus?.();", replace: 'document.querySelector("a")?.focus?.();', check: "closing the drawer with Escape returns focus to the row that opened it" },
  { id: "breakpoint mismatch", file: "index.html", find: "@media not all and (min-width:901px)", replace: "@media not all and (min-width:1001px)", check: "filter panel CSS mode matches the JS dock query at the 901 x 501 px edges" },
  { id: "citation text unescaped", file: "assets/js/core.js", find: '.replace(/[&<>"\']/g, (c) => ESC[c])', replace: "", check: "the HTML escaper turns citation markup into text" },
  { id: "Escape on the filter sheet removed", file: "assets/js/map.js", find: "e.key==='Escape'&&!e.defaultPrevented", replace: "false", check: "Escape closes the filter sheet and returns focus to the Filters button" },
  { id: "/ shortcut removed", file: "assets/js/map.js", find: "if(e.key==='/'){e.preventDefault();q.focus()}", replace: "", check: "the / key moves focus to the state search box" },
  { id: "accordion button made unfocusable", file: "assets/js/map.js", find: '<button class="arm-btn" id=', replace: '<button class="arm-btn" tabindex="-1" id=', check: "list view accordion buttons are keyboard focusable" },
  { id: "iframe left out of the focus stops", file: "assets/js/core.js", find: "button:not([disabled]),iframe,[tabindex]", replace: "button:not([disabled]),[tabindex]", check: "Tab and Shift+Tab reach the embedded deep-dive report from the drawer controls" },
  { id: "focus not pulled back into the drawer", file: "assets/js/core.js", find: 'if (drawer.classList.contains("on") && !drawer.contains(e.target))', replace: "if (false)", check: "Tab inside the deep-dive report stays in the drawer and comes back to Close" },
  { id: "Escape inside the report not forwarded", file: "assets/js/core.js", find: 'f.contentDocument?.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });', replace: "", check: "Escape pressed inside the deep-dive report closes the drawer and returns focus to its opener" },
  { id: "bare node id hash ignored", file: "assets/js/map.js", find: "if(byId[bare])open('node',bare);", replace: "if(false)open('node',bare);", check: "an old bare #<id> link opens that node or step, and an unknown hash opens nothing" },
  { id: "bare step id hash ignored", file: "assets/js/map.js", find: "else if(edges.find(e=>e.id===bare))open('step',bare);", replace: "", check: "an old bare #<id> link opens that node or step, and an unknown hash opens nothing" },
  { id: "theme storage read outside the try", file: "assets/js/core.js", find: "export function saveTheme(value) {\n  try { localStorage.setItem", replace: "export function saveTheme(value, storage = localStorage) {\n  try { storage.setItem", check: "the theme toggle still updates label, theme and the themechange event when localStorage throws" },
  { id: "bare node id routed to another state", file: "assets/js/map.js", find: "if(byId[bare])open('node',bare);", replace: "if(byId[bare])open('node','h_ad');", check: "an old bare #<id> link opens that node or step, and an unknown hash opens nothing" },
  { id: "bare step id routed to another step", file: "assets/js/map.js", find: "else if(edges.find(e=>e.id===bare))open('step',bare);", replace: "else if(edges.find(e=>e.id===bare))open('step','ap_edg5');", check: "an old bare #<id> link opens that node or step, and an unknown hash opens nothing" },
  { id: "focus pulled back to Close, skipping Back", file: "assets/js/core.js", find: "focusables()[0].focus(); });", replace: 'drawer.querySelector("[data-close]").focus(); });', check: "Tab out of the deep-dive report lands on Back when the drawer has a Back button" },
  { id: "missing year printed as null", file: "assets/js/explore.js", find: "r:p=>p.year??'<span class=\"muted\" aria-hidden=\"true\">-</span><span class=\"sr-only\">no year</span>'}", replace: "r:p=>p.year}", check: "the Quotes table shows a dash, not the word null, for a quote without a year" },
  { id: "dash with no text alternative", file: "assets/js/explore.js", find: '<span class="sr-only">no year</span>', replace: "", check: "the Quotes table shows a dash, not the word null, for a quote without a year" },
  { id: "touch size set on the display:contents label", file: "index.html", find: ".switch,.arm-row .sw+span{min-width:44px", replace: ".switch,.arm-row label{min-width:44px", check: "arm filter rows and the Show all and Any buttons are 44 px touch targets, with the name centred on its swatch" },
  { id: "arm rows not found by the touch check", file: "assets/js/map.js", find: '<div class="arm-row" style=', replace: '<div class="arm-item" style=', check: "arm filter rows and the Show all and Any buttons are 44 px touch targets, with the name centred on its swatch" },
  { id: "arm name is not a span", file: "assets/js/map.js", find: "<span>${esc(a.name)}</span>", replace: "<strong>${esc(a.name)}</strong>", check: "arm filter rows and the Show all and Any buttons are 44 px touch targets, with the name centred on its swatch" },
  { id: "arm name top aligned in its 44 px box", file: "index.html", find: ".arm-row .sw+span{display:flex;align-items:center}", replace: "", check: "arm filter rows and the Show all and Any buttons are 44 px touch targets, with the name centred on its swatch" },
  { id: "Show all button override restored after the touch rule", file: "index.html", find: ".side-h button{border:0;", replace: ".side-h button{min-height:24px;border:0;", check: "arm filter rows and the Show all and Any buttons are 44 px touch targets, with the name centred on its swatch" },
  { id: "step drawer always called a defining link", file: "assets/js/core.js", find: '${e.defines ? "Defining link" : "Causal step"}', replace: "Defining link", check: "an old bare #<id> link opens that node or step, and an unknown hash opens nothing" },
  { id: "JS dock height mismatch", file: "assets/js/map.js", find: "(min-width:901px) and (min-height:501px)", replace: "(min-width:901px) and (min-height:601px)", check: "filter panel CSS mode matches the JS dock query at the 901 x 501 px edges" },
];

let child = null; // the running regress process, killed if this runner is signalled
let override = null; // { path, body } for the current mutant
const server = createServer(async (req, res) => {
  try {
    let rel = decodeURIComponent(new URL(req.url, "http://x").pathname);
    if (rel.endsWith("/")) rel += "index.html";
    const path = normalize(join(ROOT, rel));
    if (!path.startsWith(ROOT + "/")) { res.writeHead(403).end(); return; }
    const body = override && path === override.path ? override.body : await readFile(path);
    res.writeHead(200, { "content-type": MIME[extname(path)] || "application/octet-stream", "cache-control": "no-store" }).end(body);
  } catch { res.writeHead(404).end(); }
});

const runRegress = (url, only) => new Promise((done) => {
  const args = only ? [REGRESS, "--only", only] : [REGRESS];
  const p = spawn(process.execPath, args, { env: { ...process.env, KM_URL: url }, stdio: ["ignore", "pipe", "pipe"] });
  let out = "";
  p.on("error", (e) => done({ code: null, out: `spawn failed: ${e.message}` }));
  p.stdout.on("data", (d) => (out += d)); p.stderr.on("data", (d) => (out += d));
  child = p;
  const timer = setTimeout(() => { p.kill(); out += `\nTIMEOUT after ${RUN_TIMEOUT_MS} ms`; }, RUN_TIMEOUT_MS);
  p.on("close", (code) => { clearTimeout(timer); done({ code, out }); });
});

for (const [sig, code] of [["SIGTERM", 143], ["SIGINT", 130]]) process.once(sig, () => { child?.kill("SIGTERM"); server.close(); process.exit(code); });

const started = Date.now();
let allKilled = false;
try {
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  const url = `http://127.0.0.1:${server.address().port}/`;
  const base = await runRegress(url);
  if (base.code !== 0) { console.log(base.out); console.log("ERROR unmutated regress did not pass (exit " + base.code + ")"); process.exitCode = 1; }
  else {
    const verdicts = [];
    for (const m of MUTANTS) {
      const original = (await readFile(join(ROOT, m.file))).toString();
      const hits = original.split(m.find).length - 1;
      let verdict;
      if (hits !== 1) { console.log(`  find string occurs ${hits} times in ${m.file}, expected 1`); verdict = "ERROR"; }
      else {
        override = { path: join(ROOT, m.file), body: original.replace(m.find, () => m.replace) };
        const r = await runRegress(url, m.check);
        override = null;
        const failed = r.out.split("\n").some((l) => l.startsWith(`FAIL ${m.check}:`));
        verdict = r.code === 1 && failed ? "KILLED" : r.code === 0 ? "SURVIVED" : "ERROR";
        if (verdict === "KILLED") console.log("  " + r.out.split("\n").find((l) => l.startsWith("FAIL ")));
        else console.log(r.out.trim().split("\n").map((l) => "  " + l).join("\n"));
      }
      console.log(`${verdict} ${m.id}`);
      verdicts.push(verdict);
    }
    allKilled = verdicts.every((v) => v === "KILLED");
    process.exitCode = allKilled ? 0 : 1;
  }
} finally {
  override = null;
  await new Promise((r) => server.close(r));
  console.log(`done in ${((Date.now() - started) / 1000).toFixed(1)} s`);
}
