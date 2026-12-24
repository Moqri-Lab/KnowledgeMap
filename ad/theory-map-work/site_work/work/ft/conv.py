import json,re,os,xml.etree.ElementTree as ET
P=json.load(open('papers.json')); os.makedirs('text',exist_ok=True)
def txt(e):
    return re.sub(r'\s+',' ',''.join(e.itertext())).strip()
def walk(e,out,depth=2):
    for c in e:
        tag=c.tag.split('}')[-1]
        if tag=='sec':
            t=c.find('title')
            if t is not None: out.append('\n'+'#'*min(depth,5)+' '+txt(t)+'\n')
            walk(c,out,depth+1)
        elif tag=='p':
            # drop inline citations markup but keep text
            out.append(txt(c)+'\n')
        elif tag in('fig','table-wrap'):
            lab=c.find('label'); cap=c.find('caption')
            out.append(f"[{txt(lab) if lab is not None else tag}] {txt(cap) if cap is not None else ''}\n")
            if tag=='table-wrap':
                for tr in c.iter('tr'): out.append(' | '.join(txt(td) for td in tr)+'\n')
        elif tag in('title','label'): pass
        elif tag in('supplementary-material','ref-list','ack'): pass
        else: walk(c,out,depth)
made=[]
for r in P:
    if not r.get('xml_body'): continue
    root=ET.parse(r['pmc']+'.xml').getroot(); art=root.find('.//article')
    lic=''.join(txt(l) for l in art.iter('license'))[:400]; cs=art.find('.//copyright-statement')
    out=[f"# {txt(art.find('.//article-title'))}\n", f"{r['author']} et al., {r['journal']} ({r['year']}). PMID {r['pmid']}, {r['pmc']}. https://pmc.ncbi.nlm.nih.gov/articles/{r['pmc']}/\n", f"Copyright: {txt(cs) if cs is not None else 'not stated in the record'}\n", f"Licence: {lic or 'none stated in the PMC record'}\n", "\n## Abstract\n"]
    for a in art.iter('abstract'): walk(a,out,3); 
    b=art.find('.//body'); walk(b,out,2)
    fn=f"text/{r['pmid']}_{r['author'].replace(' ','')}_{r['year']}.md"; open(fn,'w',encoding='utf-8').write('\n'.join(out)); r['text_file']=fn; r['license_text']=lic
    made.append((fn,len('\n'.join(out)),lic[:110]))
json.dump(P,open('papers.json','w'),ensure_ascii=False,indent=1)
for m in made: print(m)
print([ (r['author'],r['year'],r.get('urls')) for r in P if not r['pmc']])
