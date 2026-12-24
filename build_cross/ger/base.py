"""Every piece a man wears: a detailed version to photograph, a light version to run, colours, and what it hangs from."""
from common import *
import trimesh,pickle,pymeshlab
from scipy.spatial import cKDTree
B=len(BN); PCS=[]; rs=np.random.default_rng(11)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); j=lambda n:HEAD[BI[n]]
rgb=lambda r,g,b:np.array([r,g,b])/255.
# ---- helpers
def tri(F): F=np.asarray(F); return F if F.shape[1]==3 else np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
def nr(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,k],n) for k in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def ledge(F): e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); return np.vstack([e,e[:,::-1]])
def lap(P,F,it,w=.5,keep=None):
    e=ledge(F); n=np.maximum(np.bincount(e[:,0],minlength=len(P)),1)[:,None]
    for _ in range(it): s=np.stack([np.bincount(e[:,0],P[e[:,1],k],minlength=len(P)) for k in range(P.shape[1])],1)/n; Q=P*(1-w)+s*w; P=Q if keep is None else np.where(keep[:,None],P,Q)
    return P
def bnd(F,n): e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); k=np.zeros(n,bool); k[u[c==1].ravel()]=True; return k
def fine(P,F,lev=2):
    m=trimesh.Trimesh(P,F,process=False); m=m.subdivide_loop(lev); return np.asarray(m.vertices),np.asarray(m.faces)
def dec(P,F,n,q=.35):
    ms=pymeshlab.MeshSet(); ms.add_mesh(pymeshlab.Mesh(P,F)); ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n),preserveboundary=True,boundaryweight=2,preservenormal=True,qualitythr=q,optimalplacement=True); ms.meshing_remove_unreferenced_vertices(); m=ms.current_mesh(); return m.vertex_matrix(),m.face_matrix()
def big(P,F):
    m=trimesh.Trimesh(P,F,process=False); c=max(trimesh.graph.connected_components(m.face_adjacency,nodes=np.arange(len(F))),key=len); F=F[np.sort(c)]; u=np.unique(F); r=-np.ones(len(P),int); r[u]=np.arange(len(u)); return P[u],r[F]
# smooth noise in space
_g=rs.random((64,64,64)).astype(np.float32)
def vn(P,f,s=0):
    q=P*f+s*7.31; i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+_g[(i[:,0]+a)%64,(i[:,1]+b)%64,(i[:,2]+c)%64]*(t[:,0] if a else 1-t[:,0])*(t[:,1] if b else 1-t[:,1])*(t[:,2] if c else 1-t[:,2])
    return o*2-1
fbm=lambda P,f,s=0:vn(P,f,s)*.55+vn(P,f*2.1,s+1)*.28+vn(P,f*4.3,s+2)*.17
bump=lambda d,w:np.exp(-(d/w)**2)
body=np.arange(13380); KT=cKDTree(V[body])
def skin(P,k=6,it=0,F=None):
    d,i=KT.query(P,k=k); w=1/(d+.006); w/=w.sum(1,keepdims=True); W_=(VW[body][i]*w[...,None]).sum(1).astype(np.float32)
    if it: W_=lap(W_,F,it)
    return W_
def one(b,n): w=np.zeros((n,B),np.float32); w[:,BI[b]]=1; return w
def mix(n,**kw):
    w=np.zeros((n,B),np.float32)
    for k,v in kw.items(): w[:,BI[k.replace('_','.') if '_' in k else k]]=v
    return w
def add(name,HP,HF,col,rough,metal,LP,LF,W_,cloth=0,dens=1.,ao=1): PCS.append(dict(name=name,HP=HP.astype(np.float32),HF=HF.astype(np.int32),col=np.clip(col,0,1).astype(np.float32),r=np.broadcast_to(np.asarray(rough,np.float32),len(HP)).copy(),m=np.broadcast_to(np.asarray(metal,np.float32),len(HP)).copy(),LP=LP,LF=LF,W=W_/np.maximum(W_.sum(1,keepdims=True),1e-9),cloth=cloth,dens=dens)); print(f'{name:12s} fine {len(HF):7d}  game {len(LF):5d}',flush=True)
def dirt(P,N,H,base,k=1,s=0):
    """cloth that has been slept in: worn on the high folds, dark in the low ones, muddy where it kneels"""
    c=np.tile(np.asarray(base),(len(P),1)); v=1+.10*fbm(P,9,s)+.05*vn(P,60,s+3)+.05*vn(P,240,s+5); cav=np.clip(H/.004,-1,1); c=c*(v*(1+.16*cav*k))[:,None]; mud=np.clip(.45*fbm(P,14,s+9)+.55*S(-.35,-.62,P[:,1])+.35*bump(P[:,1]+.33,.09)-.30,0,1)*k; c=c*(1-mud[:,None]*.75)+rgb(74,60,45)*mud[:,None]*.75; return c
def cavity(P,F,it=14): Q=lap(P,F,it); N=nr(P,F); return ((P-Q)*N).sum(1)
