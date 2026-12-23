import json,re,os,time,html,urllib.request
P=json.load(open('papers.json'))
def get(u):
    for t in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'literature-map-script'}),timeout=60).read().decode('utf-8','replace')
        except Exception as e: err=e; time.sleep(3*(t+1))
    return ''
for r in P:
    if not r['pmc'] or r.get('xml_body'): continue
    h=get(f"https://pmc.ncbi.nlm.nih.gov/articles/{r['pmc']}/")
    m=re.search(r'<section[^>]*class="[^"]*body main-article-body[^"]*".*?</section>\s*(?=<footer|</article)',h,re.S) or re.search(r'<article.*?</article>',h,re.S)
    body=m.group(0) if m else ''
    body=re.sub(r'<(script|style|nav|button|svg)[^>]*>.*?</\1>','',body,flags=re.S)
    body=re.sub(r'<section[^>]*id="(ref-list|references|Bib)[^"]*".*?</section>','',body,flags=re.S)
    body=re.sub(r'<h(\d)[^>]*>(.*?)</h\1>',lambda k:'\n\n'+'#'*min(int(k.group(1))+0,5)+' '+re.sub(r'<[^>]+>','',k.group(2))+'\n\n',body,flags=re.S)
    body=re.sub(r'</(p|div|li|tr|figcaption)>','\n',body); t=html.unescape(re.sub(r'<[^>]+>','',body)); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n\n',t).strip()
    lic=re.search(r'(creativecommons\.org/licenses/[a-z\-]+/[\d.]+)',h)
    cp=re.search(r'Copyright[^<]{0,120}',h)
    words=len(t.split()); has=bool(re.search(r'\b(Results|RESULTS|Materials and Methods|MATERIALS AND METHODS|Experimental Procedures)\b',t))
    r['html_words']=words; r['html_has_sections']=has; r['html_cc']=lic.group(1) if lic else ''; r['html_copyright']=html.unescape(cp.group(0)).strip() if cp else ''
    if words>1500 and has:
        fn=f"text/{r['pmid']}_{r['author'].replace(' ','')}_{r['year']}.md"
        open(fn,'w',encoding='utf-8').write(f"# {r['title']}\n\n{r['author']} et al., {r['journal']} ({r['year']}). PMID {r['pmid']}, {r['pmc']}. https://pmc.ncbi.nlm.nih.gov/articles/{r['pmc']}/\n\nCopyright: {r['html_copyright'] or 'see the PMC page'}\n\nLicence: {r['html_cc'] or 'none stated on the PMC page'}\n\n"+t); r['text_file']=fn
    print(r['author'],r['year'],r['pmc'],'words',words,'sections',has,'| cc:',r['html_cc'][-22:],'|',r['html_copyright'][:60],'| captcha' if 'captcha' in h.lower() and words<300 else '')
    time.sleep(1)
json.dump(P,open('papers.json','w'),ensure_ascii=False,indent=1)
print('texts:',sum('text_file' in r for r in P))
