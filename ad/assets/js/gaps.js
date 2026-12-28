import { boot, showLoadError } from "./boot.js";
import { convergence } from "./model.js";
import { I } from "./core.js";

boot().then(run).catch(showLoadError);

const GROUP_FILTERS = {
  all: () => true,
  single: (e) => e.singleSource,
  contested: (e) => e.status === "C",
};
const LIST_SIZE = 12;

function run({ model: KM, ui }) {
  const { nodes, edges, ARMS, byId, ETYPES } = KM;
  const { esc, armColor, armTag, statusBadge, open, reach } = ui;
  const hubs = nodes.filter((n) => n.hub);

  // convergence: a hub is reached by an arm when one of the arm's steps ends at the hub or leads on to it
  const rows = convergence(KM).map(({ arm, reached }) => ({ a: arm, reached }));
  document.getElementById("matrix").innerHTML = `<thead><tr><th></th>${hubs.map((h) => `<th scope="col">${esc(h.label)}</th>`).join("")}</tr></thead>
<tbody>${rows.map(({ a, reached }) => `<tr style="--c:${armColor(a.id)}"><th class="row" scope="row"><span><i class="arm-dot" style="background:var(--c)"></i>${esc(a.name)}</span></th>${hubs.map((h) => (reached.has(h.id) ? `<td class="y" title="${esc(a.name)} reaches ${esc(h.label)}">${I.check}<span class="sr-only"> reaches</span></td>` : `<td class="n" title="No path">${I.dash}<span class="sr-only"> no path</span></td>`)).join("")}</tr>`).join("")}</tbody>
<tfoot><tr><th>Arms reaching</th>${hubs.map((h) => `<td>${rows.filter((x) => x.reached.has(h.id)).length} of ${ARMS.length}</td>`).join("")}</tr></tfoot>`;

  // how many cause states can reach the step
  const causeCount = (id) => { const up = reach(id, "in"); up.add(id); return [...up].filter((x) => byId[x].scale === 0).length; };
  edges.forEach((e) => { e.causes = e.defines ? 0 : causeCount(e.from); });

  const missing = (e) => ETYPES.filter((t) => !e.types.includes(t));

  let mode = "all";
  function render() {
    const all = edges.filter((e) => !e.defines && GROUP_FILTERS[mode](e))
      .sort((a, b) => b.flags.length - a.flags.length || b.causes - a.causes || a.id.localeCompare(b.id));
    const list = all.slice(0, LIST_SIZE);
    document.getElementById("gap-note").textContent = `Showing the first ${list.length} of ${all.length} steps. The full list is on the Evidence page, sorted by flags.`;
    document.getElementById("gaps").innerHTML = list.map((e, i) => {
      const a = byId[e.from], b = byId[e.to];
      return `<li class="card gap"><div class="rk">${String(i + 1).padStart(2, "0")}</div>
      <div><h3>${esc(a.label)}<span class="to">${esc(b.label)}</span></h3><div class="tags">${statusBadge(e.status)}${armTag(e.arm)}<span class="tag mono">${esc(e.id)}</span></div>
        <div class="gap-actions"><button class="btn sm" data-step="${esc(e.id)}">Read evidence</button><a class="btn sm ghost" href="index.html#trace=${encodeURIComponent(e.from)}">Show on map</a></div></div>
      <div><div class="lab">Flags · ${e.flags.length}</div>
        <ul>${e.flags.map((r) => `<li>${esc(r)}</li>`).join("") || "<li>None</li>"}</ul></div>
      <div class="c3"><div class="lab">Causes upstream · ${e.causes}</div><div class="test"><strong>Evidence types not yet present</strong><small>${missing(e).length ? esc(missing(e).join(", ")) : "none"}</small></div></div></li>`;
    }).join("") || '<li class="empty"><h3>No steps in this group</h3></li>';
    document.querySelectorAll("[data-step]").forEach((b) => (b.onclick = () => open("step", b.dataset.step)));
  }
  document.querySelectorAll("#gfilter [data-g]").forEach((b) => (b.onclick = () => {
    mode = b.dataset.g;
    document.querySelectorAll("#gfilter [data-g]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    render();
  }));
  render();
}
