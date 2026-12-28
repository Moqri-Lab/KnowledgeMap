// Loads kg.json, builds the model and the page chrome. Every page calls boot() first.
import { buildModel } from "./model.js";
import { createUI, esc } from "./core.js";

const DATA_URL = "kg.json";

export async function boot() {
  const res = await fetch(DATA_URL);
  if (!res.ok) throw new Error(`${DATA_URL}: HTTP ${res.status}`);
  const model = buildModel(await res.json());
  return { model, ui: createUI(model) };
}

export function showLoadError(err) {
  console.error(err);
  const main = document.querySelector("main") || document.body;
  const box = document.createElement("div");
  box.className = "empty";
  box.setAttribute("role", "alert");
  box.innerHTML = `<h3>The map data could not be loaded</h3><p>Reload the page. If it keeps failing, <a href="https://github.com/Moqri-Lab/KnowledgeMap/issues">tell us</a>${err && err.message ? ` (${esc(err.message)})` : ""}.</p>`;
  main.prepend(box);
}
