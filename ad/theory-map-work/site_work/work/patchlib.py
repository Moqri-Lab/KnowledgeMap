import json
PATH='../KnowledgeMap/ad/apoe4-amyloid-theory-map/index.html'
def load():
    h=open(PATH,encoding='utf-8').read()
    i=h.index('const GENES = ')+14
    G,n=json.JSONDecoder().raw_decode(h[i:])
    return h[:i],G,h[i+n:],h[i:i+n]
def dump(G): return json.dumps(G,ensure_ascii=False).replace('</','<\\/')
def save(pre,G,post): open(PATH,'w',encoding='utf-8').write(pre+dump(G)+post)
def rep(s,old,new,count=1):
    assert s.count(old)==count, (s.count(old), old[:70])
    return s.replace(old,new)
