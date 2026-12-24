"""Anything that is not a gun: model it with the kit, then paint it by hand in numpy with the true position of every texel, so snow lies on top, mud climbs from below and paint wears off the edges."""
import sys,math,json,base64,subprocess; sys.path[:0]=['/home/claude/trench/guns','/home/claude/trench/para']
import numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt; from scipy.spatial import cKDTree
from cnoise import fbm as fb,cells; from triras import raster
A_='/home/claude/trench/site/art/'
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); mixc=lambda c,d,k:c*(1-k[...,None])+np.asarray(d)*k[...,None]
def finish(name,mats,R=2048,aodist=.5,rays=40,ground=None,margin=.0022,dens={},cull=90,shape='CONCAVE',keep=(),estep=.006,partn=('body','wheel','fresh')):
    """join what the kit has built, unwrap it, and record what every texel is"""
    import bpy; from kit import OBJ,solidify,C
    parts=partn; V=[];F=[];N=[];MI=[];PI=[];nv=0
    for o in OBJ:
        solidify(o); m=o.modifiers.new('t','TRIANGULATE'); from kit import apply; apply(o); me=o.data
        for p in me.polygons: p.use_smooth=True
        me.set_sharp_from_angle(angle=math.radians(o['ang'] if 'ang' in o else 35)); o['mi']=mats.index(o['mat']); o['pi']=list(parts).index(o['part'])
    for o in OBJ:
        for k in('mi','pi'): a=o.data.attributes.new(k,'INT','FACE'); a.data.foreach_set('value',[o[k]]*len(o.data.polygons))
        if list(parts).index(o['part'])>0: o.data.transform(__import__('mathutils').Matrix.Translation((40.*list(parts).index(o['part']),3.,0)))
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in OBJ]; C.view_layer.objects.active=OBJ[0]; bpy.ops.object.join(); o=C.view_layer.objects.active; me=o.data
    # throw away every face that nobody outside could ever see
    import trimesh,bmesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; nf=len(me.polygons); vi=np.empty(nf*3,np.int32); me.loops.foreach_get('vertex_index',vi); X=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',X); T_=X.reshape(-1,3)[vi].reshape(-1,3,3); fn=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); ar=np.linalg.norm(fn,axis=1); fn/=np.maximum(ar,1e-12)[:,None]; tm=trimesh.Trimesh(T_.reshape(-1,3),np.arange(nf*3).reshape(-1,3),process=False)
    if ground is not None: g=trimesh.creation.box((300,.01,300)); g.apply_translation((0,ground-.005,0)); tm=trimesh.util.concatenate([tm,g])
    ray=RayMeshIntersector(tm); rng=np.random.default_rng(0); seen=np.zeros(nf); back=np.zeros(nf)
    for k in range(cull):
        w=rng.dirichlet((1,1,1),nf); p=(T_*w[:,:,None]).sum(1); d=rng.normal(size=(nf,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); sg=1 if k%3 else -1; d+=sg*fn*1.02; d/=np.linalg.norm(d,axis=1,keepdims=True); hit=ray.intersects_any(p+sg*fn*.003,d); (seen if sg>0 else back).__iadd__(~hit*(1.5 if sg>0 else 3.))
    mj=np.empty(nf,np.int32); me.attributes['mi'].data.foreach_get('value',mj); kp=np.isin(mj,[mats.index(q) for q in keep]); seen[kp]=np.maximum(seen[kp],cull*.2); bad=np.where(((seen<cull*.012)&(back<cull*.04))|(ar<1e-10))[0]; turn=np.where((seen<cull*.012)&(back>=cull*.04))[0]; print('turned round',len(turn)); bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); fl=[bm.faces[i] for i in turn]; dl_=[bm.faces[i] for i in bad]; bmesh.ops.reverse_faces(bm,faces=fl) if fl else 0; bmesh.ops.delete(bm,geom=dl_,context='FACES'); bm.to_mesh(me); bm.free(); print('hidden faces gone',len(bad),'of',nf) if cull else 0
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58),island_margin=0,area_weight=.2); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    mi=np.empty(len(me.polygons),np.int32); me.attributes['mi'].data.foreach_get('value',mi); pi=np.empty_like(mi); me.attributes['pi'].data.foreach_get('value',pi); uvd=me.uv_layers.active.data
    if True:   # room in the picture goes to what can be seen best: each island by how open it is to the world
        U=np.empty(len(me.loops)*2,np.float32); uvd.foreach_get('uv',U); U=U.reshape(-1,3,2); vj=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vj); vj=vj.reshape(-1,3); par=np.arange(len(U)); 
        def fd(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        ed={}
        for f_ in range(len(U)):
            for a in range(3):
                b=(a+1)%3; p,q=[(int(vj[f_,c]),*np.round(U[f_,c]*4096).astype(int)) for c in(a,b)]; k=(min(p,q),max(p,q))
                if k in ed: par[fd(f_)]=fd(ed[k])
                else: ed[k]=f_
        isl=np.array([fd(i) for i in range(len(U))]); op=np.delete(np.maximum(seen,back*.6),bad)/max(cull,1) if cull else np.ones(len(U)); sm=np.bincount(isl,op,len(U))/np.maximum(np.bincount(isl,minlength=len(U)),1); k=np.clip(np.sqrt(sm*2.6),.38,1)[isl]*np.array([dens.get(mats[a],1)*dens.get(parts[b],1) for a,b in zip(mi,pi)]); mk=np.array([k[isl==i].mean() for i in np.unique(isl)]); kk=np.zeros(len(U)); kk[np.unique(isl)]=mk; U*=kk[isl][:,None,None].astype(np.float32); uvd.foreach_set('uv',U.ravel()); print('islands',len(mk))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=margin,shape_method=shape); bpy.ops.object.mode_set(mode='OBJECT')
    nl=len(me.loops); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); N=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); U=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',U); U=U.reshape(-1,2)
    lp=np.repeat(pi,3); Q=P[vi].copy(); Q[:,0]-=40.*lp; Q[lp>0,1]-=3.; print(name,'tris',len(pi),'by part',np.bincount(pi),'uv use',(lambda T:round(float(np.abs((T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1])).sum()/2),2))(U.reshape(-1,3,2)))
    at=np.c_[Q,N,np.repeat(mi,3),lp].astype(np.float32); o_,m_=raster(at,np.arange(nl).reshape(-1,3),U.reshape(-1,3,2)*R,R,R)[:2]; B=o_.reshape(R,R,-1); M=np.asarray(m_).reshape(R,R)>0
    ii=edt(~M,return_distances=False,return_indices=True); B=B[ii[0],ii[1]]; n=B[...,3:6]; n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6)
    # light that gets in: rays against the whole thing (wheels where the game will put them do not matter)
    import trimesh; tm=trimesh.Trimesh(P[vi],np.arange(nl).reshape(-1,3),process=False); 
    if ground is not None: g=trimesh.creation.box((200,.01,200)); g.apply_translation((0,ground-.005,0)); tm=trimesh.util.concatenate([tm,g])
    from trimesh.ray.ray_pyembree import RayMeshIntersector; ray=RayMeshIntersector(tm); r2=R//2; sel=M[::2,::2]; p0=B[::2,::2][sel]; o3=p0[:,:3].copy(); o3[:,0]+=40.*np.round(p0[:,7]); o3[p0[:,7]>.5,1]+=3.; n3=p0[:,3:6]; rng=np.random.default_rng(1); hit=np.zeros(len(o3),np.float32); wsum=np.zeros(len(o3),np.float32)
    for k in range(rays):
        d=rng.normal(size=o3.shape).astype(np.float32); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d+n3*1.02; d/=np.linalg.norm(d,axis=1,keepdims=True); h=ray.intersects_first(o3+n3*.004,d) if False else None
        loc=ray.intersects_id(o3+n3*.004,d,multiple_hits=False,return_locations=True); idx=loc[1]; dist=np.linalg.norm(loc[2]-(o3+n3*.004)[idx],axis=1); hit[idx]+=np.clip(1-dist/aodist,0,1)**.6
    ao=np.ones((r2,r2),np.float32); ao[sel]=1-hit/rays; i2=edt(~sel,return_distances=False,return_indices=True); ao=ao[i2[0],i2[1]]; ao=cv2.bilateralFilter(ao,7,.12,3); ao=cv2.resize(ao,(R,R),interpolation=cv2.INTER_LINEAR)
    # how near an outside edge
    bm=__import__('bmesh').new(); bm.from_mesh(me); E=[]
    for e in bm.edges:
        if len(e.link_faces)==2 and e.is_convex and e.calc_face_angle(0)>.30:
            a,b=e.verts[0].co,e.verts[1].co; k=max(2,int((b-a).length/estep)+1); E+=[tuple(a.lerp(b,t)) for t in np.linspace(0,1,k)]
    bm.free(); q=B[...,:3].copy(); q[...,0]+=40.*np.round(B[...,7]); q[...,1]+=3.*(B[...,7]>.5); d=np.full(M.shape,9.,np.float32); d[M]=cKDTree(np.array(E)).query(q[M],workers=-1)[0] if E else 9
    np.savez(f'/tmp/prop_{name}.npz',P=B[...,:3],N=n,mi=np.round(B[...,6]).astype(np.int8),pi=np.round(B[...,7]).astype(np.int8),M=M,ao=ao,edge=d,Q=Q,NL=N,U=U,lp=lp,fm=mi)
