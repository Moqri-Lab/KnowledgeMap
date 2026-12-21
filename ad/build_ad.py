"""Build the Alzheimer disease mechanism map: ad/kg.json (+ ad/QUOTE_CHECK.md).
Inputs: ad/arms/*.json (one curated arm each), plus a subset of kg_prototype/apoe4 (already quote-checked).
Every quote is re-verified against the Europe PMC title/abstract (cached in ad/sources/abstracts.json).
Run:  python3 ad/build_ad.py            (add --offline to use only the cache)"""
import json, pathlib, re, sys, html, time, urllib.request, urllib.parse
D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path.insert(0, str(ROOT / 'kg_prototype'))
OFFLINE = '--offline' in sys.argv

HUBS = [
 ('h_abo', 'molecular', 'molecular', 'Soluble Abeta oligomers, increased'),
 ('h_ab', 'tissue', 'tissue', 'Abeta aggregation and plaque deposition'),
 ('h_tau', 'process', 'cell', 'Tau hyperphosphorylation, aggregation and spread'),
 ('h_infl', 'cell', 'cell', 'Microglial and astrocyte activation (neuroinflammation)'),
 ('h_lys', 'organelle', 'organelle', 'Endolysosomal and autophagy dysfunction'),
 ('h_lip', 'organelle', 'organelle', 'Brain cholesterol and lipid dysregulation'),
 ('h_bbb', 'tissue', 'tissue', 'Blood-brain barrier and cerebrovascular dysfunction'),
 ('h_mito', 'organelle', 'organelle', 'Mitochondrial dysfunction, glucose hypometabolism'),
 ('h_syn', 'cell', 'cell', 'Synaptic dysfunction and synapse loss'),
 ('h_neur', 'tissue', 'tissue', 'Neuronal loss and brain atrophy'),
 ('h_cog', 'phenotype', 'organism', 'Cognitive decline and dementia'),
 ('h_ad', 'disease', 'organism', 'Alzheimer disease'),
]
ARM_LABELS = {'amyloid': 'Amyloid', 'tau': 'Tau and networks', 'apoe': 'APOE and lipids',
  'synapse': 'Synapse, circuits, cholinergic', 'endolysosome': 'Endolysosome and autophagy',
  'microglia': 'Microglia and inflammation', 'clearance_vascular': 'Sleep, clearance, vascular',
  'metabolic_infection': 'Metabolism, infection, ageing'}

# ---- integration decisions, applied to every arm (kept here so they are reviewable)
# Same entity curated by two arms -> one node. Edges are rewired; evidence is kept.
ALIASES = {'mx_apoe4': 'ap_e4', 'ap_e4hom': 'ap_e4', 'el_v_psen1': 'am_psen1', 'mx_age': 'cv_age', 'mx_t2d': 'cv_dm'}
RELABEL = {'ap_e4': 'APOE e4 allele (rs429358), risk rises with dose; e4/e4 near-penetrant',
           'am_psen1': 'PSEN1 dominant mutations (gamma-secretase and lysosomal roles)',
           'cv_dm': 'Type 2 diabetes / insulin resistance'}
# Sign fixes. Convention: node labels name the changed state; '+' = source state promotes target state.
SIGN_FIX = {'ap_edg3': '+', 'el_e9': '+', 'el_e10': '+', 'el_e20': '+'}
# Steps that have their own in-depth literature report, embedded in the viewer under the graph.
DEEP_DIVES = {('ap_e4', 'h_ab'): {'title': 'Why APOE4 carriers have more amyloid', 'href': 'apoe4-amyloid-theory-map/index.html',
    'summary': 'The experimental literature on this one step, sorted by the route each paper points to: 461 relevant papers, 340 of them on one of eight routes, with the most cited studies on each.'}}

# ---- import the curated APOE4 graph (lipid/H5, tau, BBB, myelin arms; the FAD arm is owned by the amyloid curator)
APOE_MAP = {'n_v': 'ap_e4', 'n_lip': 'h_lip', 'n_lys': 'h_lys', 'n_ab': 'h_ab', 'n_nd': 'h_neur', 'n_ad': 'h_ad',
            'n_tau': 'h_tau', 'n_glio': 'h_infl', 'n_bbb': 'h_bbb'}
