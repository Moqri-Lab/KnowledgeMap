import csv,json,sys,urllib.request,xml.etree.ElementTree as ET
D=sys.argv[1]
OA=json.load(open('openalex_authors.json'))
LIST={'SA','PK','RU','CN','EG','MY','IR','IN'}
hits=[]
for g,f in [('APOE4','candidates_screened.csv'),('SORL1','sorl1_candidates_screened.csv'),('TREM2','trem2_candidates_screened.csv')]:
    for x in csv.DictReader(open(D+'/'+f,encoding='utf-8-sig')):
        au=OA[x['PMID']]
        if (set(au[0]['countries'])|set(au[-1]['countries']))&LIST: hits.append((g,x,au))
ids=','.join(x['PMID'] for g,x,au in hits)
xml=urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+ids,timeout=90).read()
root=ET.fromstring(xml); pmaff={}
for a in root.iter('PubmedArticle'):
    pm=a.findtext('.//PMID'); aus=a.findall('.//AuthorList/Author')
    def aff(u): return ' || '.join(e.text or '' for e in u.findall('.//Affiliation'))
    pmaff[pm]=(aus[0].findtext('LastName'),aff(aus[0]),aus[-1].findtext('LastName'),aff(aus[-1]),len(aus)) if aus else None
json.dump(pmaff,open('pubmed_aff_hits.json','w'))
for g,x,au in hits:
    p=pmaff.get(x['PMID'])
    print(f"\n{g} {x['PMID']} {x['First author']} {x['Year']} [{x['Call']}] OA F{au[0]['countries']} L{au[-1]['countries']} n={len(au)}")
    if p: print('  PM first:',p[0],'|',p[1][-170:]); print('  PM last :',p[2],'|',p[3][-170:])
    if not p or not p[3]: print('  OA last raw:',[s[-120:] for s in au[-1]['raw']])
    if not p or not p[1]: print('  OA first raw:',[s[-120:] for s in au[0]['raw']])
