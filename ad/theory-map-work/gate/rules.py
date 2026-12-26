#!/usr/bin/env python3
"""THE RULES. Every gene of the gene-to-amyloid map runs through this one file.

    python3 gate/rules.py show              print the rules and the exceptions
    python3 gate/rules.py fetch GENE        PubMed search                 -> <gene>_gate/raw.json
    python3 gate/rules.py entry GENE        entry rules 2b to 12          -> <gene>_gate/entry.json
    python3 gate/rules.py journal GENE      journal rule 10               -> <gene>_gate/excluded_journal.json
    python3 gate/build_layer.py GENE        the readers' calls            -> the gene's layer and data table in apoe4_gate/map/
    python3 gate/rules.py variants          the specific-change rule, all genes -> apoe4_gate/map/layers/variants.json
    python3 gate/rules.py fetch|entry|journal GENE tau   the same for the tau question -> <gene>_tau_gate/
    python3 gate/build_tau.py GENE          the tau readers' calls        -> the gene's tau column (layers/tau_<GENE>.json)
    python3 gate/build_strongest.py prep|apply   strongest supporting paper of each route -> strongest/, layers/strongest.json
    python3 apoe4_gate/build_map.py         all layers                    -> the page and data/all_screened_papers.csv

A gene's own folder holds only its data, its reader briefs (the comparison judged for that gene) and its wording for the
page (cfg.json). It holds no rule. Anything that differs for one gene is in EXCEPTIONS below, with the reason.

THE RULES, in order
  1-2a   Search: the gene named in the TITLE, and an amyloid term in the title or abstract (PubMed).
  2b     Amyloid-β named in the title, or at least three times in the abstract.
  4      English, not a preprint.
  5      Not a comment, editorial, news item, erratum or letter.
  6      Not retracted.
  12     Neither the first nor the last author lists an affiliation in a country on COUNTRIES.
  10     Journal: left out only if the journal is still publishing, its OpenAlex two-year citation rate is below 2 and
         its h-index is below 100.
  Read   Two readers read each remaining paper from its title and abstract; the second reader's call stands.
         Studies of people only, reviews and papers not on the gene and Aβ are set aside by the readers.
  Shown  A paper is on the map only if it is direct, on a route, and its verdict is supports or contradicts.
  Change A paper is on the map only if it examines a specific change to the gene: a named variant or mutation, or a
         named kind of manipulation (knockout, one copy lost, knockdown, more protein, an engineered mutant).
         A drug or antibody that acts on the protein is not a change to the gene; a paper that uses one counts only
         if it also tests a change that is.
  Routes The page shows four routes; the two exits from the brain are one route (apoe4_gate/build_map.py).
"""
import collections as C, datetime, glob, json, os, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AMYLOID_QUERY = '(amyloid[tiab] OR abeta[tiab] OR "a beta"[tiab])'
AMY = r'amyloid|a\s?β|abeta|a-beta|a beta|aβ|β-amyloid|a\(beta\)'
# A second question, added on 25 December 2026: does the change to the gene lead to more tau pathology? Same rules, with a tau term
# where the amyloid list has an amyloid term. Run as `rules.py fetch GENE tau`; the files go in <gene>_tau_gate/.
TOPIC = 'amyloid'
TOPICS = {'amyloid': (AMYLOID_QUERY, AMY, 'amyloid'),
          'tau': ('(tau[tiab] OR tauopathy[tiab] OR tauopathies[tiab] OR neurofibrillary[tiab])', r'\btau\b|tauopath|neurofibrillary', 'tau')}
DROP_TYPES = {'Comment', 'Editorial', 'News', 'Published Erratum', 'Letter'}
RETRACTED = {'Retracted Publication', 'Retraction of Publication'}
COUNTRIES = {'Saudi Arabia': ('SA', r'Saudi Arabia|\bKSA\b'), 'Pakistan': ('PK', r'Pakistan'), 'Russia': ('RU', r'Russia|Russian Federation|\bUSSR\b'), 'China': ('CN', r'China|\bPRC\b'),
             'Egypt': ('EG', r'Egypt'), 'Malaysia': ('MY', r'Malaysia'), 'Iran': ('IR', r'\bIran\b'), 'India': ('IN', r'\bIndia\b')}