def import_apoe4():
    import score
    kg = score.load('apoe4')
    keep_chains = {'core', 'tau', 'bbb', 'myelin'}
    nid = lambda i: APOE_MAP.get(i, 'g_' + i[2:])
    nodes, edges, evs = [], [], {}
    for n in kg['nodes']:
        if n.get('chain') not in keep_chains or n['id'] in APOE_MAP and APOE_MAP[n['id']].startswith('h_'): continue
        m = dict(n); m['id'] = nid(n['id']); m['arm'] = 'apoe'; m['sub'] = n.get('chain')
        m['review_section'] = 'The critical molecules' if n['id'] == 'n_v' else 'beyond_review'
        m['origin'] = 'kg_prototype/apoe4'
        nodes.append(m)
    for e in kg['edges']:
        if e.get('chain') not in keep_chains: continue
        s, t = nid(e['source']), nid(e['target'])
        if t in ('h_ad', 'h_cog') and not s.startswith('h_'): continue   # no direct variant -> disease arrows
        if e['id'] == 'e6': continue                                       # replaced by h_neur -> h_cog -> h_ad
        m = {k: e[k] for k in ('sign', 'relation', 'status') if k in e}
        m.update(id='g_' + e['id'], source=s, target=t, evidence=['g_' + x for x in e.get('evidence', [])],
                 arm='apoe', sub=e.get('chain'), origin='kg_prototype/apoe4',
                 review_section='Dysfunctional proteostasis' if e['id'] == 'e2' else 'beyond_review')
        if e['id'] == 'e2': m['note'] = 'H5: APOE4 lipid build-up impairs late endosome/lysosome function (MecCog H5 hypothesis)'
        edges.append(m)
    used = {x for e in edges for x in e['evidence']}
    for ev in kg['evidence']:
        if 'g_' + ev['id'] in used:
            m = dict(ev); m['id'] = 'g_' + ev['id']; m['cited_by_review'] = False; evs[m['id']] = m
    tx = []
    for t in kg.get('interventions', []):
        m = dict(t); m['id'] = 'g_' + t['id']; m['acts_on'] = nid(t['acts_on']); m['evidence'] = ['g_' + x for x in t.get('evidence', [])]
        m['arm'] = 'amyloid'; tx.append(m)
        for x in t.get('evidence', []):
            src = next(v for v in kg['evidence'] if v['id'] == x); mm = dict(src); mm['id'] = 'g_' + x; evs[mm['id']] = mm
    return nodes, edges, list(evs.values()), tx

# ---- independent quote check
CACHE = D / 'sources' / 'abstracts.json'
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
def fetch(pmid):
    if cache.get(pmid) or OFFLINE: return cache.get(pmid)
    q = urllib.parse.quote(f'EXT_ID:{pmid} AND SRC:MED')
    url = f'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&resultType=core&format=json'
    for attempt in range(3):
        try:
            r = json.load(urllib.request.urlopen(url, timeout=30))['resultList']['result']
            cache[pmid] = {'title': r[0].get('title', ''), 'abstract': r[0].get('abstractText', ''),
                           'journal': (r[0].get('journalInfo') or {}).get('journal', {}).get('medlineAbbreviation', ''),
                           'year': r[0].get('pubYear', '')} if r else None
            if cache[pmid] is None: del cache[pmid]; time.sleep(2); continue
            return cache[pmid]
        except Exception: time.sleep(2)
    return None
def norm(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s or ''))
    s = s.replace(' ', ' ').replace(' ', ' ').replace('–', '-').replace('—', '-').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip().lower()
def verify(ev):
    rec = fetch(str(ev.get('pmid', '')).strip())
    if not rec: return 'no_record'
    q = norm(ev.get('quote')).rstrip('.')
    if len(q) < 20: return 'too_short'
    return 'ok' if q in norm(rec['title']) or q in norm(rec['abstract']) else 'mismatch'

