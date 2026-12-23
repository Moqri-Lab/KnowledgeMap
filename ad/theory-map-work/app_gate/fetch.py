import json,re,time,urllib.request,urllib.parse,xml.etree.ElementTree as ET,collections as C
def get(u,raw=False):
    for t in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=90).read()
            return r if raw else json.loads(r)
        except Exception as e: err=e; time.sleep(3*(t+1))
    raise err
Q='(APP[ti] OR "amyloid precursor protein"[ti] OR "amyloid protein precursor"[ti] OR "amyloid beta-protein precursor"[ti] OR "beta-amyloid precursor"[ti] OR "amyloid beta precursor"[ti] OR betaAPP[ti] OR "beta-APP"[ti]) AND (amyloid[tiab] OR abeta[tiab] OR "a beta"[tiab]) AND (mutation[tiab] OR mutations[tiab] OR mutant[tiab] OR mutants[tiab] OR Swedish[tiab] OR London[tiab] OR familial[tiab]) AND ("1987"[dp] : "2000"[dp])'
ids=get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=1000&term='+urllib.parse.quote(Q))['esearchresult']['idlist']
print('search',len(ids))
recs=[]
for i in range(0,len(ids),100):
    xml=get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(ids[i:i+100]),raw=True)
    for a in ET.fromstring(xml).iter('PubmedArticle'):
        t=lambda p:''.join(a.find(p).itertext()).strip() if a.find(p) is not None else ''
        aus=a.findall('.//AuthorList/Author'); aff=lambda u:[e.text or '' for e in u.findall('.//Affiliation')]
        nm=lambda u:(u.findtext('LastName') or u.findtext('CollectiveName') or '')
        yr=a.findtext('.//JournalIssue/PubDate/Year') or (a.findtext('.//JournalIssue/PubDate/MedlineDate') or '')[:4] or a.findtext('.//ArticleDate/Year') or ''
        recs.append({'pmid':a.findtext('.//PMID'),'title':t('.//ArticleTitle'),'abstract':' '.join(''.join(x.itertext()) for x in a.findall('.//Abstract/AbstractText')),
          'journal':a.findtext('.//MedlineTA') or a.findtext('.//ISOAbbreviation') or '','year':yr,'lang':[l.text for l in a.findall('.//Language')],
          'types':[p.text for p in a.findall('.//PublicationType')],'mesh':[m.findtext('DescriptorName') for m in a.findall('.//MeshHeading')],
          'first':nm(aus[0]) if aus else '','last':nm(aus[-1]) if aus else '','first_aff':aff(aus[0]) if aus else [],'last_aff':aff(aus[-1]) if aus else [],
          'pmc':next((x.text for x in a.findall('.//ArticleId') if x.get('IdType')=='pmc'),'')})
    time.sleep(0.4)
json.dump(recs,open('raw.json','w'),ensure_ascii=False)
print('fetched',len(recs)); print(C.Counter(t for r in recs for t in r['types']).most_common(14)); print(C.Counter(l for r in recs for l in r['lang']))
