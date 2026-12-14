// Turns kg.json (the build output) into the objects the pages draw and search. Pure: no DOM, no fetch.

export const SCALES = ["Cause", "Molecular", "Organelle", "Cell", "Tissue", "Clinical"];

// kg.json arm keys -> the short ids the stylesheet colours by (--a-am, --a-ta, ...)
const ARM_IDS = {
  amyloid: "am", tau: "ta", apoe: "ap", synapse: "sy",
  endolysosome: "el", microglia: "mg", clearance_vascular: "sv", metabolic_infection: "mi",
};
const ARM_BLURBS = {
  am: "APP processing, Aβ production and aggregation",
  ta: "Tau phosphorylation, seeding, spread and networks",
  ap: "APOE, cholesterol transport and glial lipid handling",
  sy: "Oligomer toxicity, synaptic and circuit failure",
  el: "Endosome trafficking, lysosomes and autophagy",
  mg: "TREM2, phagocytosis and neuroinflammation",
  sv: "Sleep, glymphatic clearance and the blood-brain barrier",
  mi: "Insulin signalling, mitochondria, infection and ageing",
};

export const STATUS = {
  E: { label: "Established", cls: "est" },
  S: { label: "Supported", cls: "sup" },
  P: { label: "Proposed", cls: "prop" },
  C: { label: "Contested", cls: "cont" },
};
const STATUS_KEYS = { established: "E", supported: "S", proposed: "P", contested: "C" };

// the evidence designs of kg.json, grouped into the six types a reader can filter by (a new design needs a line here, or buildModel and the tests fail)
export const ETYPES = [
  "Human genetics", "Clinical trial", "Human cohort or biomarker", "Postmortem",
  "Genetic model (animal or cell)", "Pharmacology or biochemistry",
];
const DESIGN_GROUP = {
  human_genetics: 0, mendelian_randomization: 0,
  clinical_trial: 1,
  human_observational: 2, human_biomarker: 2, patient_observation: 2,
  human_postmortem: 3,
  model_genetic: 4, cell_genetic: 4, rescue: 4,
  pharmacological: 5, biochemical: 5, cell_biochemical: 5,
};

export const STAGE = {
  approved: { label: "Approved", cls: "approved" },
  phase3_positive: { label: "Phase 3 positive", cls: "positive" },
  phase3_failed: { label: "Phase 3 failed", cls: "failed" },
  phase2: { label: "Phase 2", cls: "trial" },
  experimental: { label: "Experimental", cls: "trial" },
};

function column(n) {
  if (n.kind === "variant" || n.kind === "exposure") return 0;
  if (n.kind === "phenotype" || n.kind === "disease") return 5;
  const c = { protein: 1, molecular: 1, organelle: 2, cell: 3, tissue: 4 }[n.scale];
  if (c === undefined) throw new Error(`node ${n.id}: no map column for kind "${n.kind}", scale "${n.scale}"`);
  return c;
}
function nodeKind(n) {
  if (n.kind === "variant") return n.causal_class === "modifier" ? "p" : "g";
  return n.kind === "exposure" ? "n" : "s";
}
function evidenceType(design) {
  const g = DESIGN_GROUP[design];
  if (g === undefined) throw new Error(`unknown evidence design "${design}"`);
  return ETYPES[g];
}
function yearOf(ev) {
  const y = parseInt(ev.year, 10);
  if (y >= 1900 && y <= 2100) return y;
  const m = /\b(19|20)\d{2}\b/.exec(ev.cite || "");
  return m ? +m[0] : null;
}

// Observable facts about how thin a step's evidence is. These are counts of plain facts, not a score: the project
// keeps its scoring method out of this folder on purpose (see ad/README.md).
export function flagsOf(e) {
  if (e.defines) return [];
  const flags = [];
  if (e.singleSource) flags.push("Rests on a single quote");
  if (e.status === "C") flags.push("Contested in the literature");
  else if (e.status === "P") flags.push("Proposed, not yet established");
  const contradicting = e.ev.filter((p) => p.stance !== "supports").length;
  if (contradicting) flags.push(`${contradicting} contradicting quote${contradicting > 1 ? "s" : ""}`);
  if (!e.types.includes(ETYPES[0]) && !e.types.includes(ETYPES[1])) flags.push("No human genetic or trial evidence");
  if (e.types.length === 1) flags.push(`Only one evidence type (${e.types[0].toLowerCase()})`);
  return flags;
}

function signOf(e) {
  if (e.sign !== "+" && e.sign !== "-") throw new Error(`step ${e.id}: unknown sign "${e.sign}"`);
  return e.sign === "-" ? -1 : 1;
}

// a deep dive is a report page in this folder that the pages embed, so its link must stay inside the site
function deepOf(e) {
  const d = e.deep_dive;
  if (!d) return null;
  if (!d.title || !d.summary || !/^(?:[\w-]+\/)*[\w-]+\.html$/.test(d.href || "")) throw new Error(`step ${e.id}: a deep dive needs a title, a summary and a link to an .html page in this folder`);
  return { title: d.title, href: d.href, summary: d.summary };
}

