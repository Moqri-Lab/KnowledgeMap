import csv,json,sys,time,urllib.request,urllib.parse
D=sys.argv[1]
ids=[]
for f in ['candidates_screened.csv','sorl1_candidates_screened.csv','trem2_candidates_screened.csv']:
    ids+= [x['PMID'] for x in csv.DictReader(open(D+'/'+f,encoding='utf-8-sig'))]
ids=sorted(set(ids)); out={}
for i in range(0,len(ids),50):
    b=ids[i:i+50]
    u='https://api.openalex.org/works?per-page=100&select=ids,authorships,publication_year&filter=pmid:'+'|'.join(b)
    for t in range(4):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=60)); break
        except Exception as e:
            time.sleep(3*(t+1)); r=None
    if not r: print('fail batch',i); continue
    for w in r['results']:
        pm=w['ids'].get('pmid','').rsplit('/',1)[-1]
        au=[{'pos':a['author_position'],'name':a['author']['display_name'],'countries':a.get('countries') or [],'corr':a.get('is_corresponding'),'raw':(a.get('raw_affiliation_strings') or [])[:3]} for a in w['authorships']]
        out[pm]=au
    time.sleep(0.3)
json.dump(out,open('openalex_authors.json','w'))
print(len(ids),'ids',len(out),'found')
