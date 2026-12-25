"""Finds things in the kit, and on the free shelves outside it, by meaning as well as by word.
python3 forge/find.py "fabric for car seats" [--level part] [--ours] [-n 8]      look something up
      add --look to judge by picture as well as by words: use it for anything where colour or wear matters
python3 forge/find.py --build                                                    rebuild after adding cards
python3 forge/find.py --plan needs.json                                          for each need: have it, close, fetch it, or make it"""
import sys,os,json,re,math,glob,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IX=ROOT+'/index/'; MODEL='BAAI/bge-small-en-v1.5'; _m=None
LV=dict(matter='material surface',finish='surface finish coating',form='basic form building technique',part='part component object',asset='whole object model',sky='sky lighting environment',person='person',move='movement',tool='tool program command')
def text(c): return f"{c['name']}. {LV.get(c['level'],'')}. "+'. '.join(filter(None,[', '.join(c.get('aka',[])),c.get('says',''),', '.join(c.get('tags',[])[:18])]))
def embed(L,q=False):
    global _m
    if _m is None:
        from fastembed import TextEmbedding; _m=TextEmbedding(MODEL,cache_dir=os.path.expanduser('~/.cache/kit-find'))
    v=np.array(list(_m.query_embed(L) if q else _m.embed(L,batch_size=64)),np.float32); return v/np.linalg.norm(v,axis=1,keepdims=True)
def ours(): return [json.load(open(f)) for f in sorted(glob.glob(ROOT+'/cards/**/*.json',recursive=True))]+[dict(id='tool/'+t['id'],level='tool',name=t['id'].capitalize(),says=t['does']+'. '+t['when'],aka=[],tags=[]) for t in json.load(open(ROOT+'/forge/tools.json'))]
def outside():
    p=IX+'shelf-outside.json'; no=json.load(open(ROOT+'/forge/rejects.json')) if os.path.exists(ROOT+'/forge/rejects.json') else {}      # looked at and turned down
    return [c for c in json.load(open(p)) if c['id'] not in no] if os.path.exists(p) else []
def build(only_ours=False):
    for n,L in(('ours',ours()),('outside',outside())):
        if not L or (only_ours and n!='ours'): continue
        v=embed([text(c) for c in L]); k=127/np.abs(v).max(1,keepdims=True); (v*k).round().astype(np.int8).tofile(IX+n+'.vec'); json.dump([c['id'] for c in L],open(IX+n+'.ids.json','w'),separators=(',',':')); print(n,v.shape)
STOP=set('a an the of for with and to in on or like some that my our is it'.split())
def words(s): return [re.sub(r'(ies)$','y',re.sub(r'(?<=[a-z]{3})s$','',w)) for w in re.findall(r'[a-z0-9]+',s.lower()) if w not in STOP]
_c=None
def seen(L):      # a phrase, as CLIP would picture it
    global _c
    if _c is None:
        from fastembed import TextEmbedding; _c=TextEmbedding('Qdrant/clip-ViT-B-32-text',cache_dir=os.path.expanduser('~/.cache/kit-find'))
    v=np.array(list(_c.embed(L)),np.float32); return v/np.linalg.norm(v,axis=1,keepdims=True)
class Looker:
    """finds by what a thing looks like, from its picture: khaki means khaki, whatever the label says"""
    def __init__(s,ours_only=False):
        s.ids=[]; s.col=[]; V=[]; s.C={c['id']:dict(c,shelf='ours') for c in ours()}; s.C.update({} if ours_only else {c['id']:dict(c,shelf='outside') for c in outside()})
        for n in ('ours',) if ours_only else ('ours','outside'):
            if os.path.exists(IX+n+'.look.json'): j=json.load(open(IX+n+'.look.json')); s.ids+=j['ids']; s.col+=j['colour']; v=np.fromfile(IX+n+'.look.vec',np.int8).reshape(len(j['ids']),-1).astype(np.float32); V.append(v/np.linalg.norm(v,axis=1,keepdims=True))
        s.V=np.concatenate(V)
    def find(s,q,level=None,n=8,words=None):
        a=s.V@seen([q])[0]; a=(a-a.mean())/a.std()
        if words: w={c['id']:x for x,c in words}; a=a+np.array([6*w.get(i,0) for i in s.ids])
        k=[i for i in np.argsort(-a) if s.ids[i] in s.C and (not level or s.C[s.ids[i]]['level'] in level.split(','))][:n]; return [(round(float(a[i]),2),s.C[s.ids[i]],s.col[i]) for i in k]
