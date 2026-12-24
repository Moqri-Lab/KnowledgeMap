import sys,json,csv,io,re; sys.path.insert(0,'.')
from patchlib import *; from rows import *; from counts import counts
pre,G,post,raw=load(); M=json.load(open('meta.json')); R=json.load(open('country_rule.json'))
RATES=[("Saudi Arabia",30.6),("Pakistan",28.1),("Russia",24.9),("China",23.5),("Egypt",18.8),("Malaysia",17.2),("Iran",16.7),("India",15.2)]
NAT="https://doi.org/10.1038/d41586-023-03974-8"; IOA="https://pmc.ncbi.nlm.nih.gov/articles/PMC11781634/"
def wcsv(path,rows):
    o=io.StringIO(newline=''); csv.writer(o,lineterminator='\r\n').writerows(rows)
    open(path,'wb').write(('\ufeff'+o.getvalue()).encode('utf-8'))
excl=[["Gene list","PMID","First author","Last author","Year","Journal","Title","First author: affiliation in a listed country","Basis (first author)","Last author: affiliation in a listed country","Basis (last author)","Call before removal","Route","Route verdict","PubMed link"]]
summary={}
for g in G:
    D=G[g]; T=table(g); out={x['PMID'] for x in T if R[x['PMID']]['hit']}
    for x in T:
        if x['PMID'] in out:
            r=R[x['PMID']]; excl.append([g,x['PMID'],x['First author'],r['last_name'],x['Year'],x['Journal'],x['Title'],'; '.join(r['first']),r['first_basis'],'; '.join(r['last']),r['last_basis'],x['Call'],x.get('Route',''),x.get('Route verdict',''),x['PubMed link']])
    # data table without the removed papers
    f=DD+FILES[g][0]; rows=list(csv.reader(io.StringIO(open(f,'rb').read().decode('utf-8-sig'),newline='')))
    wcsv(f,[rows[0]]+[r for r in rows[1:] if r[0] not in out])
    T=[x for x in T if x['PMID'] not in out]; B=base(g,T)
    before=(len(D['P']),len(D['LM']))
    gone=[(p[1],p[2]) for p in D['P']+D['LM'] if p[0] in out]
    D['P']=[p for p in D['P'] if p[0] not in out]; D['LM']=[p for p in D['LM'] if p[0] not in out]
    for p in D['P']+D['LM']: p[12]=len(set(M[p[0]].get('cited_by',[]))&B)
    lmdrop=[(p[1],p[2],p[12]) for p in D['LM'] if p[12]<D['landmark']]
    D['LM']=[p for p in D['LM'] if p[12]>=D['landmark']]
    keep={p[0] for p in D['P']+D['LM']}
    D['key']=[k for k in D['key'] if k in keep]
    for k in ('verdicts','basis','stories'): D[k]={a:b for a,b in D[k].items() if a in keep or k=='stories' and a not in out}
    D['links']={a:[l for l in ls if l[1] in keep] for a,ls in D['links'].items() if a in keep}
    D['links']={a:ls for a,ls in D['links'].items() if ls}
    old=D['counts']; D['counts']=counts(g,T,old)
    log=D['log']; new={}
    for k,v in log.items():
        if k.startswith('9.'): k='9. first author not in China (the country rule as first applied)'
        if g=='SORL1' and k.startswith('1-2a.'): k='1-2a. SORL1, SORLA or LR11 in title and an amyloid term'
        new[k]=v
        if k.startswith('11.'): new['12. neither first nor last author lists an affiliation in a high-retraction country']=len(T)
    D['log']=new; D['countryrule']={'removed':len(out),'rates':RATES}
    summary[g]={'removed':len(out),'left':len(T),'P':(before[0],len(D['P'])),'LM':(before[1],len(D['LM'])),'gone_from_page':gone,'landmarks_below_threshold':lmdrop,'base':(old['base'],D['counts']['base']),'vd':D['counts']['vd']}
print(json.dumps(summary,ensure_ascii=False,indent=1))
wcsv(DD+'excluded_by_country_rule.csv',excl)
wcsv(DD+'high_retraction_countries.csv',[["Country","Retractions per 10,000 papers","Source of the ranking","Source of the figures"]]+[[c,r,"Van Noorden R. More than 10,000 research papers were retracted in 2023 — a new record. Nature 624, 479–481 (2023). "+NAT,"As quoted in Ioannidis JPA et al., PLoS Biology (2025). "+IOA] for c,r in RATES])
# ---- other genes: static method text
names=", ".join(c for c,_ in RATES[:-1])+" or "+RATES[-1][0]
def sub(s,a,b):
    assert s.count(a)==1,(a,s.count(a)); return s.replace(a,b)
