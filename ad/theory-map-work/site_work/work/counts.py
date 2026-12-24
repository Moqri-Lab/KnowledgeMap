import collections as C
from rows import *
def counts(g,T,old):
    c=dict(old); d=[x for x in T if x['Call']=='direct']; on=[x for x in d if x['Route'] in ROUTE]
    c['screened']=len(T); c['ontopic']=len(on); c['partial']=sum(x['Call']=='partial' for x in T)
    c['vd']={v:sum(x['Route verdict']==v for x in on) for v in ['Supports','Contradicts','No difference','Mixed','Not compared']}
    c['base']=len(base(g,T))
    if g=='APOE4':
        c['reviews']=sum(x['Type']=='Review' for x in T); c['revpartial']=sum(x['Call']=='review: partial' for x in T)
        c['nr']=sum(x['Call']=='not relevant' for x in T); c['nostep']=sum(x['Route']=='No step tested' for x in d); c['binding']=sum(x['Route']=='Binding' for x in d)
        c['otherremoval']=len(d)-c['ontopic']-c['nostep']-c['binding']
    else: c['reviews']=sum(x['Call']=='review' for x in T)
    return c