class Finder:
    def __init__(s,ours_only=False):
        s.C=[]; V=[]
        for n,L in(('ours',ours()),('outside',[] if ours_only else outside())):
            if not L: continue
            ids=json.load(open(IX+n+'.ids.json')); v=np.fromfile(IX+n+'.vec',np.int8).reshape(len(ids),-1).astype(np.float32); D={c['id']:c for c in L}; k=[i for i,x in enumerate(ids) if x in D]; s.C+=[dict(D[ids[i]],shelf=n) for i in k]; V.append(v[k])
        s.V=np.concatenate(V); s.V/=np.linalg.norm(s.V,axis=1,keepdims=True); s.W=[set(words(text(c))) for c in s.C]; s.N=[set(words(c['name']+' '+' '.join(c.get('aka',[])))) for c in s.C]; df={}
        for w in s.W:
            for x in w: df[x]=df.get(x,0)+1
        s.idf=lambda w:math.log(1+len(s.C)/(1+df.get(w,0)))
    def find(s,q,level=None,n=8,vec=None):
        """meaning and words together. Around .6 and over is usually the thing itself, .5 to .6 is a neighbour"""
        try: v=(embed([q],True)[0] if vec is None else vec); m=s.V@v
        except Exception as e: print('no meaning search here ('+type(e).__name__+'), using words only',file=sys.stderr); m=np.full(len(s.C),.6)
        w=words(q); t=sum(s.idf(x) for x in w) or 1; L=np.array([sum(s.idf(x)*(1 if x in s.N[i] else .55 if x in s.W[i] else 0) for x in w)/t for i in range(len(s.C))]); sc=.72*m+.28*L+np.array([.03 if c['shelf']=='ours' else 0 for c in s.C])
        if level: sc=np.where([c['level'] in level.split(',') for c in s.C],sc,-1)
        return [(round(float(sc[i]),3),s.C[i]) for i in np.argsort(-sc)[:n] if sc[i]>0]
def plan(needs,F=None):
    needs=[{'need':x} if isinstance(x,str) else x for x in needs]
    """needs: [{need, level, how: note for making it}]. Says where each will come from."""
    F=F or Finder(); Q=embed([x['need'] for x in needs],True); R=[]
    for x,v in zip(needs,Q):
        o=[r for r in F.find(x['need'],x.get('level'),40,v)]; a=next((r for r in o if r[1]['shelf']=='ours'),None); b=next((r for r in o if r[1]['shelf']=='outside'),None)
        s='have' if a and a[0]>=.595 else 'fetch' if b and b[0]>=.565 else 'make'; R.append(dict(need=x['need'],level=x.get('level'),state=s,ours=a and (a[0],a[1]['id']),outside=b and (b[0],b[1]['id'])))
    return R
def near(card,F=None,k=3):
    """what we already own that is most like a new card: look before adding"""
    F=F or Finder(True); return [(sc,c['id']) for sc,c in F.find(text(card),card['level'],k+1) if c['id']!=card['id']][:k]
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['--build']: build(a[1:]==['ours'])
    elif a[:1]==['--plan']:
        for r in plan(json.load(open(a[1]))): print(f"{r['state']:6}{r['need'][:44]:46}{str(r['ours']):44}{r['outside']}")
    else:
        if '--look' in a:
            lv=a[a.index('--level')+1] if '--level' in a else None; n=int(a[a.index('-n')+1]) if '-n' in a else 8; W=Finder('--ours' in a).find(a[0],lv,400)
            for sc,c,col in Looker('--ours' in a).find(a[0],lv,n,W): print(f"{sc:5.1f} {col} {c['shelf']:8}{c['level']:7}{c['id']:40}{c['name'][:30]}")
            sys.exit()
        lv=a[a.index('--level')+1] if '--level' in a else None; n=int(a[a.index('-n')+1]) if '-n' in a else 8
        for sc,c in Finder('--ours' in a).find(a[0],lv,n): print(f"{sc:.2f} {c['shelf']:8}{c['level']:7}{c['id']:44}{c['name'][:34]:36}{','.join(c.get('tags',[])[:5])}")