def main():
    nodes = {h[0]: {'id': h[0], 'kind': h[1], 'scale': h[2], 'label': h[3], 'hub': True, 'arm': 'hub',
                    'review_section': 'Mechanisms/pathophysiology'} for h in HUBS}
    edges, evs, tx, arms = [], {}, [], []
    gn, ge, gv, gt = import_apoe4()
    for n in gn: nodes[n['id']] = n
    edges += ge; tx += gt
    for v in gv: evs[v['id']] = v
    for f in sorted((D / 'arms').glob('*.json')):
        a = json.loads(f.read_text()); key = a.get('arm') or f.stem
        arms.append({'key': key, 'label': ARM_LABELS.get(key, a.get('label', key)), 'summary': a.get('summary', '')})
        for n in a.get('nodes', []):
            if n['id'] in ALIASES:
                nodes.setdefault('_alias_notes', []); continue
            if n['id'] in nodes and nodes[n['id']].get('hub'): continue
            if n['id'] in nodes:  # same entity from two sources (e.g. ap_e4): keep first, merge context
                nodes[n['id']].setdefault('also_in', []).append(key); continue
            n['arm'] = key; nodes[n['id']] = n
        for e in a.get('edges', []):
            e['arm'] = key
            e['source'] = ALIASES.get(e['source'], e['source']); e['target'] = ALIASES.get(e['target'], e['target'])
            if e['id'] in SIGN_FIX and e.get('sign') != SIGN_FIX[e['id']]:
                e['sign_fixed_from'] = e.get('sign'); e['sign'] = SIGN_FIX[e['id']]
            edges.append(e)
        for v in a.get('evidence', []): evs[v['id']] = v
        for t in a.get('interventions', []):
            t['arm'] = key; t['acts_on'] = ALIASES.get(t.get('acts_on'), t.get('acts_on')); tx.append(t)
    nodes.pop('_alias_notes', None)
    short = json.loads((D / 'short_labels.json').read_text())
    for i, l in RELABEL.items():
        if i in nodes: nodes[i]['label'] = l
    for i, n in nodes.items():
        n['short'] = short.get(i) or n['label']
    if not any(a['key'] == 'apoe' for a in arms):
        arms.append({'key': 'apoe', 'label': ARM_LABELS['apoe'], 'summary': ''})
    edges.append({'id': 'h_def1', 'source': 'h_cog', 'target': 'h_ad', 'sign': '+', 'relation': 'defines',
                  'status': 'established', 'evidence': [], 'arm': 'hub', 'review_section': 'Clinical manifestations',
                  'note': 'Definitional: AD dementia is the clinical stage of the disease; not a causal claim.'})
    problems = []
    # quote check
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(fetch, sorted({str(v.get('pmid', '')).strip() for v in evs.values()})))
    status = {}
    for k, v in sorted(evs.items()):
        status[k] = verify(v); v['quote_check'] = status[k]
    CACHE.write_text(json.dumps(cache, indent=0, sort_keys=True))
    bad_ev = {k for k, s in status.items() if s != 'ok'}
    # merge duplicate edges (same source, target, sign)
    STATUS_RANK = {'proposed': 0, 'supported': 1, 'established': 2}
    merged = {}
    for e in edges:
        e['evidence'] = [x for x in e.get('evidence', []) if x in evs and x not in bad_ev]
        if e['source'] not in nodes or e['target'] not in nodes:
            problems.append(f"edge {e['id']} dropped: unknown endpoint {e['source']} -> {e['target']}"); continue
        sk, tk = nodes[e['source']]['kind'], nodes[e['target']]['kind']
        if sk in ('variant', 'exposure') and e['target'] in ('h_ad', 'h_cog'):
            problems.append(f"edge {e['id']} dropped: direct {sk} -> {e['target']} arrow"); continue
        if not e['evidence'] and e.get('relation') != 'defines':
            problems.append(f"edge {e['id']} dropped: no verified evidence"); continue
        key = (e['source'], e['target'], e.get('sign', '+'))
        if key in merged:
            m = merged[key]; m['evidence'] += [x for x in e['evidence'] if x not in m['evidence']]
            m.setdefault('arms', [m['arm']]); m['arms'] += [e['arm']] if e['arm'] not in m['arms'] else []
            m.setdefault('merged_ids', []).append(e['id'])
            old_s, new_s = m.get('status'), e.get('status')
            if old_s != new_s:
                if 'contested' in (old_s, new_s):
                    problems.append(f"edge {m['id']} merge: {old_s} vs {new_s} status conflict with {e['id']}, kept {old_s}")
                elif STATUS_RANK.get(new_s, -1) > STATUS_RANK.get(old_s, -1):
                    m['status'] = new_s
        else: merged[key] = e
    edges = list(merged.values())
    for e in edges:
        if (e['source'], e['target']) in DEEP_DIVES: e['deep_dive'] = DEEP_DIVES[(e['source'], e['target'])]
    # scope: every node must lie on a path from an upstream cause to h_ad
    fwd, rev = {}, {}
    for e in edges: fwd.setdefault(e['source'], []).append(e['target']); rev.setdefault(e['target'], []).append(e['source'])
    def clo(start, g):
        seen, q = set(start), list(start)
        while q:
            for y in g.get(q.pop(), []):
                if y not in seen: seen.add(y); q.append(y)
        return seen
    roots = [i for i, n in nodes.items() if n['kind'] in ('variant', 'exposure')]
    onpath = clo(roots, fwd) & clo(['h_ad'], rev)
    for i in list(nodes):
        if i not in onpath:
            problems.append(f"node {i} ({nodes[i]['label']}) dropped: not on a cause -> AD path"); del nodes[i]
    edges = [e for e in edges if e['source'] in nodes and e['target'] in nodes]
    tx = [t for t in tx if t.get('acts_on') in nodes]
    for t in tx: t['evidence'] = [x for x in t.get('evidence', []) if x in evs and x not in bad_ev]
    used = {x for e in edges for x in e['evidence']} | {x for t in tx for x in t['evidence']}
    evidence = [v for k, v in sorted(evs.items()) if k in used]
    kg = {'schema_version': '0.2-ad', 'built': time.strftime('%Y-%m-%d'),
          'disease': {'id': 'MONDO:0004975', 'label': 'Alzheimer disease',
                      'codes': {'MONDO': 'MONDO:0004975', 'ICD10': 'G30', 'OMIM': '104300', 'Orphanet': '238616',
                                'by_hand': ['OMIM'], 'source': 'copied from kg_prototype/apoe4 (EBI OLS4 MONDO xrefs, 2026-12-01)'}},
          'anchor_review': {'pmid': '33986301', 'pmcid': 'PMC8574196', 'cite': 'Knopman DS, Amieva H, Petersen RC, Chetelat G, Holtzman DM, et al. Alzheimer disease. Nat Rev Dis Primers 2021;7:33'},
          'arms': arms, 'nodes': list(nodes.values()), 'edges': edges, 'interventions': tx, 'evidence': evidence}
    (D / 'kg.json').write_text(json.dumps(kg, indent=1, ensure_ascii=False))
    # embed the data in the viewer so it works as a single file (published page, file://, GitHub download)
    page = (D / 'index.html').read_text()
    blob = json.dumps(kg, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    page = re.sub(r'<script id="kgdata" type="application/json">.*?</script>',
                  lambda m: '<script id="kgdata" type="application/json">' + blob + '</script>', page, count=1, flags=re.S)
    (D / 'index.html').write_text(page)
    lines = ['# Quote check', '', f"Built {kg['built']}. Every evidence quote was matched (case and whitespace insensitive, HTML stripped) "
             'against the Europe PMC title and abstract of its PMID.', '',
             f"- evidence items checked: {len(evidence)}", f"- verified: {sum(v['quote_check'] == 'ok' for v in evidence)}",
             f"- failed and excluded: {len(bad_ev)}", '', '## Excluded items', '']
    lines += [f"- {k} PMID {evs[k].get('pmid')} ({evs[k].get('cite')}): {status[k]}" for k in sorted(bad_ev)] or ['none']
    lines += ['', '## Structural problems (dropped)', ''] + ([f'- {p}' for p in problems] or ['none'])
    (D / 'QUOTE_CHECK.md').write_text('\n'.join(lines) + '\n')
    print(f"nodes {len(nodes)} edges {len(edges)} evidence {len(evidence)} interventions {len(tx)}; "
          f"quotes ok {sum(s == 'ok' for s in status.values())}/{len(status)}; problems {len(problems)}")
    for p in problems[:40]: print(' ', p)
main()