export function buildModel(kg) {
  const arms = kg.arms.map((a) => {
    const id = ARM_IDS[a.key];
    if (!id) throw new Error(`arm "${a.key}" has no short id`);
    return { id, key: a.key, name: a.label, desc: ARM_BLURBS[id], summary: a.summary };
  });
  const armById = Object.assign(Object.create(null), Object.fromEntries(arms.map((a) => [a.id, a])));
  const armIdOf = (key) => {
    if (ARM_IDS[key]) return ARM_IDS[key];
    if (!key || key === "hub") return null; // a hub belongs to no single arm
    throw new Error(`unknown arm "${key}"`);
  };

  const nodes = kg.nodes.map((n) => ({
    id: n.id, label: n.label, short: n.short || n.label, scale: column(n), scaleName: n.scale,
    arm: armIdOf(n.arm), hub: n.hub === true, kind: nodeKind(n), causalClass: n.causal_class || "",
    knopman: n.review_section !== "beyond_review", in: [], out: [], arms: new Set(), therapies: [],
  }));
  const byId = Object.assign(Object.create(null), Object.fromEntries(nodes.map((n) => [n.id, n])));

  const evidence = kg.evidence.map((v) => ({
    id: v.id, pmid: String(v.pmid), cite: v.cite, year: yearOf(v), type: evidenceType(v.design), design: v.design,
    quote: v.quote, summary: v.summary || "", stance: v.agrees ? "supports" : "contradicts",
    verified: v.quote_check === "ok", steps: [], therapies: [],
  }));
  const evById = Object.assign(Object.create(null), Object.fromEntries(evidence.map((v) => [v.id, v])));

  const edges = kg.edges.map((e) => {
    const a = byId[e.source], b = byId[e.target];
    if (!a || !b) throw new Error(`step ${e.id}: unknown state ${a ? e.target : e.source}`);
    const ev = (e.evidence || []).map((id) => {
      if (!evById[id]) throw new Error(`step ${e.id}: unknown evidence ${id}`);
      evById[id].steps.push(e.id);
      return evById[id];
    });
    const armIds = [...new Set([e.arm, ...(e.arms || [])].map(armIdOf).filter(Boolean))]; // the step's own arm first
    const step = {
      id: e.id, from: e.source, to: e.target, arm: armIdOf(e.arm), armIds, status: STATUS_KEYS[e.status],
      sign: signOf(e), defines: e.relation === "defines", note: e.note || "",
      types: [...new Set(ev.map((p) => p.type))].sort((x, y) => ETYPES.indexOf(x) - ETYPES.indexOf(y)), ev,
      knopman: e.review_section !== "beyond_review", singleSource: ev.length === 1, deep: deepOf(e),
    };
    if (!step.status) throw new Error(`step ${e.id}: unknown status "${e.status}"`);
    step.flags = flagsOf(step);
    a.out.push(step);
    b.in.push(step);
    for (const arm of armIds) { a.arms.add(arm); b.arms.add(arm); }
    return step;
  });
  nodes.forEach((n) => {
    if (n.arm) n.arms.add(n.arm);
    n.arms = [...n.arms];
    n.causeCount = n.in.filter((e) => !e.defines).length;
    n.effectCount = n.out.filter((e) => !e.defines).length;
  });

  for (const a of arms) { // what the review page shows under each arm: steps, papers and how many steps come from the anchor review
    const own = edges.filter((e) => !e.defines && e.armIds.includes(a.id));
    a.steps = own.length;
    a.papers = new Set(own.flatMap((e) => e.ev.map((p) => p.pmid))).size;
    a.fromReview = own.filter((e) => e.knopman).length;
  }

  const therapies = kg.interventions.map((t) => {
    const target = byId[t.acts_on];
    if (!target) throw new Error(`therapy ${t.id}: unknown state ${t.acts_on}`);
    if (!STAGE[t.status]) throw new Error(`therapy ${t.id}: unknown status "${t.status}"`);
    for (const id of t.evidence || []) {
      if (!evById[id]) throw new Error(`therapy ${t.id}: unknown quote ${id}`);
      evById[id].therapies.push(t.id);
    }
    const th = {
      id: t.id, name: t.label, target: t.acts_on, mech: t.modality.replace(/_/g, " "), stage: t.status, arm: armIdOf(t.arm),
      outcome: [t.approval_ref, t.note].filter(Boolean).join(": "),
      ev: (t.evidence || []).map((id) => evById[id]),
    };
    target.therapies.push(th);
    return th;
  });

  const papers = new Set(evidence.map((v) => v.pmid));
  const disease = nodes.find((n) => n.kind === "s" && n.scale === 5 && /alzheimer/i.test(n.label)) || nodes.find((n) => n.scale === 5);
  return {
    ARMS: arms, SCALES, ETYPES, STATUS, STAGE, nodes, edges, quotes: evidence, therapies, byId, armById, disease,
    stats: {
      arms: arms.length, states: nodes.length, steps: edges.filter((e) => !e.defines).length, links: edges.length, quotes: evidence.length, papers: papers.size,
      therapies: therapies.length, thin: edges.filter((e) => e.status === "P" || e.status === "C").length,
      singleSource: edges.filter((e) => e.singleSource).length,
    },
    version: `built ${kg.built}`, schema: kg.schema_version,
    meta: { built: kg.built, anchor: kg.anchor_review, disease: kg.disease },
  };
}

const causal = (e) => !e.defines;

// for each arm, the states its steps end at or lead on to, following causal steps only (a hub in the set means the arm reaches that hub)
export function convergence(model) {
  return model.ARMS.map((a) => {
    const reached = new Set();
    for (const e of model.edges.filter((x) => x.armIds.includes(a.id))) {
      reached.add(e.to);
      reach(model, e.to, "out", causal).forEach((x) => reached.add(x));
    }
    return { arm: a, reached };
  });
}

// every state reachable from id by following steps forward ("out") or backward ("in"); id itself is not included
export function reach(model, id, dir, follow = () => true) {
  const seen = new Set(), stack = [id];
  while (stack.length) {
    for (const e of model.byId[stack.pop()][dir]) {
      if (!follow(e)) continue;
      const o = dir === "out" ? e.to : e.from;
      if (!seen.has(o)) { seen.add(o); stack.push(o); }
    }
  }
  seen.delete(id);
  return seen;
}
