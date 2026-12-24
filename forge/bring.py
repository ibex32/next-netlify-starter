"""Brings a finished scan off the free shelf into the kit: PC, headset and far versions, an exact hit shape, its pictures, and a card.
python3 forge/bring.py fern_02 [our-name] [--split] [--pc 12000] [--matter timber]     Poly Haven models only (all CC0)"""
import sys,json,urllib.request,cv2,re; from forge_boot import *; from forge.structure import stray; from recipes_glb import glb
UA={'User-Agent':'RuddlerKit/1.0 (personal project)'}; DL=os.environ.get('KIT_DL','/home/claude/dl/models/'); rd=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read()
def fetch(n,res='2k'):
    d=f'{DL}{n}/'; j=json.loads(rd(f'https://api.polyhaven.com/files/{n}'))['gltf'][res]['gltf']; L=[(j['url'],n+'.gltf')]+[(v['url'],p) for p,v in j['include'].items()]
    for u,p in L:
        if '..' in p or p.startswith('/'): raise ValueError('odd path '+p)
        f=d+p; os.makedirs(os.path.dirname(f),exist_ok=True)
        if not os.path.exists(f): open(f,'wb').write(rd(u))
    return d+n+'.gltf'
def pictures(o,D,k,size):
    """the material's pictures, in the kit's three-file form"""
    m=o.active_material; T={}
    for nd in m.node_tree.nodes:
        if nd.type!='TEX_IMAGE' or not nd.image: continue
        f=os.path.basename(nd.image.filepath or nd.image.name).lower(); key='n' if 'nor' in f else 'a' if 'alpha' in f or 'opacity' in f or 'mask' in f else 'orm' if re.search('arm|orm|rough|metal|_ao',f) else 'c'; T.setdefault(key,bpy.path.abspath(nd.image.filepath))
    rs=lambda i:cv2.resize(i,(size,size),interpolation=cv2.INTER_AREA) if i.shape[0]>size else i; cut=False; q=lambda v:[cv2.IMWRITE_WEBP_QUALITY,v]
    c=cv2.imread(T['c'],cv2.IMREAD_UNCHANGED); 
    if 'a' in T: a=cv2.imread(T['a'],0); c=np.dstack([c[...,:3],cv2.resize(a,(c.shape[1],c.shape[0]))]); 
    if c.shape[2]==4: cut=bool((c[...,3]<128).mean()>.02); c=c if cut else c[...,:3]
    cv2.imwrite(f'{D}{k}_c.webp',rs(c),q(88)); 
    if 'n' in T: cv2.imwrite(f'{D}{k}_n.webp',rs(cv2.imread(T['n'])),q(90))
    if 'orm' in T: cv2.imwrite(f'{D}{k}_orm.webp',rs(cv2.imread(T['orm'])),q(84))
    return dict(cut=cut,n='n' in T,orm='orm' in T)
def mesh(o,ratio):
    d=o.modifiers.get('d') or o.modifiers.new('d','DECIMATE'); d.ratio=ratio; dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(o.matrix_world); return m
def data(m,off):
    m.calc_loop_triangles(); n=len(m.loop_triangles); L=np.empty(n*3,np.int32); m.loop_triangles.foreach_get('loops',L); vi=np.empty(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',vi); P=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',P); P=P.reshape(-1,3)-off; N=np.empty(len(m.loops)*3,np.float32); m.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); U=np.empty(len(m.loops)*2,np.float32); m.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2)
    K=np.round(np.concatenate([P[vi],np.round(N,2),U],1),4); q,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); v=vi[ix]; u=U[ix]*[1,-1]+[0,1]; return dict(p=(P[v][:,[0,2,1]]*[1,1,-1]).astype(np.float32),n=np.clip(np.round(N[ix][:,[0,2,1]]*[1,1,-1]*127),-127,127).astype(np.int8),u=u.astype(np.float32),i=inv.ravel()[L])
