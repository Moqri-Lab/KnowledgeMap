# First and last author affiliations: PubMed text first, OpenAlex as fallback. Decide the country rule.
import csv,json,re,sys,time,os,urllib.request,xml.etree.ElementTree as ET,collections as C
sys.path.insert(0,'.'); from rows import *
OA=json.load(open('openalex_authors.json'))
ids=sorted({x['PMID'] for g in FILES for x in table(g)})
if not os.path.exists('pubmed_aff.json'):
    P={}
    for i in range(0,len(ids),150):
        b=ids[i:i+150]
        for t in range(5):
            try: xml=urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(b),timeout=120).read(); break
            except Exception as e: time.sleep(3*(t+1))
        for a in ET.fromstring(xml).iter('PubmedArticle'):
            pm=a.findtext('.//PMID'); aus=a.findall('.//AuthorList/Author')
            f=lambda u:[e.text or '' for e in u.findall('.//Affiliation')]
            nm=lambda u:(u.findtext('LastName') or u.findtext('CollectiveName') or '')
            P[pm]={'n':len(aus),'first':[nm(aus[0]),f(aus[0])] if aus else ['',[]],'last':[nm(aus[-1]),f(aus[-1])] if aus else ['',[]]}
        time.sleep(0.4)
    json.dump(P,open('pubmed_aff.json','w'))
P=json.load(open('pubmed_aff.json'))
LIST={'Saudi Arabia':('SA',r'Saudi Arabia|\bKSA\b'),'Pakistan':('PK',r'Pakistan'),'Russia':('RU',r'Russia|Russian Federation|\bUSSR\b'),'China':('CN',r'China|\bPRC\b'),'Egypt':('EG',r'Egypt'),'Malaysia':('MY',r'Malaysia'),'Iran':('IR',r'\bIran\b'),'India':('IN',r'\bIndia\b')}
CODE={v[0]:k for k,v in LIST.items()}
def from_text(strings):
    out=set()
    for s in strings:
        for seg in re.split(r';|\|\|',s):
            t=seg
            if re.search(r'Taiwan|Hong Kong|Macau|Macao',t) and not re.search(r"People'?s Republic",t): t=re.sub(r'China|\bPRC\b|R\.?O\.?C\.?','',t)
            t=re.sub(r'Russian Academy of[^,]*,(?=[^,]*(USA|United States))','',t)
            for k,(c,rx) in LIST.items():
                if re.search(rx,t): out.add(k)
    return out
def author(pm,which):
    """returns (countries in list, basis)"""
    p=P.get(pm); strings=p[which][1] if p else []
    if strings: return from_text(strings),'PubMed affiliation'
    au=OA.get(pm) or []
    if not au: return set(),'no affiliation found'
    a=au[0] if which=='first' else au[-1]
    if a['raw']: return from_text(a['raw']),'OpenAlex affiliation text'
    if a['countries']: return {CODE[c] for c in a['countries'] if c in CODE},'OpenAlex country code'
    return set(),'no affiliation found'
res={}
for pm in ids:
    f,fb=author(pm,'first'); l,lb=author(pm,'last')
    res[pm]={'first':sorted(f),'first_basis':fb,'last':sorted(l),'last_basis':lb,'hit':bool(f|l),'first_name':(P.get(pm) or {'first':['']})['first'][0],'last_name':(P.get(pm) or {'last':['']})['last'][0]}
json.dump(res,open('country_rule.json','w'),indent=0)
for g in FILES:
    T=table(g); h=[x for x in T if res[x['PMID']]['hit']]
    print(g,len(T),'removed',len(h),'left',len(T)-len(h),C.Counter(x['Call'] for x in h))
    print('  basis last:',C.Counter(res[x['PMID']]['last_basis'] for x in T),' first:',C.Counter(res[x['PMID']]['first_basis'] for x in T))
# compare with the OpenAlex-code screen
LC=set(CODE)
oah={pm for pm in ids if (set(OA[pm][0]['countries'])|set(OA[pm][-1]['countries']))&LC}
th={pm for pm in ids if res[pm]['hit']}
print('only by OpenAlex codes:',[(pm,OA[pm][0]['countries'],OA[pm][-1]['countries']) for pm in sorted(oah-th)])
for pm in sorted(th-oah):
    print('only by text:',pm,res[pm],'|',(P[pm]['first'][1][:1],P[pm]['last'][1][:1]))
