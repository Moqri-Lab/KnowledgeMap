#!/usr/bin/env python3
"""Build a gene's tau column for the map from the second reader's calls.

    python3 gate/build_tau.py GENE

Reads <gene>_tau_gate/entry.json, excluded_journal.json and reader2_*.json (the second reader's calls, which stand).
Writes apoe4_gate/map/layers/tau_<GENE>.json (what the page shows) and
apoe4_gate/map/data/<gene>_tau_candidates_screened.csv (every paper read, with its calls).

A paper counts in the column under the same conditions as on the amyloid routes: it is direct, it measures tau itself
(phosphorylation, aggregation or spread), its verdict on the claim is supports or contradicts, and it examines a specific
change to the gene (rules.changes on the reader's `mutation` field). A drug or antibody that activates the protein is not
a change to the gene, so such papers are listed in the table and not counted."""
import csv, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rules
g = sys.argv[1].upper(); H = os.path.join(rules.ROOT, g.lower() + '_tau_gate'); M = os.path.join(rules.ROOT, 'apoe4_gate', 'map')
E = json.load(open(os.path.join(H, 'entry.json'))); JX = {x['pmid'] for x in json.load(open(os.path.join(H, 'excluded_journal.json')))['excluded']}
K = {r['pmid']: r for r in E['kept'] if r['pmid'] not in JX}
R = {str(x['pmid']): x for f in sorted(glob.glob(os.path.join(H, 'reader2_*.json'))) for x in json.load(open(f))}
R = {p: x for p, x in R.items() if p in K}; assert set(R) == set(K), set(R) ^ set(K)
STEPS = ['Phosphorylation', 'Aggregation', 'Spread']; DRUG = r'agonist|antibod|drug|compound'
def counted(x):
    ch = [] if re.search(DRUG, x['mutation'], re.I) else rules.changes(x['mutation'])   # stricter than the amyloid lists: any drug in the experiment leaves the paper out (kept so by the lab head, 25 December 2026)
    if g == 'APOE4': ch = ['ε4 against ε3 or ε2'] if 'ε4 against ε3 or ε2' in x['mutation'] else []   # as in the amyloid list: the readers write this phrase when the abstract compares the forms
    return x['call'] == 'direct' and x['route'] in STEPS and x['verdict'] in ('Supports', 'Contradicts') and bool(ch), ch
rows = []; out = []
for p, r in sorted(K.items(), key=lambda kv: (kv[1]['year'], int(kv[0]))):
    x = R[p]; ok, ch = counted(x)
    out.append([p, r['first'], r['last'], r['year'], r['journal'], r['title'], x['call'], x['system'], x['route'], x['verdict'], x['amyloid'], x['mutation'], x['result'], x['finding'],
                'yes' if ok else 'no', 'yes' if x.get('changed') else 'no', x.get('change_note', ''), 'https://pubmed.ncbi.nlm.nih.gov/%s/' % p])
    if ok: rows.append([p, r['first'], r['year'], r['journal'], r['title'], x['route'], 0 if x['verdict'] == 'Supports' else 1, x['result'], x['amyloid'], '; '.join(ch), x['system']])
vd = {}
for x in R.values():
    if x['call'] == 'direct': vd[x['verdict']] = vd.get(x['verdict'], 0) + 1
calls = {}
for x in R.values(): calls[x['call']] = calls.get(x['call'], 0) + 1
D = {'gene': g, 'claim': json.load(open(os.path.join(H, 'cfg.json')))['claim'], 'P': rows, 'read': len(R), 'calls': calls, 'direct_verdicts': vd,
     'changed': sum(bool(x.get('changed')) for x in R.values()), 'log': E['log'], 'journal_out': len(JX),
     'search_date': json.load(open(os.path.join(H, 'cfg.json')))['search_date'], 'csv': g.lower() + '_tau_candidates_screened.csv'}
if g in rules.SPLIT:   # as in the amyloid list: a paper that names a mutation inside the Aβ sequence goes to the gene's second row
    ins = lambda r: any(rules.inside_abeta(n) for n in r[9].split('; '))
    D2 = dict(D, gene=rules.SPLIT[g], P=[r for r in rows if ins(r)]); D['P'] = [r for r in rows if not ins(r)]
    json.dump(D2, open(os.path.join(M, 'layers', 'tau_%s.json' % rules.SPLIT[g]), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(rules.SPLIT[g], 'row:', len(D2['P']), 'of', len(rows))
json.dump(D, open(os.path.join(M, 'layers', 'tau_%s.json' % g), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
w = csv.writer(open(os.path.join(M, 'data', D['csv']), 'w', newline='', encoding='utf-8-sig'))
w.writerow(['PMID', 'First author', 'Last author', 'Year', 'Journal', 'Title', 'Call', 'System', 'Tau measure', 'Verdict on the tau claim', 'Amyloid present', 'How the gene was changed', 'Result', 'Finding', 'Counted in the column', 'Changed by second reader', 'Change note', 'PubMed link']); w.writerows(out)
print(g, 'read', len(R), calls, 'direct verdicts', vd, 'counted', len(rows), 'support', sum(r[6] == 0 for r in rows), 'contradict', sum(r[6] == 1 for r in rows))
for r in rows: print('  ', r[1], r[2], '|', r[5], '|', 'SC'[r[6]], '| amyloid', r[8], '|', r[9], '|', r[7])
