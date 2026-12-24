import json,re,time,os,urllib.request,concurrent.futures as cf
h=open('~/ai/KnowledgeMap/ad/apoe4-amyloid-theory-map/index.html',encoding='utf-8').read()
i=h.index('const GENES = ')+14; G,_=json.JSONDecoder().raw_decode(h[i:]); D=G['APOE4']
P=[p for p in D['P'] if p[10]!=2]
def get(u,raw=False,to=45):
    for t in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=to).read()
            return r if raw else r.decode('utf-8','replace')
        except Exception as e: time.sleep(2*(t+1))
    return None
def one(p):
    pm=p[0]; pmc=D['basis'][pm][1]
    rec={'pmid':pm,'author':p[1],'year':p[2],'journal':p[3],'title':p[4],'pmc':pmc,'route':D['theories'][p[10]][0],'verdict':D['vds'][p[17]],'result':p[19],'finding':p[11],'sys':D['sys'][p[6]]}
    e=get(f'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:{pm}%20AND%20SRC:MED&resultType=core&format=json')
    try:
        r=json.loads(e)['resultList']['result'][0]
        rec.update({'epmc_oa':r.get('isOpenAccess'),'epmc_license':r.get('license',''),'epmc_pmcid':r.get('pmcid',''),'doi':r.get('doi',''),'inEPMC':r.get('inEPMC'),'urls':[(u.get('availability'),u.get('documentStyle'),u.get('site')) for u in (r.get('fullTextUrlList',{}) or {}).get('fullTextUrl',[])]})
    except Exception as ex: rec['epmc_err']=str(ex)[:60]
    pmc=pmc or rec.get('epmc_pmcid','')
    rec['pmc']=pmc
    if pmc:
        f=pmc+'.xml'
        if not os.path.exists(f) or os.path.getsize(f)<2000:
            x=get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id='+pmc[3:],raw=True)
            if x: open(f,'wb').write(x)
        if os.path.exists(f):
            t=open(f,encoding='utf-8',errors='replace').read()
            rec['xml_body']='<body' in t; rec['xml_len']=len(t)
            m=re.search(r'<license[^>]*>(.*?)</license>',t,re.S); lic=m.group(0) if m else ''
            u=re.search(r'creativecommons\.org/licenses/([a-z\-]+)/([\d.]+)',lic+t[:0]); rec['xml_cc']=(u.group(1)+' '+u.group(2)) if u else ''
            m=re.search(r'<copyright-statement>(.*?)</copyright-statement>',t,re.S); rec['copyright']=re.sub(r'<[^>]+>','',m.group(1))[:80] if m else ''
            rec['no_xml_note']=bool(re.search(r'does not allow downloading of the full text',t))
    return rec
with cf.ThreadPoolExecutor(3) as ex: out=list(ex.map(one,P))
json.dump(out,open('papers.json','w'),ensure_ascii=False,indent=1)
for r in out: print(r['pmid'],r['author'],r['year'],r['journal'][:13],'|',r['pmc'] or '-','| epmcOA:',r.get('epmc_oa'),r.get('epmc_license',''),'| body:',r.get('xml_body'),r.get('xml_len',''),'| cc:',r.get('xml_cc',''),'|',r.get('copyright','')[:40],'| noxml' if r.get('no_xml_note') else '')
print('n',len(out),'pmc',sum(bool(r['pmc']) for r in out),'body',sum(bool(r.get('xml_body')) for r in out))
