# Build a page row for a paper from the data table plus PubMed/iCite metadata.
import csv,json
DD='../KnowledgeMap/ad/apoe4-amyloid-theory-map/data/'
FILES={'APOE4':('candidates_screened.csv',{'direct','partial','review: central','review: partial'}),'SORL1':('sorl1_candidates_screened.csv',{'direct','partial','review'}),'TREM2':('trem2_candidates_screened.csv',{'direct','partial','review'})}
ROUTE={'Aggregation in solution':0,'Export to blood':1,'Deposit formation':2,'Vessel-wall amyloid':2,'Production':3,'Breakdown by cells':4,'Clearance from brain':5}
AV={'Isoform':0,'Amount':1,'Structure or fragment':2,'Lipidation':3,'Presence only':4,'Blocking the apoE–Aβ contact':5,'Cell source':6,'Rare variant':7,'Other':8}
VDS=['Supports','Contradicts','No difference','Mixed','Not compared']
def table(g):
    f=FILES[g][0]; return list(csv.DictReader(open(DD+f,encoding='utf-8-sig')))
def base(g,rows=None): return {x['PMID'] for x in (rows or table(g)) if x['Call'] in FILES[g][1]}
def row(g,D,x,M,B):
    m=M[x['PMID']]; cited=len(set(m.get('cited_by',[]))&B)
    sysi=D['sys'].index(x['System'])
    if g=='APOE4':
        return [x['PMID'],x['First author'],int(x['Year']),x['Journal'],x['Title'],1,sysi,D['cmp'].index(x['Comparison']),D['cau'].index(x['Cause']),1 if x['Amyloid measured']=='Yes' else 0,ROUTE[x['Route']],x['Key finding'],cited,x['APOE4 result'],int(m['sort'][5:7]),AV[x['ApoE variable']],x['Aβ step'],VDS.index(x['Route verdict']),('' if x['ApoE effect'] in('','Not stated') else x['ApoE effect']),x['Route result']]
    return [x['PMID'],x['First author'],int(x['Year']),x['Journal'],x['Title'],1,sysi,0,0,1,ROUTE[x['Route']],x['Key finding'],cited,'',0,0,x['Route'],VDS.index(x['Route verdict']),'',x['Route result']]
