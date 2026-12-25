#!/usr/bin/env python3
"""The strongest supporting paper of each route, picked by two readers.
  python3 gate/build_strongest.py prep    -> strongest/groups.json and strongest/input_N.md (run after apoe4_gate/build_map.py)
  python3 gate/build_strongest.py apply   -> apoe4_gate/map/layers/strongest.json, from strongest/pick2_N.json (then run build_map.py again)
A group is one row of the table and one route. Its candidates are the papers on the map that support that route. A group with one candidate needs no reader."""
import json, os, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(ROOT, 'strongest'); M = os.path.join(ROOT, 'apoe4_gate', 'map')
FOLDER = {'APPAB': 'app', 'APOE4': 'apoe4'}; PARTS = [['PSEN1', 'PSEN2', 'SORL1', 'ABCA7', 'CLU'], ['APP', 'APPAB', 'APOE4', 'TREM2'], ['BIN1'], ['CD33']]   # one list per reading; a gene added later gets its own
def groups():
    h = open(os.path.join(M, 'index.html'), encoding='utf-8').read(); G, _ = json.JSONDecoder().raw_decode(h, h.index('const GENES = ') + 14); out = []
    for g, d in G.items():
        OUT = {r for gr in d['groups'] if len(gr) > 2 and gr[2] for r in gr[1]}; TH = [t[0] for t in d['theories']]; by = {}
        for p in d['P']:
            if p[17] == 0 and p[10] not in OUT and p[10] < len(TH) - 1: by.setdefault(p[10], []).append(p)
        for r, ps in sorted(by.items()):
            out.append({'id': '%s|%d' % (g, r), 'row': g, 'route': TH[r], 'claim': d['claims'][d['tkeys'][r]], 'pmids': [str(p[0]) for p in sorted(ps, key=lambda p: (p[2], int(p[0])))]})
    return out
if sys.argv[1] == 'prep':
    GR = groups(); json.dump(GR, open(os.path.join(W, 'groups.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for n, rows in enumerate(PARTS):
        t = []
        for g in GR:
            if g['row'] not in rows or len(g['pmids']) < 2: continue
            e = json.load(open(os.path.join(ROOT, FOLDER.get(g['row'], g['row'].lower()) + '_gate', 'entry.json'))); K = {str(r['pmid']): r for r in (e['kept'] if isinstance(e, dict) else e)}
            t.append('# GROUP %s\nRow: %s. Route: %s.\nClaim: %s\nCandidates: %d\n' % (g['id'], g['row'], g['route'], g['claim'], len(g['pmids'])))
            for p in g['pmids']:
                r = K[p]; t.append('## PMID %s — %s %s, %s\nTitle: %s\nAbstract: %s\n' % (p, r['first'], r['year'], r['journal'], r['title'], r.get('abstract') or '(no abstract)'))
        open(os.path.join(W, 'input_%d.md' % n), 'w', encoding='utf-8').write('\n'.join(t)); print('part', n, sum(x.startswith('# GROUP') for x in t), 'groups', sum(x.startswith('## PMID') for x in t), 'papers')
else:
    GR = {g['id']: g for g in json.load(open(os.path.join(W, 'groups.json')))}; out = {}
    P = {x['group']: x for f in sorted(glob.glob(os.path.join(W, 'pick2_*.json'))) for x in json.load(open(f))}
    for i, g in GR.items():
        if len(g['pmids']) == 1: out[i] = {'pmid': g['pmids'][0], 'why': 'The only paper on the map that supports this route.', 'candidates': 1}; continue
        x = P[i]; assert str(x['pmid']) in g['pmids'], (i, x['pmid'])
        out[i] = {'pmid': str(x['pmid']), 'why': x['why'], 'candidates': len(g['pmids'])}
    json.dump(out, open(os.path.join(M, 'layers', 'strongest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(out), 'groups written')
