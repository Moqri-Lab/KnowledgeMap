import json,re,time,urllib.request,urllib.parse,xml.etree.ElementTree as ET,collections as C
def get(u,raw=False):
    for t in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=90).read()
            return r if raw else json.loads(r)
        except Exception as e: err=e; time.sleep(3*(t+1))
    raise err
Q='(APP[ti] OR "amyloid precursor protein"[ti] OR "amyloid protein precursor"[ti] OR "amyloid beta-protein precursor"[ti] OR "beta-amyloid precursor"[ti] OR "amyloid beta precursor"[ti] OR betaAPP[ti] OR "beta-APP"[ti]) AND (amyloid[tiab] OR abeta[tiab] OR "a beta"[tiab]) AND (mutation[tiab] OR mutations[tiab] OR mutant[tiab] OR mutants[tiab] OR Swedish[tiab] OR London[tiab] OR familial[tiab]) AND ("1987"[dp] : "2000"[dp])'
# Second way in: studies of Abeta peptide carrying a mutation that lies inside Abeta. Their titles name Abeta, not APP.
Q2='(amyloid[ti] OR abeta[ti] OR "a beta"[ti] OR "beta-protein"[ti]) AND (Dutch[tiab] OR Flemish[tiab] OR E22Q[tiab] OR E693Q[tiab] OR A21G[tiab] OR A692G[tiab] OR E22G[tiab] OR E693G[tiab] OR E22K[tiab] OR E693K[tiab] OR D23N[tiab] OR D694N[tiab] OR "codon 22"[tiab] OR "position 22"[tiab] OR "codon 692"[tiab] OR "codon 693"[tiab]) AND ("1987"[dp] : "2000"[dp])'
S=lambda q:get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=1000&term='+urllib.parse.quote(q))['esearchresult']['idlist']
ids1=S(Q); ids2=[i for i in S(Q2) if i not in set(ids1)]; ids=ids1+ids2; VIA={i:1 for i in ids1}; VIA.update({i:2 for i in ids2})
print('search',len(ids1),'+ second search',len(ids2))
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
for r in recs: r['via']=VIA[r['pmid']]
json.dump(recs,open('raw.json','w'),ensure_ascii=False)
print('fetched',len(recs)); print(C.Counter(t for r in recs for t in r['types']).most_common(14)); print(C.Counter(l for r in recs for l in r['lang']))