JOURNAL_MAX_RATE, JOURNAL_MAX_HINDEX, JOURNAL_OPEN_YEARS = 2.0, 100, (2024, 2025)

# ---------------------------------------------------------------- The genes: only the words that name each gene in a title
GENES = {
 "APOE4": "(apoe[ti] OR apoe2[ti] OR apoe3[ti] OR apoe4[ti] OR \"apo e\"[ti] OR \"apo e4\"[ti] OR \"apo e3\"[ti] OR \"apolipoprotein e\"[ti] OR \"apolipoprotein e2\"[ti] OR \"apolipoprotein e3\"[ti] OR \"apolipoprotein e4\"[ti] OR \"apolipoproteins e\"[ti] OR \"apolipoprotein epsilon\"[ti] OR \"apolipoprotein epsilon4\"[ti] OR \"apolipoprotein epsilon 4\"[ti])",
 "SORL1": "(sorl1[ti] OR sorla[ti] OR \"sor la\"[ti] OR lr11[ti] OR \"sortilin related receptor\"[ti] OR \"sortilin-related receptor\"[ti] OR \"sorting protein-related receptor\"[ti])",
 "TREM2": "(trem2[ti] OR \"trem 2\"[ti] OR \"trem-2\"[ti] OR \"triggering receptor expressed on myeloid cells 2\"[ti] OR \"triggering receptor expressed on myeloid cells-2\"[ti])",
 "PSEN1": "(PSEN1[ti] OR \"presenilin 1\"[ti] OR \"presenilin-1\"[ti] OR PS1[ti] OR \"PS-1\"[ti])",
 "PSEN2": "(PSEN2[ti] OR \"presenilin 2\"[ti] OR \"presenilin-2\"[ti] OR PS2[ti] OR \"PS-2\"[ti])",
 "APP": "(APP[ti] OR \"amyloid precursor protein\"[ti] OR \"amyloid protein precursor\"[ti] OR \"amyloid beta-protein precursor\"[ti] OR \"beta-amyloid precursor\"[ti] OR \"amyloid beta precursor\"[ti] OR betaAPP[ti] OR \"beta-APP\"[ti])",
 "CLU": "(CLU[ti] OR clusterin[ti] OR \"apolipoprotein J\"[ti] OR apoJ[ti] OR \"apo J\"[ti] OR \"SP-40,40\"[ti])",
 "ABCA7": "(ABCA7[ti] OR \"ATP-binding cassette transporter A7\"[ti] OR \"ATP binding cassette subfamily A member 7\"[ti])",
 "BIN1": "(BIN1[ti] OR \"bridging integrator 1\"[ti] OR \"bridging integrator-1\"[ti] OR \"amphiphysin 2\"[ti] OR \"amphiphysin II\"[ti])",
 "CD33": "(CD33[ti] OR \"Siglec-3\"[ti] OR \"Siglec 3\"[ti] OR Siglec3[ti])",
 "PICALM": "(PICALM[ti] OR \"phosphatidylinositol binding clathrin assembly\"[ti] OR \"phosphatidylinositol-binding clathrin assembly\"[ti])"
}
LABEL = {
 "APOE4": "1-2a. apoE in title and an amyloid term",
 "SORL1": "1-2a. SORL1, SORLA or LR11 in title and an amyloid term",
 "TREM2": "1-2a. TREM2 in title and an amyloid term",
 "PSEN1": "1-2a. PSEN1 or presenilin 1 in title and an amyloid term, published from 1996",
 "PSEN2": "1-2a. PSEN2 or presenilin 2 in title and an amyloid term",
 "APP": "1-2a. Either APP in title with an amyloid term and a mutation word, or amyloid-β in title with a named mutation inside Aβ",
 "CLU": "1-2a. CLU, clusterin or apolipoprotein J in title and an amyloid term",
 "ABCA7": "1-2a. ABCA7 in title and an amyloid term",
 "BIN1": "1-2a. BIN1, bridging integrator 1 or amphiphysin 2 in title and an amyloid term",
 "CD33": "1-2a. CD33 or Siglec-3 in title and an amyloid term",
 "PICALM": "1-2a. PICALM in title and an amyloid term"
}   # how rule 1-2a reads for each gene, in the count shown on the page

