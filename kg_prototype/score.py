"""Solved-score calculator for v0.2 graphs. Rules: v02 (original), v03 (first tightening), v04 (calibrated), v05 (current: directness from evidence.perturbed_node; see SCHEMA.md).
Reads <slug>/kg.json plus the optional <slug>/kg_additions.json overlay; never writes kg.json.
Usage: python3 score.py   (prints the comparison table, writes scores.json)"""
import json, pathlib, collections, re
D = pathlib.Path(__file__).parent
SCALE = ['dna', 'rna', 'protein', 'molecular', 'organelle', 'cell', 'tissue', 'organism']
W02 = dict(rescue=1, model_genetic=1, cell_genetic=.9, clinical_trial=.9, human_genetics=.8, pharmacological=.7, biochemical=.6, patient_observation=.5)
W03 = dict(rescue=.8, model_genetic=.7, cell_genetic=.7, human_genetics=.6, clinical_trial=.6, pharmacological=.5, biochemical=.4, patient_observation=.3, review=.5)
CAP = {1: .5, 2: .75}
ASSOC = ('increases_risk', 'associated_with', 'associated with', 'increases risk')
THRESH = {'v02': .7, 'v03': .6, 'v04': .6, 'v05': .6, 'v06': .6, 'v07': .6, 'v08': .6, 'v09': .6, 'v10': .6}
NEW = ('v04', 'v05', 'v06', 'v07', 'v08', 'v09', 'v10')
GENOTYPE = re.compile(r'variant|allele|mutat|genotyp|delet|homozyg|heterozyg|polymorph|copy number|knock|transgen|\bFH\b', re.I)

def load(slug):
    kg = json.load(open(D / slug / 'kg.json'))
    f = D / slug / 'kg_additions.json'
    if f.exists():
        a = json.load(open(f)); kg['evidence'] = kg.get('evidence', []) + a.get('evidence', [])
        for ed in kg['edges']: ed['evidence'] = list(ed.get('evidence', [])) + a.get('attach', {}).get(ed['id'], [])
        for n in kg['nodes']: n['label'] = a.get('relabel', {}).get(n['id'], n['label'])
        for n in kg['nodes']:
            if n['id'] in a.get('label2', {}):
                h, sb = a['label2'][n['id']]
                if h: n['head'] = h
                n['sub'] = sb
        for n in kg['nodes']:                         # causal_class: mendelian | risk_allele | modifier | somatic, required on a variant node
            if n['id'] in a.get('causal_class', {}): n['causal_class'] = a['causal_class'][n['id']]
        if 'disease_codes' in a: kg['disease']['codes'] = a['disease_codes']
        if 'disease_id' in a: kg['disease']['id'] = a['disease_id']
        if 'disease_label' in a: kg['disease']['label'] = a['disease_label']
        kg['same_entity'] = a.get('same_entity', [])
        kg['interventions'] = kg.get('interventions', []) + a.get('interventions', [])
        for n in kg['nodes']:                         # node_context: cell type and other context, Cell Ontology ids looked up, never recalled
            c = a.get('node_context', {}).get(n['id'])
            if c:
                c = dict(c)
                # two shapes are in use for a sourced frequency: a frequency_evidence list, and flat
                # frequency_pmid / frequency_quote / frequency_cite fields. Normalise to the list.
                if c.get('frequency_pmid') and not c.get('frequency_evidence'):
                    pm = c['frequency_pmid']; pm = pm if isinstance(pm, list) else [pm]
                    q = c.get('frequency_quote') or {}
                    ev = []
                    for i in pm:
                        qs = q.get(str(i)) if isinstance(q, dict) else q
                        qs = qs if isinstance(qs, list) else ([qs] if qs else [])
                        ev.append(dict(pmid=str(i), cite=(c.get('frequency_cite') or ''), quote=' '.join(qs)))
                    c['frequency_evidence'] = ev
                n['context'] = dict(n.get('context') or {}, **c)
                for i in c.get('cell_type_ids') or []:
                    if i not in (n.get('xref') or []): n['xref'] = list(n.get('xref') or []) + [i]
        for e in kg['evidence']:                      # ev_system: the cell type or system the experiment was done in
            c = a.get('ev_system', {}).get(e['id'])
            if c: e['system'] = dict(e.get('system') or {}, **c)
        for t in kg['interventions']:                 # tx_evidence: attach new evidence to a therapy kg.json already has
            t['evidence'] = list(t.get('evidence', [])) + a.get('tx_evidence', {}).get(t['id'], [])
        for e in kg['evidence']:
            if e['id'] in a.get('effect', {}): e['effect'] = a['effect'][e['id']]
        for e in kg['evidence']:
            if e['id'] in a.get('perturbed', {}): e['perturbed_node'] = a['perturbed'][e['id']]
        for e in kg['edges']:                      # edge_fix: correct an edge's wiring without touching kg.json
            for k2, v2 in a.get('edge_fix', {}).get(e['id'], {}).items(): e[k2] = v2
        kg['edges'] = kg['edges'] + a.get('add_edges', [])
        drop = set(a.get('drop_nodes', []))        # scope rule: only the variant -> disease causal graph is kept
        if drop:
            kg['nodes'] = [n for n in kg['nodes'] if n['id'] not in drop]
            kg['edges'] = [e for e in kg['edges'] if e['source'] not in drop and e['target'] not in drop]
            kg['interventions'] = [t for t in kg.get('interventions', []) if t.get('acts_on') not in drop]
    return kg