for g,was,prev in (('SORL1',59,None),('TREM2',119,47)):
    D=G[g]; m=D['method']; c=D['counts']; T=table(g); n=len(T); rem=D['countryrule']['removed']
    cc={k:sum(x['Call']==k for x in T) for k in('direct','partial','review','not relevant')}
    m=sub(m,'first author not in China;',f'neither first nor last author lists an affiliation in {names} (the country rule, explained under APOE4);')
    if g=='SORL1': m=sub(m,'59 papers passed.',f'{n} papers passed; the country rule as now applied removed {rem} of the 59 first read (<code>data/excluded_by_country_rule.csv</code>).')
    else: m=sub(m,'119 papers passed. The country rule removes more here than for the other genes: 47 papers.',f'{n} papers passed. The country rule removes more here than for the other genes: 47 papers when it covered first authors in China only, and {rem} more of the 119 first read now that it covers first and last authors in all eight countries (<code>data/excluded_by_country_rule.csv</code>).')
    m=re.sub(r'changed (\d+) of (\d+) calls; its call stands\. Result: [^<]*?not relevant\.',lambda k:f"changed {k.group(1)} of the {k.group(2)} calls made before the country rule was widened; its call stands. Result for the {n} papers now listed: {cc['direct']} direct, {cc['partial']} partly relevant, {cc['review']} reviews, {cc['not relevant']} not relevant.",m,count=1)
    assert 'now listed' in m
    if g=='TREM2':
        k=sum(x['Microglial response']=='Yes' and x['Call'] in('direct','partial') for x in T)
        m,nn=re.subn(r'<b>Response to plaques\.</b> \d+ direct or partly relevant papers',f'<b>Response to plaques.</b> {k} direct or partly relevant papers',m); assert nn==1
    m,nn=re.subn(r'<b>What is shown\.</b>.*?They are in the data table\.',f"<b>What is shown.</b> Of {c['ontopic']} direct papers on a route, the map shows the {len(D['P'])} that make the comparison: {c['vd']['Supports']} support the claim, {c['vd']['Contradicts']} contradict it, {c['vd']['No difference']} found no difference and {c['vd']['Mixed']} are mixed. A finding of no difference counts against the claim, so it is subtracted in the score like a contradiction; a mixed result is shown and not scored. Not shown: {c['vd']['Not compared']} that made no such comparison. They are in the data table.",m,flags=re.S); assert nn==1
    m=sub(m,'first author' if False else 'Papers that do not name '+('SORL1' if g=='SORL1' else 'TREM2')+' in the title are missing.','Papers that do not name '+('SORL1' if g=='SORL1' else 'TREM2')+' in the title are missing, as are papers left out by the country rule.')
    D['method']=m
# ---- APOE4 method (page code)
post=rep(post,'''  <p><b>How they were read.</b> Every one of the ${c.screened} papers''','''  <p><b>Country rule.</b> A paper is left out if its first or last author lists an affiliation in one of the eight countries with the highest retraction rates: ${D.countryrule.rates.map(r=>`${r[0]} (${r[1]})`).join(", ")}, in retractions per 10,000 papers. The list is not my choice: it is the ranking of large research-producing nations in a <i>Nature</i> analysis of two decades of retractions (<a href="https://doi.org/10.1038/d41586-023-03974-8" target="_blank" rel="noopener">Van Noorden 2023</a>), with the figures as quoted by <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC11781634/" target="_blank" rel="noopener">Ioannidis and colleagues 2025</a>. Affiliations are read from PubMed, and from OpenAlex where PubMed gives none for that author, which is common for last authors before 2014. An author with affiliations in two countries counts for both. The rule first covered first authors in China only (the step so named above); widening it removed ${D.countryrule.removed} more papers, listed with the affiliation that counted in <code>data/excluded_by_country_rule.csv</code>. The rule judges a paper by where its authors work and not by its content, so it also removes sound papers.</p>
  <p><b>How they were read.</b> Every one of the ${c.screened+D.countryrule.removed} papers that passed the earlier rules''')
post=rep(post,'''${c.nr} research articles were judged not relevant and are not shown. Full texts were not read.</p>''','''Of the ${c.screened} papers now listed, ${c.nr} research articles were judged not relevant and are not shown. Full texts were not read. The tallies of calls changed by a second reader, given below, were counted before the country rule was widened.</p>''')
post=rep(post,'''as are studies of people only, papers whose first author is in China, low-rated journals''','''as are studies of people only, papers left out by the country rule, low-rated journals''')
save(pre,G,post)