# ---------------------------------------------------------------- EXCEPTIONS: everything that differs for one gene, and why
MUTATION_WORD = '(mutation[tiab] OR mutations[tiab] OR mutant[tiab] OR mutants[tiab] OR Swedish[tiab] OR London[tiab] OR familial[tiab])'
EXCEPTIONS = {
 "APP": {
  "years": ("1987", "3000"),
  "years_why": "APP has by far the largest literature; the lab head asked for papers up to 2000, then on 23 December 2026 up to 2005, then 2010, 2015 and 2020, and on 25 December 2026 up to the present. The first year stays because APP was named in 1987.",
  "extra_query": MUTATION_WORD,
  "extra_why": "APP's own name contains 'amyloid', so rule 2b removes nothing: without a mutation word the first search, to 2000, returned 1,619 papers, most on normal APP.",
  "second_search": '(amyloid[ti] OR abeta[ti] OR "a beta"[ti] OR "beta-protein"[ti]) AND (Dutch[tiab] OR Flemish[tiab] OR E22Q[tiab] OR E693Q[tiab] OR A21G[tiab] OR A692G[tiab] OR E22G[tiab] OR E693G[tiab] OR E22K[tiab] OR E693K[tiab] OR D23N[tiab] OR D694N[tiab] OR "codon 22"[tiab] OR "position 22"[tiab] OR "codon 692"[tiab] OR "codon 693"[tiab])',
  "second_why": "Studies of Aβ peptide carrying a mutation that lies inside Aβ name Aβ in the title, not APP.",
 },
 "PSEN1": {
  "years": ("1996", "3000"),
  "years_why": "The lab head asked for 1996 to 1999 (22 December 2026), then 1996 to 2010 and 1996 to 2020 (23 December 2026), then to the present (25 December 2026). The first year stays: the PSEN1 gene was found in 1995.",
 },
 "APOE4": {"carried_why": "First screened with its own script (apoe4_gate/gate.py, deleted on 25 December 2026), before this file existed. On 25 December 2026 the list was made again with this file; calls already made for papers on both lists were carried over (reader2_carried.json), and only papers new to the list were read."},
 "SORL1": {"carried_why": "First screened with its own script (sorl1_gate/gate.py, deleted on 25 December 2026), before this file existed. On 25 December 2026 the list was made again with this file; calls already made for papers on both lists were carried over (reader2_carried.json), and only papers new to the list were read."},
 "TREM2": {"carried_why": "First screened with its own script (trem2_gate/gate.py, deleted on 25 December 2026), before this file existed. On 25 December 2026 the list was made again with this file; calls already made for papers on both lists were carried over (reader2_carried.json), and only papers new to the list were read."},
}
def query(gene):
    e = EXCEPTIONS.get(gene, {}); yr = ' AND ("%s"[dp] : "%s"[dp])' % e["years"] if "years" in e else ""
    q1 = GENES[gene] + " AND " + TOPICS[TOPIC][0] + (" AND " + e["extra_query"] if "extra_query" in e else "") + yr
    return q1, (e["second_search"] + yr if "second_search" in e else None)

def get(u, raw=False):
    for t in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'literature-map-script'}), timeout=90).read()
            return r if raw else json.loads(r)
        except Exception as e: err = e; time.sleep(3 * (t + 1))
    raise err

