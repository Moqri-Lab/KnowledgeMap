import csv,json,sys,collections as C
D=sys.argv[1]
OA=json.load(open('openalex_authors.json'))
LIST={'SA','PK','RU','CN','EG','MY','IR','IN'}
for f in ['candidates_screened.csv','sorl1_candidates_screened.csv','trem2_candidates_screened.csv']:
    rows=list(csv.DictReader(open(D+'/'+f,encoding='utf-8-sig')))
    hit=[];noinfo={'first':0,'last':0,'both':0}; single=0
    for x in rows:
        au=OA.get(x['PMID'],[])
        if not au: noinfo['both']+=1; continue
        fa=au[0]; la=au[-1]
        if len(au)==1: single+=1
        if not fa['countries']: noinfo['first']+=1
        if not la['countries']: noinfo['last']+=1
        fc=set(fa['countries']); lc=set(la['countries'])
        if (fc|lc)&LIST:
            hit.append((x,fc,lc))
    print(f, len(rows),'hits',len(hit),'noinfo',noinfo,'single-author',single)
    print('  by which:',C.Counter(('F' if fc&LIST else '')+('L' if lc&LIST else '') for x,fc,lc in hit), C.Counter(c for x,fc,lc in hit for c in (fc|lc)&LIST))
    print('  calls:',C.Counter(x['Call'] for x,_,_ in hit))
    for x,fc,lc in hit:
        onmap = x['Call']=='direct' and x.get('Route verdict') in('Supports','Contradicts','No difference','Mixed')
        if x['Call']=='direct': print('   ',x['PMID'],x['First author'],x['Year'],x['Journal'][:20],'| csv country:',x['First-author country'],'| F',sorted(fc),'L',sorted(lc),'|',x['Route'],'|',x.get('Route verdict'))
    # check agreement between csv first-author country and openalex
