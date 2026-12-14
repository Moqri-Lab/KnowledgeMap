import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { buildModel, reach, flagsOf, convergence, ETYPES, SCALES, STATUS, STAGE } from "../../ad/assets/js/model.js";
import { esc } from "../../ad/assets/js/core.js";

const kg = JSON.parse(readFileSync(new URL("../../ad/kg.json", import.meta.url), "utf8"));
const M = buildModel(kg);
const clone = () => JSON.parse(JSON.stringify(kg));

test("the counts come from the data, not from typed numbers", () => {
  assert.equal(M.stats.states, kg.nodes.length);
  assert.equal(M.stats.links, kg.edges.length);
  assert.equal(M.stats.steps, kg.edges.filter((e) => e.relation === "causes").length);
  assert.equal(M.stats.quotes, kg.evidence.length);
  assert.equal(M.stats.papers, new Set(kg.evidence.map((v) => String(v.pmid))).size);
  assert.equal(M.stats.therapies, kg.interventions.length);
  assert.equal(M.stats.arms, kg.arms.length);
  assert.equal(M.stats.thin, kg.edges.filter((e) => ["proposed", "contested"].includes(e.status)).length);
  assert.equal(M.stats.singleSource, kg.edges.filter((e) => (e.evidence || []).length === 1).length);
});

test("every step points at real states and every evidence id resolves", () => {
  const ids = new Set(kg.nodes.map((n) => n.id));
  for (const e of M.edges) {
    assert.ok(ids.has(e.from) && ids.has(e.to), e.id);
    assert.ok(M.byId[e.from].out.includes(e) && M.byId[e.to].in.includes(e), e.id);
  }
  const quoteIds = new Set(M.quotes.map((q) => q.id));
  for (const e of kg.edges) for (const id of e.evidence || []) assert.ok(quoteIds.has(id), `${e.id} -> ${id}`);
});

test("the four statuses and the two signs survive the conversion", () => {
  for (const e of kg.edges) {
    const m = M.edges.find((x) => x.id === e.id);
    assert.equal(STATUS[m.status].label.toLowerCase(), e.status);
    assert.equal(m.sign, e.sign === "-" ? -1 : 1);
  }
  assert.equal(M.edges.filter((e) => e.sign < 0).length, kg.edges.filter((e) => e.sign === "-").length);
  assert.deepEqual(Object.keys(STATUS), ["E", "S", "P", "C"]);
});

test("every state lands in one of the six map columns and the disease state is in the last", () => {
  for (const n of M.nodes) assert.ok(n.scale >= 0 && n.scale < SCALES.length, n.id);
  assert.equal(M.disease.scale, 5);
  assert.match(M.disease.label, /alzheimer/i);
  for (const n of M.nodes.filter((x) => x.kind === "g" || x.kind === "p" || x.kind === "n")) assert.equal(n.scale, 0, n.id);
});

test("hubs and arms: hubs belong to no single arm, the eight arms have colour ids", () => {
  assert.equal(M.nodes.filter((n) => n.hub).length, kg.nodes.filter((n) => n.hub === true).length);
  assert.ok(M.nodes.filter((n) => n.hub).every((n) => n.arm === null));
  assert.deepEqual(M.ARMS.map((a) => a.id).sort(), ["am", "ap", "el", "mg", "mi", "sv", "sy", "ta"]);
  for (const e of kg.edges.filter((x) => x.arms && x.arms.length)) {
    assert.ok(M.edges.find((x) => x.id === e.id).armIds.length >= 1, e.id);
  }
});

test("protective variants are the modifier variants, risk and Mendelian ones are genetic causes", () => {
  for (const n of kg.nodes.filter((x) => x.kind === "variant")) {
    assert.equal(M.byId[n.id].kind, n.causal_class === "modifier" ? "p" : "g", n.id);
  }
  assert.ok(M.nodes.filter((n) => n.kind === "n").every((n) => kg.nodes.find((x) => x.id === n.id).kind === "exposure"));
});