def load(name): z=np.load(f'/tmp/prop_{name}.npz'); return {k:z[k] for k in z.files}
def stencil(s,h,font=None,pad=.15):
    f=ImageFont.truetype(font or '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',120); b=f.getbbox(s); im=Image.new('L',(b[2]+20,170),0); ImageDraw.Draw(im).text((10,10),s,255,font=f); a=np.asarray(im).astype(np.float32)/255; r=np.where(a.max(1)>.1)[0]; a=a[r[0]:r[-1]+1]; return a,h,h*a.shape[1]/a.shape[0]
def put(st,u,v):
    """read a stencil at planar coordinates (metres, centred)"""
    a,h,w=st; return cv2.remap(a,((u/w+.5)*a.shape[1]).astype(np.float32),((.5-v/h)*a.shape[0]).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
def star(u,v,r):
    q=np.zeros(u.shape,bool); pts=[(r*(1 if k%2==0 else .382)*math.sin(k*math.pi/5),r*(1 if k%2==0 else .382)*math.cos(k*math.pi/5)) for k in range(10)]; S=256; im=Image.new('L',(S,S),0); ImageDraw.Draw(im).polygon([((x/r*.5+.5)*S,(.5-y/r*.5)*S) for x,y in pts],fill=255); return cv2.remap(np.asarray(im).astype(np.float32)/255,((u/r*.5+.5)*S).astype(np.float32),((.5-v/r*.5)*S).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
def save(name,D,C,H,Rr,Me,q=(86,86,82),osize=2,alpha=None):
    M,P=D['M'],D['P']; R=M.shape[0]; dl=lambda ax:np.linalg.norm(np.stack([np.gradient(P[...,k],axis=ax) for k in range(3)],-1),axis=2); du,dv=dl(1),dl(0); md=np.median(du[M]); inn=cv2.erode(M.astype(np.uint8),np.ones((3,3)))>0
    hx=np.where(inn,np.clip(np.gradient(H,axis=1)/np.clip(du,md*.3,md*4),-1.5,1.5),0); hy=np.where(inn,np.clip(np.gradient(H,axis=0)/np.clip(dv,md*.3,md*4),-1.5,1.5),0); nz=1/np.sqrt(1+hx**2+hy**2); print(name,'mm per texel',round(float(md*1000),2))
    out=lambda a,f,qq:Image.fromarray((np.clip(a[::-1],0,1)*255+.5).astype(np.uint8)).save(A_+f,quality=qq,method=6); srgb=np.where(C<=.0031308,C*12.92,1.055*np.clip(C,0,1)**(1/2.4)-.055)
    out(srgb if alpha is None else np.dstack([srgb,alpha]),f'prop_{name}.webp',q[0]); out(np.stack([-hx*nz*.5+.5,-hy*nz*.5+.5,nz*.5+.5],-1),f'prop_{name}_n.webp',q[1]); o=np.stack([D['ao'],Rr,Me],-1).astype(np.float32); out(cv2.resize(o,(R//osize,R//osize),interpolation=cv2.INTER_AREA),f'prop_{name}_o.webp',q[2])
def mesh(name,D,scale,lods=((1,0),),out=None):
    Q,N,U,lp=D['Q'],D['NL'],D['U'],D['lp']; key=np.c_[np.round(Q*scale),np.round(N*100),np.round(U*8192),lp].astype(np.int64); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1,3); pv=lp[::3]; b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode()
    assert np.abs(Q*scale).max()<32767,(np.abs(Q).max(),scale); g=dict(scale=scale,p=b(np.round(Q[ix]*scale),'<i2'),n=b(np.round(N[ix]*127),'i1'),u=b(np.round(np.clip(U[ix],0,1)*65535),'<u2'),parts=[b(inv[pv==k],'<u4') for k in range(int(pv.max())+1)]); print(name,'verts',len(ix),'tris',len(inv)); return g
