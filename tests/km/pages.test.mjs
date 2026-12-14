import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";

const AD = new URL("../../ad/", import.meta.url);
const PAGES = ["index.html", "explore.html", "gaps.html", "about.html"];
const read = (f) => readFileSync(new URL(f, AD), "utf8");
const jsFiles = readdirSync(new URL("assets/js/", AD)).filter((f) => f.endsWith(".js"));

test("no page asks another site for anything (fonts, scripts, styles, images)", () => {
  for (const p of PAGES) {
    const html = read(p);
    const loads = [...html.matchAll(/<(?:script|link|img|iframe|source)\b[^>]*\b(?:src|href)="(https?:)?\/\/[^"]+"/g)].map((m) => m[0]);
    const external = loads.filter((x) => !/rel="(?:noopener|noreferrer)/.test(x));
    assert.deepEqual(external, [], p);
    assert.ok(!/@import|googleapis|gstatic|unpkg|jsdelivr|cdnjs/.test(html), p);
  }
  const css = read("assets/km.css");
  assert.ok(!/url\(\s*["']?https?:/.test(css));
  for (const f of jsFiles) assert.ok(!/fetch\(\s*["'`]https?:/.test(read(`assets/js/${f}`)), f);
});

test("each page declares a content security policy that allows only its own files and the one inline theme script", () => {
  for (const p of PAGES) {
    const html = read(p);
    const csp = /Content-Security-Policy" content="([^"]+)"/.exec(html)?.[1];
    assert.ok(csp, p);
    assert.match(csp, /default-src 'self'/);
    assert.ok(!/script-src[^;]*'unsafe-inline'/.test(csp) && !/'unsafe-eval'/.test(csp), p);
    const inline = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
    assert.equal(inline.length, 1, `${p} has ${inline.length} inline scripts`);
    const hash = createHash("sha256").update(inline[0]).digest("base64");
    assert.ok(csp.includes(`'sha256-${hash}'`), `${p}: the inline script hash is not in the policy`);
    assert.ok(!/\son[a-z]+="/.test(html), `${p} has an inline event handler`);
  }
});

test("pages carry nothing from the funding proposal or the sample data", () => {
  const banned = /c-brain|cbrain|co-scientist|co-pi|budget|\$\s?\d|pilot|proposal|sample subset|placeholder (quotes|data)/i;
  for (const f of [...PAGES, "assets/km.css", ...jsFiles.map((x) => `assets/js/${x}`)]) assert.ok(!banned.test(read(f)), f);
});

test("every id a page script looks up exists in that page", () => {
  const by = { "index.html": "map.js", "explore.html": "explore.js", "gaps.html": "gaps.js", "about.html": "about.js" };
  for (const [page, js] of Object.entries(by)) {
    const html = read(page), code = read(`assets/js/${js}`);
    const ids = new Set([...code.matchAll(/\$\('#([\w-]+)'\)|getElementById\("([\w-]+)"\)|getElementById\('([\w-]+)'\)/g)].map((m) => m[1] || m[2] || m[3]));
    for (const id of ids) {
      if (id === "s-ic") continue; // replaced by outerHTML on load, still present in the page
      assert.ok(html.includes(`id="${id}"`) || code.includes(`id="${id}"`), `${page}: #${id}`); // ids the script writes itself count too
    }
  }
});

test("each page loads one module and the pages link to each other", () => {
  for (const p of PAGES) {
    const html = read(p);
    assert.equal((html.match(/<script type="module" src="assets\/js\/[a-z]+\.js"><\/script>/g) || []).length, 1, p);
    for (const q of PAGES) assert.ok(read("assets/js/core.js").includes(q));
  }
  assert.ok(/lang="en"/.test(read("index.html")));
});

test("fonts and licences ship with the site", () => {
  const fonts = readdirSync(new URL("assets/fonts/", AD));
  assert.ok(fonts.length >= 8 && fonts.every((f) => f.endsWith(".woff2")));
  const css = read("assets/km.css");
  for (const f of fonts) assert.ok(css.includes(f), f);
  assert.ok(readdirSync(new URL("assets/licenses/", AD)).length >= 4);
});

test("the build no longer rewrites the viewer", () => {
  assert.ok(!/kgdata|D \/ ['"]index\.html/.test(readFileSync(new URL("build_ad.py", AD), "utf8"))); // a deep dive may link to its own index.html
});

test("the stylesheet has no selector left without a rule", () => {
  const css = read("assets/km.css");
  assert.ok(!/^\[data-theme="dark"\]\s*$/m.test(css), "a dangling selector would swallow the next rule");
  assert.ok(/^\.scrim\{/m.test(css), "the backdrop rule applies in both themes");
  let depth = 0;
  for (const ch of css) { if (ch === "{") depth++; if (ch === "}") depth--; assert.ok(depth >= 0); }
  assert.equal(depth, 0);
});

test("no trailing // comment in map.js swallows code that follows it on the same line", () => {
  const src = readFileSync(new URL("../../ad/assets/js/map.js", import.meta.url), "utf8");
  assert.ok(!/\/\/[^\n]*(addEventListener|setTimeout)\(/.test(src.replace(/https?:\/\/[^\s'"`]+/g, "")), "a // comment hides a call");
  assert.ok(/addEventListener\('load',tryFit\)/.test(src));
});

test("the map page has a deep-dives section and every deep dive links to a page that ships with the site", () => {
  const kg = JSON.parse(read("kg.json"));
  const deep = kg.edges.filter((e) => e.deep_dive);
  assert.ok(deep.length > 0);
  for (const e of deep) assert.ok(existsSync(new URL(e.deep_dive.href, AD)), e.deep_dive.href);
  assert.ok(read("index.html").includes('id="deeps"'), "index.html lists the deep dives");
});