test("evidence designs are all grouped, stance follows agrees, and the one defining link has no quotes", () => {
  assert.ok(M.quotes.every((q) => ETYPES.includes(q.type)));
  assert.equal(M.quotes.filter((q) => q.stance === "contradicts").length, kg.evidence.filter((v) => v.agrees === false).length);
  assert.ok(M.quotes.every((q) => q.verified === (kg.evidence.find((v) => v.id === q.id).quote_check === "ok")));
  const defines = M.edges.filter((e) => e.defines);
  assert.equal(defines.length, kg.edges.filter((e) => e.relation === "defines").length);
  assert.ok(defines.every((e) => e.ev.length === 0 && flagsOf(e).length === 0));
});

test("every therapy has a known stage and acts on a real state", () => {
  for (const t of M.therapies) { assert.ok(STAGE[t.stage], t.id); assert.ok(M.byId[t.target].therapies.includes(t)); }
});

test("flags are plain facts and follow the rules", () => {
  const step = (over) => ({ defines: false, singleSource: false, status: "E", ev: [{ stance: "supports" }, { stance: "supports" }], types: [ETYPES[0], ETYPES[2]], ...over });
  assert.deepEqual(flagsOf(step({})), []);
  assert.deepEqual(flagsOf(step({ singleSource: true, ev: [{ stance: "supports" }] })), ["Rests on a single quote"]);
  assert.deepEqual(flagsOf(step({ status: "P" })), ["Proposed, not yet established"]);
  assert.deepEqual(flagsOf(step({ status: "C" })), ["Contested in the literature"]);
  assert.deepEqual(flagsOf(step({ ev: [{ stance: "supports" }, { stance: "contradicts" }, { stance: "contradicts" }] })), ["2 contradicting quotes"]);
  assert.deepEqual(flagsOf(step({ types: [ETYPES[4]] })), ["No human genetic or trial evidence", "Only one evidence type (genetic model (animal or cell))"]);
  assert.deepEqual(flagsOf(step({ defines: true })), []);
});

test("reach follows steps forward and backward without counting the start, and survives feedback loops", () => {
  const up = reach(M, M.disease.id, "in"), down = reach(M, M.disease.id, "out");
  assert.ok(up.size > 50 && !up.has(M.disease.id));
  assert.ok(![...down].includes(M.disease.id));
  for (const id of reach(M, "h_ab", "out")) assert.ok(M.byId[id]);
});

test("a data problem fails loudly instead of drawing a wrong map", () => {
  const bad = (mutate) => { const k = clone(); mutate(k); return () => buildModel(k); };
  assert.throws(bad((k) => { k.edges[0].status = "likely"; }), /unknown status/);
  assert.throws(bad((k) => { k.edges[0].arm = "amyloidx"; }), /unknown arm/);
  assert.throws(bad((k) => { k.edges[0].sign = "minus"; }), /unknown sign/);
  assert.throws(bad((k) => { k.interventions[0].evidence = ["nope"]; }), /unknown quote/);
  assert.throws(bad((k) => { k.evidence[0].design = "dream"; }), /unknown evidence design/);
  assert.throws(bad((k) => { k.arms[0].key = "new_arm"; }), /no short id/);
  assert.throws(bad((k) => { k.edges[0].source = "nope"; }), /unknown state/);
  assert.throws(bad((k) => { k.edges[0].evidence = ["nope"]; }), /unknown evidence/);
  assert.throws(bad((k) => { k.interventions[0].status = "dreamy"; }), /unknown status/);
  assert.throws(bad((k) => { k.nodes.find((n) => n.kind === "cell").scale = "galaxy"; }), /no map column/);
});