def run(n,name=None,split=False,pc=14000,matter='timber',soft=False,size=0):
    f=fetch(n); fresh(); bpy.ops.import_scene.gltf(filepath=f); O=[o for o in bpy.data.objects if o.type=='MESH']; name=name or re.sub(r'_0?(\d+)$',r'-\1',n.lower()).replace('_','-'); G={}
    for o in O:
        if split: k=o; 
        else: k=None
        G.setdefault(k.name if k else '',[]).append(o)
    info=json.loads(rd(f'https://api.polyhaven.com/info/{n}')); made=[]; mats={}; base=ROOT+f'things/{name}/'; os.makedirs(base,exist_ok=True)
    d_=json.loads(rd(f'https://api.polyhaven.com/info/{n}')).get('dimensions') or [2000]; size=size or (2048 if max(d_)>1200 else 1024)      # small things do not need big pictures
    for o in O:
        if o.active_material.name not in mats: k=f'm{len(mats)}'; mats[o.active_material.name]=(k,pictures(o,base,k,size))
    for gi,(g,L) in enumerate(G.items()):
        id_=name+('-'+'abcdefghijklmnopqrstuvwxyz'[gi] if len(G)>1 else ''); D=ROOT+f'things/{id_}/'; os.makedirs(D,exist_ok=True); P=np.array([tuple(o.matrix_world@v.co) for o in L for v in o.data.vertices]); off=np.array([P[:,0].mean(),P[:,1].mean(),np.percentile(P[:,2],2 if not soft else .5)]) if len(G)>1 else np.array([0,0,min(0,P[:,2].min())*0]); T=sum(len(p.vertices)-2 for o in L for p in o.data.polygons); tiers={}; A={}
        for t,want_ in(('pc',pc),('headset',max(300,pc//5)),('far',max(60,pc//50)),('hit',max(400,pc//4))):
            if t=='hit' and soft: continue
            M={}; q=min(1,want_/T); H={}
            for o in L: m=mesh(o,q); k=mats[o.active_material.name][0]; x=data(m,off); M.setdefault(k,[]).append(x); ob=bpy.data.objects.new('x',m); H[f'{k}{len(H)}']=ob
            J={}
            for k,X in M.items(): c=0; I=[]; [(I.append(x['i']+c),c:=c+len(x['p'])) for x in X]; J[k]=dict(p=np.concatenate([x['p'] for x in X]),n=np.concatenate([x['n'] for x in X]),u=np.concatenate([x['u'] for x in X]),i=np.concatenate(I))
            if t=='pc': A=H
            if t=='hit': hs=stray(A,H,4000)
            tiers[t]=dict(triangles=int(sum(len(x['i'])//3 for x in J.values())),pieces=len(J),mb=glb(D+t+'.glb',J))
        fl=[] if soft else [m for m,q in(('hit shape strays',hs['most']>40),) if q]; card=dict(id=id_,kind='scan',state='needs a look' if fl else 'new',faults=fl,matter=matter,soft=soft,pictures='' if len(G)==1 else name,materials={k:v for k,v in mats.values()},size=[round(float(x),2) for x in np.ptp(P,axis=0)[[0,2,1]]],tiers=tiers,**({} if soft else dict(hit_strays_mm=hs)),source=f'polyhaven/{n}'); json.dump(card,open(D+'asset.json','w'),indent=1)
        made.append(id_); print(id_,T,'->',{t:v['triangles'] for t,v in tiers.items()},'' if soft else hs,flush=True)
    return made
if __name__=='__main__':
    a=sys.argv[1:]; o=lambda k,d:a[a.index(k)+1] if k in a else d; p=[x for i,x in enumerate(a) if not x.startswith('--') and (i==0 or not a[i-1] in('--pc','--matter','--size'))]; run(p[0],p[1] if len(p)>1 else None,'--split' in a,int(o('--pc',14000)),o('--matter','timber'),'--soft' in a,int(o('--size',0)))
