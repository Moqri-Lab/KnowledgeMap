# Fetch month, PMC id (PubMed) and cited-by lists (NIH iCite) for every screened paper; cache to meta.json
import csv,json,sys,time,urllib.request
DD='../KnowledgeMap/ad/apoe4-amyloid-theory-map/data/'
files={'APOE4':'candidates_screened.csv','SORL1':'sorl1_candidates_screened.csv','TREM2':'trem2_candidates_screened.csv'}
ids=sorted({x['PMID'] for f in files.values() for x in csv.DictReader(open(DD+f,encoding='utf-8-sig'))})
def get(u):
    for t in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=90))
        except Exception as e: time.sleep(2*(t+1)); err=e
    raise err
M={}
MON={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
for i in range(0,len(ids),150):
    b=ids[i:i+150]
    r=get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id='+','.join(b))['result']
    for p in b:
        e=r[p]; pd=e.get('pubdate','').split(); sd=e.get('sortpubdate','')
        pmc=next((a['value'] for a in e.get('articleids',[]) if a['idtype']=='pmc'),'')
        M[p]={'pubdate':e.get('pubdate',''),'epub':e.get('epubdate',''),'sort':sd,'pmc':pmc,'last':(e['authors'][-1]['name'] if e.get('authors') else '')}
    time.sleep(0.4)
    c=get('https://icite.od.nih.gov/api/pubs?fl=pmid,cited_by&limit=1000&pmids='+','.join(b))['data']
    for e in c: M[str(e['pmid'])]['cited_by']=[str(x) for x in (e.get('cited_by') or [])] if not isinstance(e.get('cited_by'),str) else e['cited_by'].split()
    time.sleep(0.4)
json.dump(M,open('meta.json','w'))
print(len(ids),sum('cited_by' in v for v in M.values()))