# A human rescue in a patient is not the same claim as a human rescue in that patient's cells. The model field says
# which: a cell-culture token means cell level, but "cell transplant"/"stem cell" name an intervention given to people.
CELLY = re.compile(r'\b(h?ipsc|ips cells?|organoids?|fibroblasts?|lymphoblasts?|myoblasts?|myotubes?|keratinocytes?|cell lines?|in vitro|cultured|culture|cells)\b', re.I)
TRIALCELL = re.compile(r'(stem cell|cell transplant|cell transplantation|cell therapy|cell infusion|haematopoietic cell|hematopoietic cell)', re.I)

def level(e):
    """patient = measured in people; cell = measured in human cells; model = not human."""
    if nonhuman(e): return 'model'
    m = TRIALCELL.sub(' ', str((e.get('system') or {}).get('model') or ''))
    return 'cell' if CELLY.search(m) else 'patient'

def nonhuman(e):
    sp = (e.get('system') or {}).get('species') or ''
    return bool(sp) and 'human' not in sp.lower()

def correlative(e, rule='v04'):
    if e.get('directness') == 'correlative': return True
    if e.get('directness') == 'direct': return False
    p = (e.get('perturbation') or 'none').strip().lower()
    if e['design'] == 'patient_observation' and not (rule == 'v04' and GENOTYPE.search(p) and not p.startswith('none')): return True
    if e['design'] in ('human_genetics', 'review'): return False
    if rule == 'v04' and GENOTYPE.search(p) and not p.startswith('none'): return False  # comparing genotypes is an experiment
    return p.startswith('none') or p.startswith('natural')

def definitional(ed): return (ed.get('relation') or '').replace(' ', '_') == 'part_of'

def gap(N, ed):
    a, b = SCALE.index(N[ed['source']].get('scale', 'molecular')), SCALE.index(N[ed['target']].get('scale', 'molecular'))
    return max(0, b - max(a, 2))

