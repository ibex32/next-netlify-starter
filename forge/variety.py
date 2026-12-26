"""Families that don't look like clones. Real villages were never built from one plan, so the forge plans its variety and then checks it.
python3 forge/variety.py family house house-fen 8 [style=fen]    works out 8 lives as unlike each other (and what we have) as it can, and puts them in the queue. night.py builds them
python3 forge/variety.py alike house-forest                      how close each one is to its nearest relation. Under .20 is a clone: change it or drop it
A recipe joins in by having life(dice, **fixed), which returns one set of options. Think of it as: what kind is it, how big, what is it made of, and what has happened to it since."""
import sys,os,json,glob,struct,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path.insert(0,R); Q=R+'forge/queue.json'; CLONE=.20
def features(L):
    n={}; c={}
    for l in L:
        for k,v in l.items(): (n if isinstance(v,(int,float)) and not isinstance(v,bool) else c).setdefault(k,set()).add(v)
    rows=[]
    for l in L:
        r=[]
        for k in sorted(n): lo,hi=min(n[k]),max(n[k]); r.append(((l.get(k,lo) if isinstance(l.get(k,lo),(int,float)) else lo)-lo)/(hi-lo)*(1.6 if k in('W','D','rise','storeys','wing','size','height') else .7) if hi>lo else 0)
        for k in sorted(c): r+=[(.75 if k in('kind','cover') else .45)*(l.get(k)==v) for v in sorted(map(str,c[k]))]
        rows.append(r)
    return np.array(rows,float)
def spread(life,n,have=(),seed=1,pool=600):
    """draw hundreds, keep the n that sit furthest from each other and from the ones we have"""
    r=np.random.default_rng(seed); P=[life(r) for _ in range(pool)]; F=features(list(have)+P); a,b=F[:len(have)],F[len(have):]; d=np.min(np.linalg.norm(b[:,None]-a[None],axis=2),1) if len(have) else np.linalg.norm(b-b.mean(0),axis=1)*0+np.arange(pool)[::-1]*1e-3; out=[]
    for _ in range(n): i=int(np.argmax(d)); out.append(P[i]); e=np.linalg.norm(b-b[i],axis=1); d=np.minimum(d,e) if len(out)>1 or len(have) else e
    return out
def outline(i,res=.10,span=26,tall=18):
    """what it covers seen from the front, the side and above, in metres, not scaled to fit"""
    h=f'{R}things/{i}/hit.glb'; b=open(h if os.path.exists(h) else h.replace('hit.glb','headset.glb'),'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; rd=lambda a:(lambda A,V:np.frombuffer(B,{5126:np.float32,5123:np.uint16,5125:np.uint32}[A['componentType']],A['count']*dict(SCALAR=1,VEC3=3)[A['type']],V.get('byteOffset',0)+A.get('byteOffset',0)))(j['accessors'][a],j['bufferViews'][j['accessors'][a]['bufferView']]); M=[]; T=[]
    for m in j['meshes']:
        for p in m['primitives']: T.append(rd(p['attributes']['POSITION']).reshape(-1,3)[rd(p['indices']).reshape(-1,3)])
    T=np.concatenate(T); h=np.zeros((int(tall/res),int(span/res)),np.uint8); out=[]
    big=max(1.,np.abs(T).max()/9); T=T/big
    for ax,ay in((0,1),(2,1),(0,2)):
        m=h.copy(); P=np.stack([(T[...,ax]+span/2)/res,(T[...,ay]+(tall/2 if ay==2 else 1))/res],-1).round().astype(np.int32)
        for t in P: cv2.fillConvexPoly(m,t,1)
        out.append(m>0)
    return out
def looks(i):
    m=cv2.imread(f'{R}cards/pics/asset-{i}.jpg')
    if m is None: sys.exit(f'{i} has no picture yet: python3 forge/picture.py {i}')
    m=cv2.GaussianBlur(cv2.resize(m,(48,36)),(0,0),1); return cv2.cvtColor(m,cv2.COLOR_BGR2LAB).astype(float).reshape(-1,3) if m is not None else None
def apart(a,b):
    sh=np.mean([1-(x&y).sum()/max(1,(x|y).sum()) for x,y in zip(a[0],b[0])]); c=min(1,np.abs(a[1]-b[1]).mean()/14) if a[1] is not None and b[1] is not None else 0; return .65*sh+.35*c
def alike(prefix):
    I=sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(f'{R}things/{prefix}-*/asset.json')); D={i:(outline(i),looks(i)) for i in I}; out=[]
    for i in I:
        d=sorted((round(float(apart(D[i],D[k])),3),k) for k in I if k!=i)
        if d: out.append((d[0][0],i,d[0][1]))
    return sorted(out)
def family(recipe,prefix,n,fixed,seed=None):
    from importlib import import_module; import forge_boot
    M=import_module('forge.assets.'+recipe.replace('-','_')); q=json.load(open(Q)); have=[json.load(open(f)).get('options',{}) for f in glob.glob(f'{R}things/{prefix}-*/asset.json')]; have=[h for h in have if 'kind' in h]; used={os.path.basename(os.path.dirname(f)) for f in glob.glob(f'{R}things/*/asset.json')}|{j['id'] for j in q['variants'] if j['state']=='waiting'}; seed=seed or 100+len(used); L=spread(lambda r:M.life(r,**fixed),n,have,seed); names=(f'{prefix}-{c}' for c in 'abcdefghijklmnopqrstuvwxyz'); made=[]
    for k,l in enumerate(L):
        i=next(x for x in names if x not in used); q['variants'].append(dict(do='structure',recipe=recipe,id=i,seed=seed+k*7,options=l,state='waiting',made=[],note='')); made.append(i); print(i,l.get('kind',''),{k:l[k] for k in list(l)[2:9]})
    json.dump(q,open(Q,'w'),indent=1,ensure_ascii=False); return made
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='family': family(a[1],a[2],int(a[3]),{k:v for k,v in(x.split('=') for x in a[4:])})
    else: [print(f"{d:.2f} {'CLONE ' if d<CLONE else '      '}{i:24} nearest {k}") for d,i,k in alike(a[1])]
