"""Adds eyes to the index: fetches a small picture of everything on the outside shelves, and describes each by what it looks like (CLIP), plus its average colour.
python3 forge/looks.py <picture folder>     Our own cards use cards/pics/<level>-<name>.jpg"""
import sys,os,json,glob,urllib.request,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1]; os.makedirs(D,exist_ok=True); UA={'User-Agent':'RuddlerKit/1.0 (personal project)'}; L=json.load(open('index/shelf-outside.json'))
def url(i): s,n=i.split('/',1); return f'https://cdn.polyhaven.com/asset_img/thumbs/{n}.png?width=256&height=256' if s=='polyhaven' else f'https://acg-media.struffelproductions.com/file/ambientCG-Web/media/thumbnail/256-JPG-242424/{n}.jpg'
def get(c):
    f=f"{D}/{c['id'].replace('/','__')}.jpg"
    if os.path.exists(f): return f
    for _ in range(2):
        try:
            i=cv2.imdecode(np.frombuffer(urllib.request.urlopen(urllib.request.Request(url(c['id']),headers=UA),timeout=30).read(),np.uint8),cv2.IMREAD_UNCHANGED)
            if i.ndim==3 and i.shape[2]==4: a=i[...,3:]/255.; i=(i[...,:3]*a+60*(1-a)).astype(np.uint8)
            cv2.imwrite(f,i if i.ndim==3 else cv2.cvtColor(i,cv2.COLOR_GRAY2BGR),[1,88]); return f
        except Exception: pass
def run(name,ids,files):
    from fastembed import ImageEmbedding
    k=[i for i,f in enumerate(files) if f]; M=ImageEmbedding('Qdrant/clip-ViT-B-32-vision',cache_dir=os.path.expanduser('~/.cache/kit-find')); v=np.array(list(M.embed([files[i] for i in k],batch_size=32)),np.float32); v/=np.linalg.norm(v,axis=1,keepdims=True)
    col=[]
    for i in k: m=cv2.imread(files[i]); h,w=m.shape[:2]; m=m[h//3:h*2//3,w//3:w*2//3].reshape(-1,3).mean(0)[::-1]; col.append('#%02x%02x%02x'%tuple(int(x) for x in m))
    (v*127/np.abs(v).max(1,keepdims=True)).round().astype(np.int8).tofile(f'index/{name}.look.vec'); json.dump(dict(ids=[ids[i] for i in k],colour=col),open(f'index/{name}.look.json','w'),separators=(',',':')); print(name,v.shape,flush=True)
if '--ours' not in sys.argv:
    with ThreadPoolExecutor(16) as P: F=list(P.map(get,L))
    print('pictures',sum(1 for f in F if f),'of',len(L),flush=True); run('outside',[c['id'] for c in L],F)
O=[json.load(open(f)) for f in sorted(glob.glob('cards/*/*.json'))]; f=lambda c:'cards/pics/'+c['id'].replace('/','-')+'.jpg'; O=[c for c in O if os.path.exists(f(c))]
if O: run('ours',[c['id'] for c in O],[f(c) for c in O])