def score(kg, rule):
    sel = rule
    if rule in ('v06', 'v07', 'v08', 'v09', 'v10'): rule = 'v05'  # v06/v07 = v05 weights; they differ in path choice and in what counts as a rescue
    ev = {e['id']: e for e in kg.get('evidence', [])}
    N = {n['id']: n for n in kg['nodes']}
    # v04: a therapy's rescue or trial items are direct evidence for the steps leaving the node it acts on
    tx_items = collections.defaultdict(set)
    if rule in NEW:
        for t in kg.get('interventions', []):
            for i in t.get('evidence', []):
                if i in ev and ev[i]['design'] in ('rescue', 'clinical_trial'): tx_items[t['acts_on']].add(i)
    parents = collections.defaultdict(set)
    for ed in kg['edges']:
        if (ed.get('relation') or '') not in ASSOC: parents[ed['target']].add(ed['source'])
    def ancestors(x, seen=None):
        seen = set() if seen is None else seen
        for p in parents[x]:
            if p not in seen: seen.add(p); ancestors(p, seen)
        return seen
    anc = {n: ancestors(n) for n in N}
    # a protein state made directly from a variant is the same experiment as the variant (genotype -> its own product)
    equiv = collections.defaultdict(set)
    for ed in kg['edges']:
        if N[ed['source']]['kind'] == 'variant' and N[ed['target']].get('scale') in ('protein', 'rna'): equiv[ed['target']].add(ed['source'])
    for x, y in kg.get('same_entity', []): equiv[x].add(y); equiv[y].add(x)  # e.g. LDL receptor and its clearance activity
    sup, info = {}, {}
    for ed in kg['edges']:
        own = list(dict.fromkeys(i for i in ed.get('evidence', []) if i in ev))
        direct_tx = tx_items.get(ed['source'], set())
        ids = own + sorted(i for i in direct_tx if i not in own)
        items = [ev[i] for i in ids]
        ag = [e for e in items if e.get('agrees') is not False]; ds = [e for e in items if e.get('agrees') is False]
        if rule != 'v02':
            rv = [e for e in ag if e['design'] == 'review']; ag = [e for e in ag if e['design'] != 'review'] + rv[:1]
        def rel(e):
            if e['id'] in direct_tx: return 'direct'
            P = e.get('perturbed_node')
            if P is None or e['design'] == 'review': return None
            if P == 'none': return 'correlative'
            if P == ed['source'] or P in equiv.get(ed['source'], ()): return 'direct'
            if P in anc.get(ed['source'], ()): return 'upstream'
            return 'indirect'
        def w(e):
            if rule == 'v05' and rel(e) is not None:
                return W03.get(e['design'], .3) * (.8 if nonhuman(e) else 1) * (1 if rel(e) == 'direct' else .5)
            if rule == 'v02': return W02.get(e['design'], .5) * (.8 if nonhuman(e) else 1)
            x = W03.get(e['design'], .3) * (.8 if nonhuman(e) else 1)
            if correlative(e, rule): x *= .5
            ind = e['id'] in ed.get('indirect', []) or e.get('directness') == 'indirect' or (e.get('directness') != 'direct' and e['design'] == 'clinical_trial' and not (rule in NEW and e['id'] in direct_tx))
            return x * (.5 if ind else 1)
        p = n = 1
        for e in ag: p *= 1 - w(e)
        for e in ds: n *= 1 - w(e)
        s = (1 - p) - .5 * (1 - n)
        g = gap(N, ed); human_rescue = any(not nonhuman(e) and (e['design'] == 'rescue' or e['id'] in direct_tx) and (rule != 'v05' or rel(e) in (None, 'direct')) for e in ag)
        if rule != 'v02':
            papers = len({e.get('pmid') or e['id'] for e in ag})
            s = min(s, CAP.get(papers, 1.0)) if papers else 0
            if not (rule in NEW and human_rescue):
                s = min(s, 1 - .15 * max(0, g - 1)) if sel == 'v10' else s * .85 ** max(0, g - 1)
            if definitional(ed): s = 1.0
        sup[ed['id']] = round(max(0, s), 2)
        info[ed['id']] = dict(blackbox=g >= 2 and not definitional(ed), human_rescue=human_rescue, gap=g, definitional=definitional(ed),
                              papers=len({e.get('pmid') or e['id'] for e in ag}), via_therapy=[i for i in direct_tx if i not in own],
                              items={e['id']: dict(w=round(w(e), 3), rel=(rel(e) if rule == 'v05' else None)) for e in ag + ds})
    out = collections.defaultdict(list)
    for ed in kg['edges']: out[ed['source']].append(ed)
    starts = [n['id'] for n in kg['nodes'] if n['kind'] == 'variant']
    ends = {n['id'] for n in kg['nodes'] if n['kind'] == 'disease'}
    best = (0, [])
    def nbb(path): return sum(1 for e in path if info[e['id']]['blackbox'])
    acts = {t.get('acts_on') for t in kg.get('interventions', [])}
    def has_tx(path):  # a route a therapy actually acts on beats an equally scored route nothing touches
        return any(x in acts for e in path for x in (e['source'], e['target']))
    def key(m, path): return (round(m / .05), has_tx(path), len(path), m, resc(path)) if sel in ('v06', 'v07', 'v08', 'v09', 'v10') else (m, resc(path))
    # v08 main-path rule: among routes close to the best score, a route from a variant that causes the disease on its
    # own, and a route through the node where the variants converge, outrank a slightly better evidenced side route.
    parents_m = collections.defaultdict(set)
    for ed in kg['edges']:
        if (ed.get('relation') or '') not in ASSOC: parents_m[ed['target']].add(ed['source'])
    def vanc(x, seen=None):
        seen = set() if seen is None else seen
        for q in parents_m[x]:
            if q not in seen: seen.add(q); vanc(q, seen)
        return seen
    VKIND = {n['id']: n['kind'] for n in kg['nodes']}
    nvar = {n['id']: len([y for y in vanc(n['id']) if VKIND.get(y) == 'variant']) for n in kg['nodes']}
    CONV = max(kg['nodes'], key=lambda n: (nvar[n['id']], n['kind'] != 'disease'))['id'] if kg['nodes'] else None
    if CONV is not None and nvar.get(CONV, 0) < 2: CONV = None   # a single variant: nothing converges
    # how much a route's starting variant counts as the cause: an inherited variant that causes the disease on its
    # own first, then an acquired event that is genuinely the causing step in its own lineage (TSC's second hit),
    # then a risk allele, then a modifier. This only orders routes; it says nothing about the solved test, which
    # asks for human evidence by design and so never credits a somatic step as germline human genetics.
    CCRANK = dict(mendelian=3, somatic=2, risk_allele=1, modifier=0)
    def key8(m, path):
        mend = CCRANK.get(N[path[0]['source']].get('causal_class'), 0)
        conv = CONV is not None and CONV in {x for e in path for x in (e['source'], e['target'])}
        return (mend, conv) + key(m, path)
    def corrective(e):
        if sel not in ('v06', 'v07', 'v08', 'v09', 'v10'): return True
        if e.get('effect') == 'attenuates': return False
        # v07: a corrective rescue only licenses "solved" if it was done in the disease's own system (human), not only in a model
        if sel not in ('v07', 'v08', 'v09', 'v10'): return True
        # v09: a correction shown only in the patient's cells is not a correction of the disease
        return level(e) == 'patient' if sel in ('v09', 'v10') else not nonhuman(e)
    def protective(i, path):
        # v07: a human allele that spares the phenotype is nature's own corrective experiment, provided it changes a
        # state downstream of the variant (a protective allele of the same gene is not a reversal of the mechanism)
        e = ev[i]
        if sel not in ('v07', 'v08', 'v09', 'v10') or e['design'] != 'human_genetics' or e.get('effect') != 'corrects' or nonhuman(e): return False
        P = e.get('perturbed_node')
        return bool(P) and P != 'none' and P != path[0]['source'] and any(P in (ed['source'], ed['target']) for ed in path)
    def resc(path): return any((ev[i]['design'] == 'rescue' and ev[i].get('agrees') is not False and corrective(ev[i])) or protective(i, path)
                               for e in path for i in e.get('evidence', []) if i in ev)
    REPAIR = {'enzyme_replacement', 'protein_replacement', 'gene_addition', 'gene_editing', 'aso', 'sirna',
              'splice_modifier', 'corrector_potentiator', 'cofactor_product_replacement', 'cell_therapy',
              'chaperone', 'organ_replacement'}
    def acts_at(e, at):
        """the node a corrective item speaks about: the therapy's target, else the state it perturbed"""
        P = e.get('perturbed_node')
        return at or (P if P and P != 'none' else None)
    def licence(pth):
        """v09: what licenses 'solved'. A correction in patients does it alone. A correction shown only in the
        patient's own cells does it only where correcting that same state in people also changes the disease --
        which is the whole claim of a solved mechanism, and is not satisfied by a therapy acting somewhere else."""
        pn0 = {x for e2 in pth for x in (e2['source'], e2['target'])}
        items = [(ev[i], None, None) for e2 in pth for i in e2.get('evidence', []) if i in ev]
        items += [(ev[i], t['acts_on'], t) for t in kg.get('interventions', []) if t.get('acts_on') in pn0
                  for i in t.get('evidence', []) if i in ev]
        items = [(e2, at, t) for e2, at, t in items if e2.get('agrees') is not False and e2['design'] in ('rescue', 'clinical_trial')]
        if any(e2.get('effect') == 'corrects' and level(e2) == 'patient' for e2, _, _ in items): return True
        # a protective human allele is nature's own experiment in people, so it licenses like a patient-level correction
        if any(protective(i, pth) for e2 in pth for i in e2.get('evidence', []) if i in ev): return True
        cell = {acts_at(e2, at) for e2, at, _ in items if e2.get('effect') == 'corrects' and level(e2) == 'cell'}
        # the patient-level partner must act on the broken state itself: either the trial measured that state, or
        # the therapy is one that supplies or repairs it. Otherwise a drug aimed downstream, whose action on the
        # state is known only from a dish, would license a dish correction -- which is the thing being tested.
        pat = {acts_at(e2, at) for e2, at, t in items if level(e2) == 'patient' and e2.get('effect') in ('corrects', 'attenuates')
               and (t is None or (t.get('modality') in REPAIR and e2.get('perturbed_node') in (None, 'none', t.get('acts_on'))))}
        return bool({x for x in cell if x} & {x for x in pat if x} & pn0)
    allp = []
    def dfs(node, m, path, seen):
        nonlocal best
        if node in ends and path:
            allp.append((m, list(path)))
            if not best[1] or key(m, path) > key(best[0], best[1]): best = (m, list(path))
        for e in out[node]:
            if e['target'] in seen or e['sign'] == '-': continue
            if rule in NEW and (e.get('relation') or '') in ASSOC: continue  # an association is not a mechanism step
            seen.add(e['target']); path.append(e); dfs(e['target'], min(m, sup[e['id']]), path, seen); path.pop(); seen.discard(e['target'])
    for s0 in starts: dfs(s0, 1, [], {s0})
    chain, path = best
    best_ev = list(path)                      # the best evidenced route, whatever the main-path rule then prefers
    if sel in ('v08', 'v09', 'v10') and allp:
        top = max(m for m, _ in allp)
        near = [(m, pth) for m, pth in allp if m >= top - .10 + 1e-9]
        chain, path = max(near, key=lambda mp: key8(*mp))
    pn = {x for e in path for x in (e['source'], e['target'])}
    tx = [t for t in kg.get('interventions', []) if t.get('acts_on') in pn and any(i in ev and ev[i].get('agrees') is not False and ev[i]['design'] in ('rescue', 'clinical_trial') and corrective(ev[i]) for i in t.get('evidence', []))]
    rescue = licence(path) if sel in ('v09', 'v10') else (resc(path) or bool(tx))
    human = any(i in ev and ev[i]['design'] in ('human_genetics', 'clinical_trial') and ev[i].get('agrees') is not False for e in path for i in e.get('evidence', [])) or \
            any(ev[i]['design'] == 'clinical_trial' for t in tx for i in t.get('evidence', []) if i in ev)
    solved = chain >= THRESH[rule] and rescue and (rule == 'v02' or human)
    weakest = min(path, key=lambda e: (sup[e['id']], definitional(e))) if path else None

    def detail(m, pth):
        """One route from a variant to the disease, with the evidence behind it broken out by design."""
        ids, seen_i = [], set()
        for ed in pth:
            for i in list(ed.get('evidence', [])) + info[ed['id']]['via_therapy']:
                if i in ev and i not in seen_i: seen_i.add(i); ids.append(i)
        ag = [ev[i] for i in ids if ev[i].get('agrees') is not False]
        dis = [ev[i] for i in ids if ev[i].get('agrees') is False]
        mix = collections.Counter((e['design'], 'human' if not nonhuman(e) else 'model') for e in ag)
        wk = min(pth, key=lambda e: (sup[e['id']], definitional(e)))
        wi = info[wk['id']]
        pn2 = {x for ed in pth for x in (ed['source'], ed['target'])}
        txp = [t for t in kg.get('interventions', []) if t.get('acts_on') in pn2 and any(
            i in ev and ev[i].get('agrees') is not False and ev[i]['design'] in ('rescue', 'clinical_trial') and corrective(ev[i])
            for i in t.get('evidence', []))]
        hum = any(e['design'] in ('human_genetics', 'clinical_trial') for e in ag)
        rsc = licence(pth) if sel in ('v09', 'v10') else (resc(pth) or bool(txp))
        # what would raise this route's floor: always about its weakest step
        wants = []
        if wi['papers'] < 3: wants.append('a ' + ('second' if wi['papers'] == 1 else 'third') + ' independent paper on the weakest step')
        if not any((d.get('rel') if rule == 'v05' else None) == 'direct' for d in wi['items'].values()):
            wants.append('an experiment that perturbs ' + N[wk['source']]['label'] + ' itself and reads out ' + N[wk['target']]['label'])
        if wi['blackbox']: wants.append('the intermediate states between ' + N[wk['source']]['label'] + ' and ' + N[wk['target']]['label'])
        if not rsc: wants.append('a rescue that corrects the state, in patients or human cells')
        elif not hum: wants.append('human evidence on this route (it rests on models)')
        return dict(edges=[e['id'] for e in pth], nodes=[pth[0]['source']] + [e['target'] for e in pth],
                    score=m, steps=len(pth), start=N[pth[0]['source']]['label'], end=N[pth[-1]['target']]['label'],
                    weakest_id=wk['id'], weakest=N[wk['source']]['label'] + ' -> ' + N[wk['target']]['label'],
                    papers=len({e.get('pmid') or e['id'] for e in ag}), disagree=len(dis), human=hum, rescue=rsc,
                    mix=[[d, sp, c] for (d, sp), c in sorted(mix.items(), key=lambda kv: -kv[1])],
                    blackbox=sum(1 for e in pth if info[e['id']]['blackbox']),
                    solved=m >= THRESH[rule] and rsc and (rule == 'v02' or hum),
                    best=[e['id'] for e in pth] == [e['id'] for e in path],
                    best_evidenced=[e['id'] for e in pth] == [e['id'] for e in best_ev],
                    raise_it=wants[:2])
    seen_p, routes = set(), []
    for m, pth in sorted(allp, key=lambda x: key(x[0], x[1]), reverse=True):
        k = tuple(e['id'] for e in pth)
        if k in seen_p: continue
        seen_p.add(k); routes.append(detail(m, pth))
        if len(routes) >= 60: break
    routes.sort(key=lambda r: (not r['best'], not r['best_evidenced'], -r['score'], r['steps']))  # list them by confidence, the chosen path first on a tie
    # --- how much does each drug address the disease? reach upstream x degree of correction x evidence strength
    phen = [n['id'] for n in kg['nodes'] if n['kind'] == 'phenotype'] or [n['id'] for n in kg['nodes'] if n['kind'] == 'disease']
    mech = [e for e in kg['edges'] if (e.get('relation') or '') not in ASSOC]
    f2 = collections.defaultdict(list)
    for e in mech: f2[e['source']].append(e['target'])
    def reach_from(x):
        seen, q = {x}, [x]
        while q:
            for y in f2[q.pop()]:
                if y not in seen: seen.add(y); q.append(y)
        return seen
    allreach = set().union(*[reach_from(n['id']) for n in kg['nodes'] if n['kind'] == 'variant']) or set()
    total_ph = [x for x in phen if x in allreach] or phen
    EFF = {('corrects', True): (1.0, 'corrects the state in patients'), ('corrects', False): (.6, 'corrects it, but only in a model'),
           ('attenuates', True): (.5, 'attenuates it in patients, does not normalise it'), ('attenuates', False): (.35, 'attenuates it in a model'),
           ('none', True): (.15, 'the trial showed no benefit'), ('none', False): (.15, 'no benefit in the model')}
    AVAIL = {'withdrawn': (.5, 'withdrawn from the market'), 'contested': (.7, 'its benefit is contested'), 'refuted': (.4, 'the benefit was not confirmed')}
    EFF_KEYS = ('corrects', 'attenuates', 'none')
    drugs = []
    for t in kg.get('interventions', []):
        items = [ev[i] for i in t.get('evidence', []) if i in ev and ev[i].get('agrees') is not False]
        dn = reach_from(t['acts_on'])
        cov = [x for x in total_ph if x in dn]
        ph_cov = len(cov) / len(total_ph) if total_ph else 0
        hit = [r for r in routes if any(x in dn for x in r['nodes'])]
        path_cov = len(hit) / len(routes) if routes else 0
        reach = round((ph_cov + path_cov) / 2, 3)
        best, why_c, labelled = .3, 'no trial or rescue evidence attached, only mechanism', False
        for e in items:
            if e['design'] not in ('rescue', 'clinical_trial', 'pharmacological'): continue
            if e.get('effect') in EFF_KEYS:
                v, w2 = EFF[(e['effect'], not nonhuman(e))]; labelled = True
                if e['effect'] == 'corrects' and not nonhuman(e) and e['design'] != 'clinical_trial':
                    v, w2 = .8, 'corrects the state, shown in human cells or in a handful of patients rather than a trial'
            elif e['design'] == 'clinical_trial' and not nonhuman(e):
                v, w2 = .5, 'a human trial, but the curation does not say how far it corrects the state'
            elif e['design'] == 'rescue':
                v, w2 = (.6, 'a rescue, degree not labelled') if nonhuman(e) else (.8, 'a rescue in patients or human cells, degree not labelled')
            else: continue
            if v > best or (v == best and not labelled): best, why_c = v, w2
        pr = 1.0
        for e in items: pr *= 1 - W03.get(e['design'], .3) * (.8 if nonhuman(e) else 1)
        papers = len({e.get('pmid') or e['id'] for e in items})
        strength = round(min(1 - pr, CAP.get(papers, 1.0)) if papers else 0, 2)
        av, why_av = AVAIL.get((t.get('status') or '').lower(), (1.0, ''))
        sc = round(reach * best * strength * av, 2)
        band = 'addresses the mechanism near its root' if sc >= .55 else ('partial' if sc >= .3 else 'downstream or thinly evidenced')
        drugs.append(dict(id=t['id'], label=t.get('label'), acts_on=t['acts_on'], modality=t.get('modality'), status=t.get('status'),
                          score=sc, reach=reach, correction=best, strength=strength, papers=papers, band=band,
                          covers=[N[x]['label'] for x in cov], misses=[N[x]['label'] for x in total_ph if x not in dn],
                          routes_hit=len(hit), routes_total=len(routes), labelled=labelled, why_correction=why_c, avail=av, why_avail=why_av,
                          designs=[[d, c] for d, c in collections.Counter(
                              (('human ' if not nonhuman(e) else 'model ') + e['design']) for e in items).most_common()]))
    drugs.sort(key=lambda d: -d['score'])

    # --- variant provenance: whose colour each node and edge carries.
    # A node is owned by every variant that can reach it through mechanism edges; one owner means that
    # variant's own colour, two or more means the routes have merged and the shared colour takes over.
    vorder = [n['id'] for n in kg['nodes'] if n['kind'] == 'variant']
    vown = collections.defaultdict(set)
    for v in vorder:
        for x in sorted(reach_from(v)): vown[x].add(v)
    node_var = {x: sorted(s2, key=vorder.index) for x, s2 in vown.items()}
    edge_var = {e['id']: node_var.get(e['source'], []) for e in kg['edges']}

    return dict(support=sup, info=info, routes=routes, drugs=drugs,
                variants=vorder, node_var=node_var, edge_var=edge_var, chain=chain, solved=solved, rescue=rescue, human=human, path=[e['id'] for e in path],
                best_evidenced_path=[e['id'] for e in best_ev],
                main_rule=dict(convergence=CONV, variants_at_convergence=nvar.get(CONV, 0),
                               start_class=(N[path[0]['source']].get('causal_class') if path else None),
                               differs=[e['id'] for e in best_ev] != [e['id'] for e in path],
                               best_evidenced_score=(max(m for m, _ in allp) if allp else 0)), tx=[t['id'] for t in tx],
                weakest_id=(weakest['id'] if weakest else None),
                blackbox=[f"{N[e['source']]['label']} -> {N[e['target']]['label']}" for e in path if info[e['id']]['blackbox']],
                weakest=(f"{N[weakest['source']]['label']} -> {N[weakest['target']]['label']}" if weakest else None))

def slugs():
    for f in sorted(D.glob('*/kg.json')):
        try: kg = json.load(open(f))
        except Exception: continue
        if str(kg.get('schema_version')) == '0.2': yield f.parent.name

if __name__ == '__main__':
    res = {}
    print(f"{'disease':10}{'v02':>6}{'v03':>6}{'v04':>6}{'v05':>6}  solved v02/v03/v04/v05  black-box; weakest (v05)")
    for s in slugs():
        r = {k: score(load(s) if k != 'v02' else json.load(open(D / s / 'kg.json')), k) for k in ('v02', 'v03', 'v04', 'v05')}
        res[s] = r; y = lambda k: 'Y' if r[k]['solved'] else 'n'
        print(f"{s:10}{r['v02']['chain']:6.2f}{r['v03']['chain']:6.2f}{r['v04']['chain']:6.2f}{r['v05']['chain']:6.2f}  {y('v02')}/{y('v03')}/{y('v04')}/{y('v05')}  {len(r['v05']['blackbox'])}; {r['v05']['weakest']}")
    json.dump(res, open(D / 'scores.json', 'w'), indent=1)