# ---------------------------------------------------------------- Rule 1-2a: the search
def fetch(gene):
    q1, q2 = query(gene)
    S = lambda q: get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=9999&term=' + urllib.parse.quote(q))['esearchresult']['idlist']
    ids1 = S(q1); ids2 = [i for i in (S(q2) if q2 else []) if i not in set(ids1)]; ids = ids1 + ids2; via = {i: 1 for i in ids1}; via.update({i: 2 for i in ids2})
    print('search', len(ids1), '+ second search', len(ids2)); recs = []
    for i in range(0, len(ids), 100):
        xml = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=' + ','.join(ids[i:i + 100]), raw=True)
        for a in ET.fromstring(xml).iter('PubmedArticle'):
            t = lambda p: ''.join(a.find(p).itertext()).strip() if a.find(p) is not None else ''
            aus = a.findall('.//AuthorList/Author'); aff = lambda u: [e.text or '' for e in u.findall('.//Affiliation')]
            nm = lambda u: (u.findtext('LastName') or u.findtext('CollectiveName') or '')
            yr = a.findtext('.//JournalIssue/PubDate/Year') or (a.findtext('.//JournalIssue/PubDate/MedlineDate') or '')[:4] or a.findtext('.//ArticleDate/Year') or ''
            recs.append({'pmid': a.findtext('.//PMID'), 'title': t('.//ArticleTitle'), 'abstract': ' '.join(''.join(x.itertext()) for x in a.findall('.//Abstract/AbstractText')),
              'journal': a.findtext('.//MedlineTA') or a.findtext('.//ISOAbbreviation') or '', 'year': yr, 'lang': [l.text for l in a.findall('.//Language')],
              'types': [p.text for p in a.findall('.//PublicationType')], 'mesh': [m.findtext('DescriptorName') for m in a.findall('.//MeshHeading')],
              'first': nm(aus[0]) if aus else '', 'last': nm(aus[-1]) if aus else '', 'first_aff': aff(aus[0]) if aus else [], 'last_aff': aff(aus[-1]) if aus else [],
              'pmc': next((x.text for x in a.findall('.//ArticleId') if x.get('IdType') == 'pmc'), '')})
        time.sleep(0.4)
    for r in recs: r['via'] = via[r['pmid']]
    json.dump(recs, open('raw.json', 'w'), ensure_ascii=False); print('fetched', len(recs))

# ---------------------------------------------------------------- Rules 2b to 12
def from_text(strings):
    out = set()
    for s in strings:
        for seg in re.split(r';|\|\|', s):
            t = seg
            if re.search(r'Taiwan|Hong Kong|Macau|Macao', t) and not re.search(r"People'?s Republic", t): t = re.sub(r'China|\bPRC\b|R\.?O\.?C\.?', '', t)
            for k, (c, rx) in COUNTRIES.items():
                if re.search(rx, t): out.add(k)
    return out
def country_of(strings):   # only for the count of papers by country; no rule uses it
    names = ['USA','United States','UK','United Kingdom','Japan','Germany','Italy','France','Spain','Sweden','Belgium','Netherlands','Canada','Australia','Korea','Switzerland','Israel','Taiwan','Brazil','Finland','Denmark','Austria','Poland','Greece','Portugal','Ireland','Norway','Singapore','Mexico','Argentina','Turkey','Czech','Hungary','Colombia','Chile'] + list(COUNTRIES)
    for s in strings:
        tail = s.split(',')[-1] + ' ' + s[-60:]
        for n in names:
            if re.search(r'\b' + n + r'\b', tail): return {'United States': 'USA', 'United Kingdom': 'UK', 'Korea': 'South Korea', 'Czech': 'Czech Republic'}.get(n, n)
        if re.search(r'\b[A-Z]{2} \d{5}', s) or re.search(r'\b(MA|CA|NY|MO|WA|TX|IL|PA|MD|FL|OH|MN|NC|MI)\b', tail): return 'USA'
    return ''
