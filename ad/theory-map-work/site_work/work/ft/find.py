import json,re,time,urllib.request,xml.etree.ElementTree as ET
h=open('~/ai/KnowledgeMap/ad/apoe4-amyloid-theory-map/index.html',encoding='utf-8').read()
i=h.index('const GENES = ')+14; G,_=json.JSONDecoder().raw_decode(h[i:]); D=G['APOE4']
P=[p for p in D['P'] if p[10]!=2]; print(len(P))
def get(u,raw=False):
    for t in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=90).read()
            return r if raw else r.decode('utf-8','replace')
        except Exception as e: err=e; time.sleep(2*(t+1))
    return None
out=[]
for p in P:
    pm=p[0]; pmc=D['basis'][pm][1]; rec={'pmid':pm,'author':p[1],'year':p[2],'journal':p[3],'title':p[4],'pmc':pmc,'route':D['theories'][p[10]][0],'verdict':D['vds'][p[17]],'result':p[19],'finding':p[11],'license':'','oa_subset':False,'xml_body':False}
    if pmc:
        oa=get('https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id='+pmc) or ''
        m=re.search(r'license="([^"]*)"',oa); rec['oa_subset']='<record' in oa; rec['license']=m.group(1) if m else ''
        x=get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id='+pmc[3:],raw=True)
        if x:
            open(pmc+'.xml','wb').write(x); t=x.decode('utf-8','replace')
            rec['xml_body']='<body' in t; rec['xml_len']=len(t)
            m=re.search(r'<license[^>]*?(?:xlink:href|license-type)="([^"]+)"',t); rec['xml_license']=m.group(1) if m else ''
            m=re.search(r'<copyright-statement>(.*?)</copyright-statement>',t,re.S); rec['copyright']=re.sub(r'<[^>]+>','',m.group(1))[:90] if m else ''
        time.sleep(0.4)
    out.append(rec)
json.dump(out,open('papers.json','w'),ensure_ascii=False,indent=1)
for r in out: print(r['pmid'],r['author'],r['year'],r['journal'][:16],'|',r['pmc'] or '-','| OA:',r['oa_subset'],r['license'],'| body:',r['xml_body'],r.get('xml_len',''),'|',r.get('xml_license','')[:45],'|',r.get('copyright','')[:50])
