// Regression checks, one fresh page load each. Run: KM_URL=http://127.0.0.1:8791/ node tests/km/browser/regress.mjs [--only "<check name>"]
// Exit 0 all pass, 1 any FAIL, 2 any ERROR (or --only matched nothing).
import { launch } from "./cdp.mjs";

const KM_URL = process.env.KM_URL || "http://127.0.0.1:8791/";
class CheckFailure extends Error {}
const fail = (reason) => { throw new CheckFailure(reason); };
const cases = [];
const check = (name, fn, page = "explore.html", ready = `document.querySelectorAll('#tbl tbody tr').length>0`) => cases.push({ name, fn, page, ready });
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

const selected = cases.filter((c) => !only || c.name === only);
if (!selected.length) { console.error(`no check matches --only ${JSON.stringify(only)}`); process.exit(2); }
let failed = 0, errored = 0, b;
try {
  b = await launch();
  await b.emulate(1440, 900);
  for (const c of selected) {
    try {
      await b.goto(KM_URL + c.page, 600);
      await b.waitFor(c.ready, 8000).catch((e) => { throw new Error(`page not ready: ${e.message}`); });
      await c.fn(b);
      console.log(`PASS ${c.name}`);
    } catch (e) {
      if (e instanceof CheckFailure || e.message.startsWith("timeout: ")) { failed++; console.log(`FAIL ${c.name}: ${e.message}`); }
      else { errored++; console.log(`ERROR ${c.name}: ${e.message}`); }
    }
  }
} catch (e) {
  errored++; console.log(`ERROR launch: ${e.message}`);
} finally { await b?.close(); }
process.exit(failed ? 1 : errored ? 2 : 0);
