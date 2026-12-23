import json,re,time,urllib.request,collections as C
R=json.load(open('raw.json'))
def get(u):
    for t in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=60))
        except Exception as e: time.sleep(3*(t+1))
    return None
OA={}
ids=[r['pmid'] for r in R]
for i in range(0,len(ids),50):
    r=get('https://api.openalex.org/works?per-page=100&select=ids,authorships&filter=pmid:'+'|'.join(ids[i:i+50]))
    for w in (r or {}).get('results',[]):
        pm=w['ids'].get('pmid','').rsplit('/',1)[-1]; au=w['authorships']
        if au: OA[pm]={'first':(au[0].get('raw_affiliation_strings') or [],au[0].get('countries') or []),'last':(au[-1].get('raw_affiliation_strings') or [],au[-1].get('countries') or [])}
    time.sleep(0.3)
LIST={'Saudi Arabia':('SA',r'Saudi Arabia|\bKSA\b'),'Pakistan':('PK',r'Pakistan'),'Russia':('RU',r'Russia|Russian Federation|\bUSSR\b'),'China':('CN',r'China|\bPRC\b'),'Egypt':('EG',r'Egypt'),'Malaysia':('MY',r'Malaysia'),'Iran':('IR',r'\bIran\b'),'India':('IN',r'\bIndia\b')}
CODE={v[0]:k for k,v in LIST.items()}
def from_text(strings):
    out=set()
    for s in strings:
        for seg in re.split(r';|\|\|',s):
            t=seg
            if re.search(r'Taiwan|Hong Kong|Macau|Macao',t) and not re.search(r"People'?s Republic",t): t=re.sub(r'China|\bPRC\b|R\.?O\.?C\.?','',t)
            for k,(c,rx) in LIST.items():
                if re.search(rx,t): out.add(k)
    return out
def who(r,w):
    s=r[w+'_aff']
    if s: return from_text(s),'PubMed affiliation'
    o=OA.get(r['pmid'])
    if o:
        raw,cc=o[w]
        if raw: return from_text(raw),'OpenAlex affiliation text'
        if cc: return {CODE[c] for c in cc if c in CODE},'OpenAlex country code'
    return set(),'no affiliation found'
def country_of(strings):
    names=['USA','United States','UK','United Kingdom','Japan','Germany','Italy','France','Spain','Sweden','Belgium','Netherlands','Canada','Australia','Korea','Switzerland','Israel','Taiwan','Brazil','Finland','Denmark','Austria','Poland','Greece','Portugal','Ireland','Norway','Singapore','Mexico','Argentina','Turkey','Czech','Hungary','Colombia','Chile']+list(LIST)
    for s in strings:
        tail=s.split(',')[-1]+' '+s[-60:]
        for n in names:
            if re.search(r'\b'+n+r'\b',tail): return {'United States':'USA','United Kingdom':'UK','Korea':'South Korea','Czech':'Czech Republic'}.get(n,n)
        if re.search(r'\b[A-Z]{2} \d{5}',s) or re.search(r'\b(MA|CA|NY|MO|WA|TX|IL|PA|MD|FL|OH|MN|NC|MI)\b',tail): return 'USA'
    return ''
AMY=r'amyloid|a\s?β|abeta|a-beta|a beta|aβ|β-amyloid|a\(beta\)'
log=C.OrderedDict(); cur=R; log['1-2a. PSEN1 or presenilin 1 in title and an amyloid term, published 1996 to 2010']=len(cur)
def step(name,keep):
    global cur
    cur=[r for r in cur if keep(r)]; log[name]=len(cur)
step('2b. amyloid in title or three times in abstract',lambda r:bool(re.search(AMY,r['title'],re.I)) or len(re.findall(AMY,r['abstract'],re.I))>=3)
step('4. English, not a preprint',lambda r:'eng' in r['lang'] and 'Preprint' not in r['types'])
step('5. not comment, editorial, news or erratum',lambda r:not set(r['types'])&{'Comment','Editorial','News','Published Erratum','Letter'})
step('6. not retracted',lambda r:not set(r['types'])&{'Retracted Publication','Retraction of Publication'})
for r in cur:
    f,fb=who(r,'first'); l,lb=who(r,'last'); r['c_first']=sorted(f); r['c_last']=sorted(l); r['c_basis']=(fb,lb)
    r['first_country']=country_of(r['first_aff'] or (OA.get(r['pmid'],{}).get('first',([],[]))[0])) or 'Unresolved'
excl=[r for r in cur if r['c_first'] or r['c_last']]
step('12. neither first nor last author lists an affiliation in a country on the list',lambda r:not(r['c_first'] or r['c_last']))
json.dump({'log':log,'kept':cur,'excluded_country':excl},open('entry.json','w'),ensure_ascii=False)
for k,v in log.items(): print(v,k)
print('country-excluded:',[(r['first'],r['year'],r['c_first'],r['c_last']) for r in excl])
print('types among kept:',C.Counter('Review' if set(r['types'])&{'Review','Systematic Review'} else 'Case Reports' if 'Case Reports' in r['types'] else 'Article' for r in cur))
print('years',min(r['year'] for r in cur),max(r['year'] for r in cur),'| no abstract:',sum(not r['abstract'] for r in cur),'| first-country',C.Counter(r['first_country'] for r in cur).most_common(8))
print('title strays (no presenilin/PSEN in title):',[r['title'][:70] for r in cur if not re.search(r'presenilin|PSEN',r['title'],re.I)][:12])