def entry(gene):
    R = json.load(open('raw.json')); ids = [r['pmid'] for r in R]; CODE = {v[0]: k for k, v in COUNTRIES.items()}
    # Saved so the country rule can be run again with the same answers. Papers not yet in the saved file
    # (a search widened later) are looked up and added; answers already saved are never replaced.
    saved = json.load(open('authors_openalex.json')) if os.path.exists('authors_openalex.json') else {'date': datetime.date.today().isoformat(), 'authors': {}}
    OA = saved['authors']; todo = [p for p in ids if p not in OA]
    if todo:
        for i in range(0, len(todo), 50):
            r = get('https://api.openalex.org/works?per-page=100&select=ids,authorships&filter=pmid:' + '|'.join(todo[i:i + 50]))
            for w in r.get('results', []):
                pm = w['ids'].get('pmid', '').rsplit('/', 1)[-1]; au = w['authorships']
                if au and pm not in OA: OA[pm] = {'first': (au[0].get('raw_affiliation_strings') or [], au[0].get('countries') or []), 'last': (au[-1].get('raw_affiliation_strings') or [], au[-1].get('countries') or [])}
            time.sleep(0.3)
        for p in todo: OA.setdefault(p, None)   # looked up, nothing found: do not ask again
        saved['added'] = datetime.date.today().isoformat()
        json.dump(saved, open('authors_openalex.json', 'w'), ensure_ascii=False)
    OA = json.load(open('authors_openalex.json'))['authors']
    def who(r, w):
        s = r[w + '_aff']
        if s: return from_text(s), 'PubMed affiliation'
        o = OA.get(r['pmid'])
        if o:
            raw, cc = o[w]
            if raw: return from_text(raw), 'OpenAlex affiliation text'
            if cc: return {CODE[c] for c in cc if c in CODE}, 'OpenAlex country code'
        return set(), 'no affiliation found'
    TERM = TOPICS[TOPIC][1]; log = C.OrderedDict(); cur = R; log[LABEL[gene].replace('an amyloid term', 'a %s term' % TOPICS[TOPIC][2]) if TOPIC != 'amyloid' else LABEL[gene]] = len(cur)
    def step(name, keep):
        nonlocal cur
        cur = [r for r in cur if keep(r)]; log[name] = len(cur)
    step('2b. %s in title or three times in abstract' % TOPICS[TOPIC][2], lambda r: bool(re.search(TERM, r['title'], re.I)) or len(re.findall(TERM, r['abstract'], re.I)) >= 3)
    step('4. English, not a preprint', lambda r: 'eng' in r['lang'] and 'Preprint' not in r['types'])
    step('5. not comment, editorial, news or erratum', lambda r: not set(r['types']) & DROP_TYPES)
    step('6. not retracted', lambda r: not set(r['types']) & RETRACTED)
    for r in cur:
        f, fb = who(r, 'first'); l, lb = who(r, 'last'); r['c_first'] = sorted(f); r['c_last'] = sorted(l); r['c_basis'] = (fb, lb)
        r['first_country'] = country_of(r['first_aff'] or ((OA.get(r['pmid']) or {}).get('first', ([], []))[0])) or 'Unresolved'
    excl = [r for r in cur if r['c_first'] or r['c_last']]
    step('12. neither first nor last author lists an affiliation in a country on the list', lambda r: not (r['c_first'] or r['c_last']))
    json.dump({'log': log, 'kept': cur, 'excluded_country': excl}, open('entry.json', 'w'), ensure_ascii=False)
    for k, v in log.items(): print(v, k)

# ---------------------------------------------------------------- Rule 10: the journal
def journal(gene):
    K = json.load(open("entry.json"))["kept"]; pmids = [r["pmid"] for r in K]
    if not os.path.exists("journal_openalex.json"):   # kept so the result can be reproduced; delete it to fetch again
        w = {}
        for i in range(0, len(pmids), 50):
            for x in get("https://api.openalex.org/works?per-page=100&select=ids,primary_location&filter=pmid:" + "|".join(pmids[i:i + 50]))["results"]:
                s = (x.get("primary_location") or {}).get("source") or {}
                w[x["ids"].get("pmid", "").rsplit("/", 1)[-1]] = (s.get("id") or "").rsplit("/", 1)[-1]
            time.sleep(0.3)
        sids = sorted({v for v in w.values() if v}); S = {}
        for i in range(0, len(sids), 50):
            for x in get("https://api.openalex.org/sources?per-page=100&select=id,display_name,type,summary_stats,counts_by_year&filter=openalex:" + "|".join(sids[i:i + 50]))["results"]:
                cy = {str(c["year"]): c["works_count"] for c in x["counts_by_year"]}
                S[x["id"].rsplit("/", 1)[-1]] = dict(name=x["display_name"], type=x.get("type"), rate=(x["summary_stats"].get("2yr_mean_citedness") or 0),
                                                     h=x["summary_stats"].get("h_index") or 0, works={str(y): cy.get(str(y), 0) for y in JOURNAL_OPEN_YEARS})
            time.sleep(0.3)
        json.dump({"date": datetime.date.today().isoformat(), "work_source": w, "sources": S}, open("journal_openalex.json", "w"), ensure_ascii=False, indent=1)
    O = json.load(open("journal_openalex.json"))
    src = lambda p: O["sources"].get(O["work_source"].get(p, ""))
    cut = lambda s: bool(s and s["type"] == "journal" and all(s["works"].get(str(y), 0) > 0 for y in JOURNAL_OPEN_YEARS) and s["rate"] < JOURNAL_MAX_RATE and s["h"] < JOURNAL_MAX_HINDEX)
    out = [dict(pmid=r["pmid"], first=r["first"], year=r["year"], journal=r["journal"], title=r["title"], rate=round(src(r["pmid"])["rate"], 2), h=src(r["pmid"])["h"]) for r in K if cut(src(r["pmid"]))]
    json.dump(dict(date=O["date"], excluded=out), open("excluded_journal.json", "w"), ensure_ascii=False, indent=1)
    print(len(K), "papers;", sum(src(p) is None for p in pmids), "with no journal found in OpenAlex (kept);", len(out), "left out")
    for x in out: print("  ", x["pmid"], x["first"], x["year"], x["journal"], "rate", x["rate"], "h", x["h"])

