"""Brings a surface off the free shelves (CC0) into the kit's materials, and recolours it if asked, so one scan can become several looks.
python3 forge/matter.py polyhaven/reed_roof_04 roof/thatch --size 2 --name "Reed thatch" --says "old grey reed thatch" [--tags roof,house] [--tint .9,.85,.7] [--dark .8] [--grey .3] [--turn]
python3 forge/matter.py matter/plaster/rough plaster/soot --dark .5 ...      recolours one we already have"""
import sys,os,json,io,zipfile,urllib.request,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; UA={'User-Agent':'RuddlerKit/1.0 (personal project)'}; get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read(); img=lambda b,f=1:cv2.imdecode(np.frombuffer(b,np.uint8),f)
def fetch(src):
    s,n=src.split('/',1)
    if s=='matter': f=R+'materials/'+n.replace('/','-')+'_'; return cv2.imread(f+'c.webp'),cv2.imread(f+'n.webp'),cv2.imread(f+'orm.webp'),n
    if s=='polyhaven':
        J=json.loads(get('https://api.polyhaven.com/files/'+n)); u=lambda *k:next((J[q]['2k']['jpg']['url'] for q in k if q in J),None); c=img(get(u('Diffuse','col_01','coll1','diff_png'))); nr=img(get(u('nor_gl'))); ro=img(get(u('Rough')),0); ao=img(get(u('AO')),0) if u('AO') else np.full(ro.shape,255,np.uint8)
    else:
        z=zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={n}_2K-JPG.zip'))); g=lambda k,f=1:next((img(z.read(x),f) for x in z.namelist() if x.endswith(k+'.jpg')),None); c,nr,ro,ao=g('_Color'),g('_NormalGL'),g('_Roughness',0),g('_AmbientOcclusion',0); ao=np.full(ro.shape,255,np.uint8) if ao is None else ao
    return c,nr,cv2.merge([np.zeros_like(ro),ro,ao]),src      # blue metal, green rough, red shade
def main(a):
    o=lambda k,d=None:a[a.index(k)+1] if k in a else d; c,n,orm,frm=fetch(a[0]); q=2048; c,n,orm=[cv2.resize(x,(q,q),interpolation=cv2.INTER_AREA) for x in(c,n,orm)]
    if '--turn' in a: c,orm=[cv2.rotate(x,cv2.ROTATE_90_CLOCKWISE) for x in(c,orm)]; n=cv2.rotate(n,cv2.ROTATE_90_CLOCKWISE); b,g,r=cv2.split(n); n=cv2.merge([b,255-r,g])      # the bumps turn with the picture
    f=c.astype(np.float32)
    if '--grey' in a: k=float(o('--grey')); L=f@np.array([.11,.59,.30],np.float32); f=f*(1-k)+L[...,None]*k
    if '--tint' in a: f*=np.array([float(x) for x in o('--tint').split(',')][::-1],np.float32)
    if '--dark' in a: f*=float(o('--dark'))
    c=np.clip(f,0,255).astype(np.uint8); m,l=a[1].split('/'); p=f'{R}materials/{m}-{l}_'; cv2.imwrite(p+'c.webp',c,[64,86]); cv2.imwrite(p+'n.webp',n,[64,90]); cv2.imwrite(p+'orm.webp',orm,[64,84]); K=json.load(open(R+'kit.json')); S=float(o('--size',2)); nm=o('--name',l); src={'polyhaven':'Poly Haven','ambientcg':'ambientCG'}.get(a[0].split('/')[0],'made'); K['matter'].setdefault(m,dict(name=m.capitalize(),sounds=o('--sounds','stone'),looks={}))['looks'][l]=dict(name=nm,size=[S,S],**{'from':src}); json.dump(K,open(R+'kit.json','w'),indent=1,ensure_ascii=False)
    os.makedirs(R+'cards/matter',exist_ok=True); json.dump(dict(id=f'matter/{m}/{l}',level='matter',name=nm,says=o('--says',''),aka=[],tags=o('--tags','').split(','),size=[S,S],source=a[0],licence='CC0' if src!='made' else 'ours',state='new',**{'from':src}),open(f'{R}cards/matter/{m}-{l}.json','w'),indent=1,ensure_ascii=False); cv2.imwrite(f'{R}cards/pics/matter-{m}-{l}.jpg',cv2.resize(c,(320,320),interpolation=cv2.INTER_AREA)); print(a[1],'from',a[0],'mean colour',c.mean((0,1)).round()[::-1])
if __name__=='__main__': main(sys.argv[1:])
