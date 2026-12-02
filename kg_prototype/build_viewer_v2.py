"""Shared v0.2 viewer: inlines every <slug>/kg.json with schema_version 0.2 into viewer_v2.html.
Re-run after any kg.json changes:  python3 build_viewer_v2.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import score
D = pathlib.Path(__file__).parent
ASSOC = ('increases_risk', 'associated_with', 'associated with', 'increases risk')

def checks(kg):
    """Hard requirements every disease must meet before it can ship in the viewer."""
    bad = []
    # 1. disease codes are required: MONDO plus ICD-10, OMIM and Orphanet where one exists.
    c = (kg.get('disease') or {}).get('codes') or {}
    for k in ('MONDO', 'ICD10', 'OMIM'):
        if not c.get(k): bad.append('disease code ' + k + ' is missing (set disease_codes in kg_additions.json)')
    if not c.get('Orphanet') and 'Orphanet' not in (c.get('note') or ''):
        bad.append('no Orphanet code and no note saying why')
    if c.get('MONDO') and c['MONDO'] != kg['disease']['id']:
        bad.append('disease_codes.MONDO ' + c['MONDO'] + ' disagrees with disease.id ' + kg['disease']['id'])
    # 2a. every variant node must say what kind of cause it is, because the main-path rule depends on it
    for nd in kg['nodes']:
        if nd['kind'] == 'variant' and nd.get('causal_class') not in ('mendelian', 'risk_allele', 'modifier', 'somatic'):
            bad.append('variant node ' + nd['id'] + ' (' + nd.get('label', '') + ') has no causal_class'
                       + ' (set causal_class in kg_additions.json: mendelian, risk_allele, modifier or somatic)')
    # 2b. every variant node must say how common it is: a looked-up allele frequency, or a note saying why there is none
    for nd in kg['nodes']:
        if nd['kind'] != 'variant': continue
        c = nd.get('context') or {}
        if not (c.get('allele_freq') or c.get('frequency_note') or c.get('frequency')):
            bad.append('variant node ' + nd['id'] + ' (' + nd.get('label', '') + ') has no allele frequency and no frequency_note')
    # 2. no orphan nodes: every node needs at least one edge, and at least one that is not a bare risk association.
    deg, mech = {}, {}
    for n in kg['nodes']: deg[n['id']] = 0; mech[n['id']] = 0
    for e in kg['edges']:
        for x in (e['source'], e['target']):
            if x in deg:
                deg[x] += 1
                if (e.get('relation') or '').strip() not in ASSOC: mech[x] += 1
    # 3. scope: a node earns its place only by lying on a causal path from a variant to the disease or one of its
    #    phenotypes. Treatment complications, other-disease risks and nodes that exist only to dock a drug are out.
    fwd, rev = {}, {}
    for e in kg['edges']:
        if (e.get('relation') or '').strip() in ASSOC: continue
        fwd.setdefault(e['source'], []).append(e['target']); rev.setdefault(e['target'], []).append(e['source'])
    def closure(start, g):
        seen, q = set(start), list(start)
        while q:
            for y in g.get(q.pop(), []):
                if y not in seen: seen.add(y); q.append(y)
        return seen
    kinds = {n['id']: n['kind'] for n in kg['nodes']}
    onpath = (closure([i for i, k in kinds.items() if k == 'variant'], fwd)
              & closure([i for i, k in kinds.items() if k in ('disease', 'phenotype')], rev))
    for n in kg['nodes']:
        if n['id'] not in onpath:
            bad.append('node ' + n['id'] + ' (' + n.get('label', '') + ') is not on a path from a variant to the disease'
                       + ' (drop it with drop_nodes, or wire it into the chain)')
    for n in kg['nodes']:
        if not deg[n['id']]: bad.append('orphan node ' + n['id'] + ' (' + n.get('label', '') + ') has no edges')
        elif not mech[n['id']]: warn.append(kg['disease']['id'] + ' node ' + n['id'] + ' (' + n.get('label', '') + ') hangs off a risk association only; the viewer draws it dashed')
    return bad

fail, warn = [], []
order = ['hbb', 'cftr', 'pku', 'fh', 'gaucher', 'sma', 'apoe4']
slugs = order + sorted(p.name for p in D.iterdir() if p.is_dir() and p.name not in order)
data = []
for s in slugs:
    f = D / s / 'kg.json'
    if not f.exists(): continue
    try:
        kg = score.load(s)  # kg.json plus kg_additions.json overlay
        kg['_score'] = score.score(score.load(s), 'v10')  # single source of truth for the viewer
    except Exception as e:
        print('skip', s, e); continue
    if str(kg.get('schema_version')) != '0.2':
        print('skip', s, 'not v0.2'); continue
    for msg in checks(kg):
        fail.append(s + ': ' + msg)
    data.append({'slug': s, 'kg': kg})
    print('ok', s, len(kg.get('nodes', [])), 'nodes', len(kg.get('edges', [])), 'edges')
for m in warn: print('note:', m)
if fail:
    print('\nBUILD FAILED, ' + str(len(fail)) + ' problem(s):')
    for m in fail: print(' -', m)
    sys.exit(1)
tpl = open(D / 'viewer_v2_template.html').read()
open(D / 'viewer_v2.html', 'w').write(tpl.replace('/*__DATA__*/[]', json.dumps(data)))