# ---------------------------------------------------------------- The specific-change rule
# Nothing is set by hand: each paper's text is matched against these patterns. The text is the second reader's `mutation`
# field; for SORL1 and TREM2, read before that field existed, it is the paper's title, result lines and key finding; for
# APOE4 it is the 'ApoE variable' the readers recorded, kept when it is one isoform against another.
AA = r"\b[A-Z]\d{2,4}[A-Z]\b"                      # an amino-acid change: letter, position, letter (R47H)
AA3 = r"p\.[A-Z][a-z]{2}\d{2,4}[A-Z][a-z]{2}"      # the same in three-letter form (p.Gly1527Ala)
RS = r"\brs\d{4,}\b"                               # a variant by its rs number
DELETION = r"Δ ?[A-Z]\d{1,4}(?:/Δ[A-Z]\d{1,4})?|Δ ?exon ?\d+|ins[A-Z]\d{2,4}|\b[A-Z]\d{2,4}del\b"   # a deletion or insertion (ΔE9, Δexon 10, insR352, F175del)
COMMON_NAMES = [("Swedish", r"Swedish|K670N|M671L"), ("London", r"London|V717I"), ("Dutch", r"Dutch|E693Q|E22Q"),
                ("Italian", r"Italian|E693K|E22K"), ("Flemish", r"Flemish|A692G|A21G"),
                ("Arctic", r"Arctic|E693G|E22G"), ("Iowa", r"Iowa|D694N|D23N"), ("Osaka", r"Osaka|E693Δ|E22Δ|ΔE693|ΔE22|E693del"),
                ("ΔE9", r"ΔE9|Δ ?exon ?9\b|deltaE9")]   # mutations known by more than one name
MANIPULATION = [("Knockout", r"knockout|deficien|deletion|\bnull\b|-/-|\bloss\b|without functional"), ("One copy lost", r"heterozyg|\+/-|one cop"),
                ("Knockdown", r"knockdown|siRNA|silenc|depletion|underexpress|lowers canonical|decreased synthesis"),
                ("More protein", r"over-?express|added|extra "),   # a drug or antibody that acts on the protein (an agonist, an activating antibody) is not a change to the gene: lab head, 25 December 2026
                ("Engineered mutant", r"-defective|lacking (?:its|the|a|binding)\b|mistargeted|aberrant targeting|mutagenesis of|mutations? in the [\w-]+ (?:binding )?(?:site|motif|domain)|(?:deletion|tail|domain|motif|binding|trafficking)\S* mutants?\b|\b[A-Za-z]+ \d{2,4} mutants?\b")]   # a bare 'mutant' with nothing named does not count. Wordings for engineered mutants, 'over-expressed' and 'decreased synthesis' added 25 December 2026 (lab head), when SORL1 moved to the readers' recorded change
