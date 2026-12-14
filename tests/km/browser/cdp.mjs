// A small Chrome DevTools Protocol driver (Node 22+: built-in WebSocket and fetch). Used by smoke.mjs.
import { spawn } from "node:child_process";
import { writeFileSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { existsSync } from "node:fs";
const CANDIDATES = [process.env.CHROME_BIN, "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
  "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser"].filter(Boolean);
const BRAVE = CANDIDATES.find((p) => existsSync(p));
if (!BRAVE) throw new Error("No Chrome or Chromium found. Set CHROME_BIN to its path.");
const CDP_TIMEOUT_MS = 10000;
export async function launch({ width = 1440, height = 900, port = 9333 + Math.floor(Math.random() * 500) } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "brave-"));
  const proc = spawn(BRAVE, [`--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, "--headless=new", "--disable-gpu", "--no-first-run", `--window-size=${width},${height}`, "about:blank"], { stdio: "ignore", detached: true });
  // Node skips "exit" handlers when a signal kills the process, so a parent that times this run out would orphan the browser.
  // The browser runs in its own process group so its renderer and helper processes die with it; cleanup never throws.
  const killBrowser = () => { try { process.kill(-proc.pid, "SIGKILL"); } catch { try { proc.kill("SIGKILL"); } catch {} } };
  let cleaned = false;
  const cleanup = () => {
    if (cleaned) return;
    cleaned = true; killBrowser();
    try { rmSync(dir, { recursive: true, force: true, maxRetries: 10, retryDelay: 100 }); } catch {}
  };
  process.on("exit", cleanup);
  for (const [sig, code] of [["SIGTERM", 143], ["SIGINT", 130]]) process.once(sig, () => { cleanup(); process.exit(code); });
  let targets;
  for (let i = 0; i < 50; i++) { try { targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (targets.length) break; } catch {} await new Promise((r) => setTimeout(r, 200)); }
  const page = targets.find((t) => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0; const pending = new Map(); const logs = [];
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); }
    else if (d.method === "Runtime.consoleAPICalled") logs.push(`console.${d.params.type}: ${d.params.args.map((a) => a.value ?? a.description).join(" ")}`);
    else if (d.method === "Runtime.exceptionThrown") logs.push("EXCEPTION: " + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text));
    else if (d.method === "Log.entryAdded") logs.push(`log.${d.params.entry.level}: ${d.params.entry.text} ${d.params.entry.url || ""}`);
  };
  const send = (method, params = {}) => new Promise((res, rej) => {
    const i = ++id; const t = setTimeout(() => { pending.delete(i); rej(new Error(`CDP timeout after ${CDP_TIMEOUT_MS} ms: ${method}`)); }, CDP_TIMEOUT_MS);
    pending.set(i, (d) => { clearTimeout(t); res(d); }); ws.send(JSON.stringify({ id: i, method, params }));
  });
  await send("Runtime.enable"); await send("Page.enable"); await send("Log.enable");
  await send("Emulation.setFocusEmulationEnabled", { enabled: true }); // the page counts as focused, so blur events fire
  const key = async (k, code, vk, modifiers = 0) => { const text = k === "Enter" ? "\r" : k === " " ? " " : undefined; await send("Input.dispatchKeyEvent", { type: "keyDown", key: k, code: code || k, windowsVirtualKeyCode: vk || 0, modifiers, ...(text ? { text } : {}) }); await send("Input.dispatchKeyEvent", { type: "keyUp", key: k, code: code || k, windowsVirtualKeyCode: vk || 0, modifiers }); };
  const api = {
    send, key,
    logs,
    async emulate(w, h, mobile = false, scheme = "light") {
      await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile });
      await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
    },
    async goto(url, wait = 2500) { await send("Page.navigate", { url }); await new Promise((r) => setTimeout(r, wait)); },
    async eval(expression) { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || "eval failed"); return r.result.result.value; },
    async waitFor(expression, ms = 3000) {
      const end = Date.now() + ms;
      while (Date.now() < end) { if (await api.eval(expression)) return; await new Promise((r) => setTimeout(r, 50)); }
      throw new Error("timeout: " + expression);
    },
    async shot(path, full = false) {
      let clip;
      if (full) { const m = await send("Page.getLayoutMetrics"); const c = m.result.cssContentSize; clip = { x: 0, y: 0, width: c.width, height: Math.min(c.height, 9000), scale: 1 }; }
      const r = await send("Page.captureScreenshot", { format: "png", clip, captureBeyondViewport: full });
      writeFileSync(path, Buffer.from(r.result.data, "base64"));
    },
    async close() {
      try { ws.close(); } catch {}
      killBrowser();
      if (proc.exitCode === null && proc.signalCode === null) await Promise.race([new Promise((r) => proc.once("exit", r)), new Promise((r) => setTimeout(r, 3000))]);
      cleanup();
    },
  };
  return api;
}
