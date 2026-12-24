"""US glove, wool, leather palm, tucked in a jacket cuff. Own baker: knit, seams and folds follow the hand in its resting place."""
import sys,math; sys.path.insert(0,'/home/claude/trench/guns'); sys.path.insert(0,'/home/claude/trench/para')
import bpy,bmesh,numpy as np; from mathutils import Vector; from PIL import Image; import cv2; from triras import raster
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
G_='/home/claude/trench/guns/'; A_='/home/claude/trench/site/art/'; D=np.load(G_+'hands.npz'); R=D['rest'].astype(float); P=D['open'].astype(float); H=D['Hr']; e,w=D['joints_'][:2].astype(float); L=np.linalg.norm(w-e); ax=(w-e)/L
F0=np.array([-.4348,-.4673,.7698]); N0=np.array([.7466,-.6650,.0180]); W0=np.cross(F0,N0)
ids=np.unique(H); rem=-np.ones(len(R),int); rem[ids]=np.arange(len(ids)); bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context
me=bpy.data.meshes.new('g'); me.from_pydata(R[ids].tolist(),[],rem[H].tolist()); me.update(); a=me.attributes.new('posed','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',P[ids].astype(np.float32).ravel()); o=bpy.data.objects.new('g',me); C.collection.objects.link(o)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector(e+ax*(L-.062)),plane_no=Vector(-ax),clear_outer=True)
# keep only the outer skin (nails and such are separate shells)
bm.faces.ensure_lookup_table(); seen=set(); best=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); c=[]
    while st:
        q=st.pop(); c.append(q)
        for ed in q.edges:
            for z in ed.link_faces:
                if z.index not in seen: seen.add(z.index); st.append(z)
    print('shell',len(c)); best=max(best,c,key=len)
k=set(f.index for f in best); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in k],context='FACES'); bm.to_mesh(me); bm.free()
def ap():
    C.view_layer.objects.active=o; o.select_set(True)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=3; m=o.modifiers.new('b','SUBSURF'); m.levels=1; ap()
def gv(c,at,n): a=np.empty(n,np.float32); c.foreach_get(at,a); return a.reshape(-1,3)
n=len(me.vertices); p=gv(me.vertices,'co',n*3).astype(float); nn=gv(me.vertices,'normal',n*3); t=(p-e)@ax
off=.0021+.0016*np.clip((L+.004-t)/.012,0,1)+.0012*np.clip((L-.052-t)/.008,0,1)   # wool is thick, and the ribbed wrist sits proud of the arm
me.vertices.foreach_set('co',(p+nn*off[:,None]).astype(np.float32).ravel()); me.attributes['posed'].data.foreach_get('vector',a:=np.empty(n*3,np.float32)); q=a.reshape(-1,3).astype(float)
m=o.modifiers.new('d','DECIMATE'); m.ratio=.25; m.use_symmetry=False; m=o.modifiers.new('t','TRIANGULATE'); ap(); print('glove tris',len(me.polygons))
[setattr(f,'use_smooth',True) for f in me.polygons]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(80),island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
n=len(me.vertices); nl=len(me.loops); rest=gv(me.vertices,'co',n*3).astype(float); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); uv=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); F=vi.reshape(-1,3)
# where the skin went, the glove goes: nearest points of the anatomy, with the same offset turned the same way
from scipy.spatial import cKDTree
def frames(X,F):
    nv=np.zeros_like(X); c=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); [np.add.at(nv,F[:,i],c) for i in range(3)]; return nv/np.maximum(np.linalg.norm(nv,axis=1,keepdims=True),1e-12)
sub=rem[H]; Rn=frames(R[ids],sub); Pn=frames(P[ids],sub); d,j=cKDTree(R[ids]).query(rest,k=6); wt=1/np.maximum(d,1e-4)**2; wt/=wt.sum(1,keepdims=True); co=np.zeros_like(rest)
for i in range(n):   # a little rigid fit round each point
    a=R[ids][j[i]]; b=P[ids][j[i]]; ca,cb=(wt[i][:,None]*a).sum(0),(wt[i][:,None]*b).sum(0); U,_,Vt=np.linalg.svd(((a-ca)*wt[i][:,None]).T@(b-cb)+1e-6*(Rn[j[i]].T@Pn[j[i]])); Q=Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T; co[i]=cb+Q@(rest[i]-ca)
for _ in range(2):
    nb=np.zeros_like(co); ct=np.zeros(n)
    for x,y in((0,1),(1,2),(2,0)): np.add.at(nb,F[:,x],co[F[:,y]]); np.add.at(ct,F[:,x],1); np.add.at(nb,F[:,y],co[F[:,x]]); np.add.at(ct,F[:,y],1)
    co=.75*co+.25*nb/ct[:,None]