def changes(text):
    out = []
    for lab, pat in COMMON_NAMES:
        if re.search(pat, text, re.I): out.append(lab); text = re.sub(pat, " ", text, flags=re.I)
    for m in re.findall(DELETION, text) + re.findall(AA3, text) + re.findall(RS, text) + re.findall(AA, text):
        m = m.replace("Δ ", "Δ")
        if m not in out: out.append(m)
    return out + [lab for lab, pat in MANIPULATION if re.search(pat, text, re.I)]
# ---------------------------------------------------------------- APP is shown as two rows
# Set by the lab head on 23 December 2026. A mutation lies inside Aβ if it has one of these names, or sits at APP codon
# 672 to 713, or is written in Aβ numbering (position 1 to 42). A paper that names any mutation inside Aβ goes to the row
# APP-Aβ; every other APP paper stays in the row APP (mutations outside Aβ).
SPLIT = {"APP": "APPAB"}
INSIDE_NAMES = {"Flemish", "Dutch", "Arctic", "Italian", "Iowa", "Osaka"}
def inside_abeta(label):
    m = re.fullmatch(r"[A-Z](\d{2,4})[A-Z]", label)
    return label in INSIDE_NAMES or bool(m and (int(m.group(1)) <= 42 or 672 <= int(m.group(1)) <= 713))
def variants():
    L = os.path.join(ROOT, "apoe4_gate", "map", "layers"); out = {}
    for g in json.load(open(os.path.join(L, "order.json"))):
        d = json.load(open(os.path.join(L, g + ".json"), encoding="utf-8"))
        outcome = {i for grp in d["groups"] if len(grp) > 2 for i in grp[1]}
        R = {x["pmid"]: x for f in glob.glob(os.path.join(ROOT, g.lower() + "_gate", "reader2_*.json")) for x in json.load(open(f, encoding="utf-8"))}
        keep, c, before, after = [], C.Counter(), 0, 0
        for p in d["P"]:
            if g == "APOE4": nm = ["ε4 against ε3 or ε2"] if "ε4 against ε3 or ε2" in R[str(p[0])]["mutation"] else []   # the readers write this phrase when the abstract compares the forms
            elif R: nm = changes(R[str(p[0])]["mutation"])
            else: nm = changes(" ".join(str(p[i] or "") for i in (4, 11, 13, 19)))
            scored = p[10] not in outcome and p[17] in (0, 1); before += scored
            if nm and g in SPLIT and any(inside_abeta(n) for n in nm):   # the second row of a split gene
                o = out.setdefault(SPLIT[g], {"kind": "Variants, mutations or changes examined", "rule": True, "n": 0, "before": 0, "keep": [], "c": C.Counter()})
                o["keep"].append(p[0]); before -= scored; o["before"] += scored; o["n"] += scored
                if scored: o["c"].update(nm)
                continue
            if nm:
                keep.append(p[0])
                if scored:
                    after += 1
                    for n in nm: c[n] += 1
        if g in SPLIT: o = out[SPLIT[g]]; o["items"] = sorted(o.pop("c").items(), key=lambda kv: (-kv[1], kv[0])); print(f"{SPLIT[g]}: {o['before']} scored papers -> {o['n']}", o["items"][:7])
        out[g] = {"kind": "Variants, mutations or changes examined", "rule": True, "n": after, "before": before, "keep": keep, "items": sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))}
        print(f"{g}: {before} scored papers -> {after}", out[g]["items"][:7])
    json.dump(out, open(os.path.join(L, "variants.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "show"
    if cmd == "show":
        print(__doc__)
        for g, e in EXCEPTIONS.items():
            for k, v in e.items():
                if k.endswith("_why"): print(f"EXCEPTION {g}: {v}")
    elif cmd == "variants": variants()
    else:
        gene = sys.argv[2].upper(); TOPIC = sys.argv[3] if len(sys.argv) > 3 else "amyloid"; assert TOPIC in TOPICS
        os.chdir(os.path.join(ROOT, gene.lower() + ("_gate" if TOPIC == "amyloid" else "_%s_gate" % TOPIC))); {"fetch": fetch, "entry": entry, "journal": journal}[cmd](gene)