test("esc makes free text safe in text and in quoted attributes", () => {
  assert.equal(esc(`<img src=x onerror="a('b')"> & more`), "&lt;img src=x onerror=&quot;a(&#39;b&#39;)&quot;&gt; &amp; more");
  assert.equal(esc(null), "");
  for (const q of M.quotes) assert.ok(!/[<>"']/.test(esc(q.quote)), q.id);
});

test("map columns follow the scale of each state", () => {
  const cols = { protein: 1, molecular: 1, organelle: 2, cell: 3, tissue: 4 };
  for (const n of kg.nodes) {
    const expected = n.kind === "variant" || n.kind === "exposure" ? 0 : n.kind === "phenotype" || n.kind === "disease" ? 5 : cols[n.scale];
    assert.equal(M.byId[n.id].scale, expected, `${n.id} (${n.kind}, ${n.scale})`);
  }
});

test("each study design is grouped into the evidence type a reader expects", () => {
  const expected = {
    human_genetics: "Human genetics", mendelian_randomization: "Human genetics", clinical_trial: "Clinical trial",
    human_observational: "Human cohort or biomarker", human_biomarker: "Human cohort or biomarker", patient_observation: "Human cohort or biomarker",
    human_postmortem: "Postmortem", model_genetic: "Genetic model (animal or cell)", cell_genetic: "Genetic model (animal or cell)", rescue: "Genetic model (animal or cell)",
    pharmacological: "Pharmacology or biochemistry", biochemical: "Pharmacology or biochemistry", cell_biochemical: "Pharmacology or biochemistry",
  };
  const seen = new Set();
  for (const q of M.quotes) { assert.equal(q.type, expected[q.design], q.id); seen.add(q.design); }
  for (const d of seen) assert.ok(d in expected, `${d} is not in the table above`); // a pull request may drop the last quote of a design
});

test("feedback loops exist in the data and a state never reaches itself", () => {
  const hubs = M.nodes.filter((x) => x.hub);
  for (const n of hubs) assert.ok(!reach(M, n.id, "out").has(n.id) && !reach(M, n.id, "in").has(n.id), n.id);
  const inLoop = hubs.filter((n) => [...reach(M, n.id, "out")].some((id) => reach(M, id, "out").has(n.id) || id === n.id));
  assert.ok(inLoop.length > 0, "the map has feedback loops, so this test has something to check");
});

test("an arm reaches every state its own steps end at, and every state those lead on to", () => {
  for (const { arm, reached } of convergence(M)) {
    for (const e of M.edges.filter((x) => x.armIds.includes(arm.id))) {
      assert.ok(reached.has(e.to), `${arm.id}: ${e.id}`);
      for (const id of reach(M, e.to, "out", (x) => !x.defines)) assert.ok(reached.has(id), `${arm.id}: ${e.id} -> ${id}`);
    }
  }
  const metabolism = convergence(M).find((x) => x.arm.id === "mi").reached;
  assert.ok(metabolism.has("h_mito"), "the metabolism arm has steps that end at the mitochondria hub");
});

test("the outside-the-anchor-review flag follows review_section for states and steps", () => {
  for (const n of kg.nodes) assert.equal(M.byId[n.id].knopman, n.review_section !== "beyond_review", n.id);
  for (const e of kg.edges) assert.equal(M.edges.find((x) => x.id === e.id).knopman, e.review_section !== "beyond_review", e.id);
  assert.ok(M.nodes.some((n) => !n.knopman) && M.edges.some((e) => !e.knopman));
});

test("a step in several arms lists all of them, and a hub step lists none", () => {
  const multi = kg.edges.filter((e) => e.arms && e.arms.length > 1);
  assert.ok(multi.length > 0);
  for (const e of multi) assert.ok(M.edges.find((x) => x.id === e.id).armIds.length > 1, e.id);
  for (const e of kg.edges.filter((x) => x.arm === "hub" && !(x.arms && x.arms.length))) assert.deepEqual(M.edges.find((x) => x.id === e.id).armIds, [], e.id);
});

test("each quote knows the steps that cite it, and the year falls back to the citation", () => {
  for (const q of M.quotes) assert.deepEqual([...q.steps].sort(), kg.edges.filter((e) => (e.evidence || []).includes(q.id)).map((e) => e.id).sort(), q.id);
  const k = clone();
  k.evidence[0].year = "Research"; k.evidence[0].cite = "Smith 2019, Nature";
  k.evidence[1].year = "Research"; k.evidence[1].cite = "No year here";
  const m = buildModel(k);
  assert.equal(m.quotes[0].year, 2019);
  assert.equal(m.quotes[1].year, null);
  assert.ok(M.quotes.every((q) => /^\d+$/.test(q.pmid)));
});

test("names such as constructor or toString are not states or arms", () => {
  for (const name of ["constructor", "toString", "__proto__", "hasOwnProperty"]) {
    assert.equal(M.byId[name], undefined, name);
    assert.equal(M.armById[name], undefined, name);
  }
});

test("no arm reaches the disease hub along causal steps, because the last link only defines it", () => {
  for (const { arm, reached } of convergence(M)) assert.ok(!reached.has(M.disease.id), arm.id);
  assert.ok(reach(M, "h_cog", "out").has(M.disease.id), "the defining link still joins cognitive decline to the disease on the map");
});

test("a step's own arm comes first in its arm list", () => {
  for (const e of kg.edges) {
    const m = M.edges.find((x) => x.id === e.id);
    if (m.arm) assert.equal(m.armIds[0], m.arm, e.id);
  }
});

test("each step carries the flags its facts call for", () => {
  for (const e of M.edges) {
    assert.deepEqual(e.flags, flagsOf(e), e.id);
    if (e.status === "C") assert.ok(e.flags.includes("Contested in the literature"), e.id);
    if (e.status === "P") assert.ok(e.flags.includes("Proposed, not yet established"), e.id);
    if (e.singleSource && !e.defines) assert.ok(e.flags.includes("Rests on a single quote"), e.id);
  }
  assert.ok(M.edges.some((e) => e.flags.length > 2));
});

test("the defining link is neither a cause nor an effect of the two states it joins", () => {
  const def = kg.edges.find((e) => e.relation === "defines");
  assert.ok(def);
  for (const n of M.nodes) {
    assert.equal(n.causeCount, kg.edges.filter((e) => e.target === n.id && e.relation === "causes").length, n.id);
    assert.equal(n.effectCount, kg.edges.filter((e) => e.source === n.id && e.relation === "causes").length, n.id);
  }
  assert.equal(M.byId[def.target].causeCount, 0);
  assert.equal(M.byId[def.source].effectCount, 0);
});

test("each therapy carries the quotes behind it, and every quote is reachable from a step or a therapy", () => {
  for (const t of kg.interventions) assert.deepEqual(M.therapies.find((x) => x.id === t.id).ev.map((q) => q.id), (t.evidence || []).filter((id) => M.quotes.some((q) => q.id === id)), t.id);
  assert.ok(M.quotes.every((q) => q.steps.length > 0 || q.therapies.length > 0));
  const shown = new Set([...M.edges.flatMap((e) => e.ev.map((q) => q.id)), ...M.therapies.flatMap((t) => t.ev.map((q) => q.id))]);
  assert.equal(shown.size, M.quotes.length);
});

test("the designs the open pull requests use are mapped to an evidence type", () => {
  const bad = structuredClone(kg);
  bad.evidence[0].design = "cell_biochemical";
  assert.equal(buildModel(bad).quotes[0].type, "Pharmacology or biochemistry");
});

test("each arm reports its steps, papers and steps from the review, as the review page does", () => {
  const live = { amyloid: [12, 23, 12], apoe: [32, 62, 14], clearance_vascular: [22, 23, 12], endolysosome: [26, 21, 16], metabolic_infection: [23, 19, 7], microglia: [29, 22, 23], synapse: [18, 28, 10], tau: [21, 28, 20] };
  for (const a of M.ARMS) {
    assert.deepEqual([a.steps, a.papers, a.fromReview], live[a.key], a.key);
    assert.equal(a.summary, kg.arms.find((x) => x.key === a.key).summary);
  }
});

test("the build facts the About page prints come from the data", () => {
  assert.equal(M.meta.disease.codes.MONDO, "MONDO:0004975");
  assert.equal(M.meta.anchor.pmid, "33986301");
  assert.equal(M.meta.built, kg.built);
});

test("a step with a deep dive carries its title, link and summary, and a link off the site fails loudly", () => {
  const deep = kg.edges.filter((e) => e.deep_dive);
  assert.ok(deep.length > 0, "main added the APOE4 to amyloid deep dive");
  for (const e of kg.edges) {
    const d = e.deep_dive;
    assert.deepEqual(M.edges.find((x) => x.id === e.id).deep, d ? { title: d.title, href: d.href, summary: d.summary } : null, e.id);
  }
  const bad = (href) => () => { const k = clone(); k.edges.find((e) => e.deep_dive).deep_dive.href = href; return buildModel(k); };
  for (const href of ["javascript:alert(1)", "https://example.org/x.html", "../x.html", "a/../../x.html", ""]) assert.throws(bad(href), /deep dive/, href);
});