# ---- the sleeve: its own tube, along the forearm, loose, with a cuff
A=np.unique(D['Ar']); tt=(R[A]-e)@ax; S=A[(tt>.03)&(tt<L-.02)]; ca,cb=R[S].mean(0),P[S].mean(0); U,_,Vt=np.linalg.svd((R[S]-ca).T@(P[S]-cb)); Q=Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T; print('forearm rigid mm',1000*np.abs((R[S]-ca)@Q.T+cb-P[S]).max().round(4))
x_=N0-ax*(N0@ax); x_/=np.linalg.norm(x_); y_=np.cross(ax,x_); NA,NT=40,40; TT=np.r_[np.linspace(.034,L-.05,NT-9),L-.047,L-.044,L-.041,L-.034,L-.027,L-.022,L-.0195,L-.020,L-.030]; th=np.arange(NA+1)/NA*2*np.pi
def rad(t,a):   # the arm's own radius that way
    pts=R[S]; tq=(pts-e)@ax; v=pts-e-np.outer(tq,ax); an=np.arctan2(v@y_,v@x_); r=np.linalg.norm(v,axis=1); da=np.angle(np.exp(1j*(an-a))); wg=np.exp(-((tq-np.clip(t,.035,L-.03))/.014)**2-(da/.35)**2); return (wg*r).sum()/wg.sum()
rng=np.random.default_rng(5); FO=[(rng.uniform(0,L-.06),rng.uniform(0,6.28),rng.uniform(.005,.011),rng.uniform(.7,1.7),rng.uniform(.0028,.0062),rng.uniform(-.018,.018)) for _ in range(34)]
def fold(t,a):
    z=0
    for t0,a0,s,wa,hh,sl in FO: da=np.angle(np.exp(1j*(a-a0))); u_=(t-t0-sl*da)/s; z=z+hh*np.exp(-(da/wa)**2)*(np.exp(-u_**2)-.45*np.exp(-((u_-1.7))**2))
    return z*np.clip((L-.052-t)/.02,.12,1)
base=np.array([[rad(t,a) for a in th[:-1]] for t in TT]); base=.5*base+.5*base.mean(1,keepdims=True); rr=np.zeros((NT,NA+1))
for i,t in enumerate(TT):
    ease=.0072+.0016*np.clip((L-.06-t)/.1,0,1)-.004*np.clip((.10-t)/.10,0,1); b=np.r_[base[i],base[i][:1]]; rr[i]=b+ease+fold(t,th)
    if t>L-.05: rr[i]+=.0016
rr[-2]-=.0022; rr[-1]-=.0040                                            # the edge turns under, so there is a thickness to it
SR=np.stack([e+ax*(TT[i]+(.0016*np.sin(th*2+1) if i>NT-11 else 0))[...,None]*1 if 0 else e+np.outer(np.full(NA+1,TT[i])+(.002*np.sin(th*2+1) if i>NT-11 else 0),ax)+rr[i][:,None]*(np.cos(th)[:,None]*x_+np.sin(th)[:,None]*y_) for i in range(NT)]); SV=SR.reshape(-1,3)
SF=[]; 
for i in range(NT-1):
    for k_ in range(NA): a=i*(NA+1)+k_; b=a+1; c=a+NA+1; d_=c+1; SF+=[[a,b,c],[b,d_,c]]
SF=np.array(SF); cc=np.cross(SV[SF[0,1]]-SV[SF[0,0]],SV[SF[0,2]]-SV[SF[0,0]]); 
if cc@(SV[SF[0,0]]-(e+ax*TT[0]))<0: SF=SF[:,::-1]
# pictures: the glove takes the top seven tenths, the sleeve the strip below it
T_=2048; GH=.66; uvg=uv*[1,GH-.004]; vv=(TT-TT[0])/(TT[-3]-TT[0]); vv[-2]=1.006; vv[-1]=1.03; SU=np.stack([np.stack([.004+.992*th/(2*np.pi),np.full(NA+1,GH+.008+(1-GH-.016)*min(vv[i],1.03)/1.035)],1) for i in range(NT)]).reshape(-1,2)
VR=np.r_[rest,SV]; VC=np.r_[co,(SV-ca)@Q.T+cb]; FA=np.r_[F,SF+n]; UVL=np.r_[uvg,SU[SF.ravel()]]
def normals(X):
    N_=frames(X,FA); g=N_[n:].reshape(NT,NA+1,3); g[:,0]=g[:,-1]=(g[:,0]+g[:,-1]); g/=np.linalg.norm(g,axis=2,keepdims=True); N_[n:]=g.reshape(-1,3); return N_
NC=normals(VC); NR=normals(VR); np.savez(G_+'hand_low.npz',co=VC.astype(np.float32),rest=VR.astype(np.float32),vi=FA.ravel().astype(np.int32),uv=UVL.astype(np.float32),n=NC[FA.ravel()].astype(np.float32),mat=np.r_[np.zeros(len(F)),np.ones(len(SF))].astype(np.int32)); print('verts',len(VR),'tris',len(FA))
# ---- bake
at=np.c_[VR,NR,np.r_[np.zeros(n),np.ones(len(SV))],np.r_[np.zeros(n),np.repeat(TT,NA+1)],np.r_[np.zeros(n),np.tile(th,NT)]].astype(np.float32); uvp=UVL.reshape(-1,3,2)*T_; r=raster(at[FA].reshape(-1,at.shape[1]),np.arange(len(FA)*3).reshape(-1,3),uvp,T_,T_); B=r[0].reshape(T_,T_,-1); M=np.asarray(r[1]).reshape(T_,T_)>0
np.savez_compressed('/tmp/glove_bake.npz',B=B.astype(np.float32),M=M); np.savez('/tmp/glove_ax.npz',rr=rr,TT=TT,e=e,ax=ax,L=L,F0=F0,N0=N0,W0=W0,x_=x_,y_=y_); print('baked',M.mean(),B[M].min(0).round(2),B[M].max(0).round(2))
