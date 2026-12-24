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
# ---------------------------------------------------------------- jacket
OD=rgb(86,88,60); OD2=rgb(83,81,56); WEB=rgb(110,104,70); WEB2=rgb(86,88,60); LEA=rgb(82,55,35); 
def armt(P):
    out=np.full(len(P),-1.); an=np.zeros(len(P))
    for s,sg in(('.L',1),('.R',-1)):
        a,b,c=j('upperarm01'+s),j('lowerarm01'+s),j('wrist'+s); L1=np.linalg.norm(b-a);L2=np.linalg.norm(c-b); d1=(b-a)/L1; d2=(c-b)/L2; t1=(P-a)@d1; t2=(P-b)@d2; e1=P-a-np.clip(t1,-.1,L1)[:,None]*d1; e2=P-b-np.clip(t2,0,9)[:,None]*d2; r1=np.linalg.norm(e1,axis=1); r2=np.linalg.norm(e2,axis=1); u=np.where(r1<r2,np.clip(t1,-.1,L1),L1+t2); e=np.where((r1<r2)[:,None],e1,e2); d=np.where((r1<r2)[:,None],d1,d2); f=np.array([0,0,1.])-d*d[:,2:3]; f/=np.linalg.norm(f,axis=1,keepdims=True); g=np.cross(d,f); ok=(P[:,0]*sg>.17)&(np.minimum(r1,r2)<.11); out=np.where(ok,u,out); an=np.where(ok,np.arctan2(-(e*g).sum(1)*sg,(e*f).sum(1)),an)
    return out,an
def pocket(u,v,w,h,flap,bul,point=0):
    """height of a patch pocket at (u,v), centred, with a flap, stitching and a button"""
    e=np.minimum(w/2-np.abs(u),np.minimum(h/2-v,v+h/2)); inn=S(-.0012,.0025,e); H=inn*(.0022+bul*S(0,.034,e)*(.6+.4*S(h/2,-h/2,v))); fe=np.minimum(w/2+.003-np.abs(u),np.minimum(h/2+.004-v,v-(h/2-flap)+point*(1-np.abs(u)/(w/2))*.014)); fl=S(-.0008,.0016,fe); H=np.maximum(H,0)+fl*.0030; H-=.0009*(bump(e-.005,.0011)*(1-fl)+bump(fe-.005,.0011)*fl); bt=np.hypot(u,v-(h/2-flap)-.012+0*point); H+=.0022*S(.0085,.0068,bt)*(1-.45*S(.0045,.003,bt)); return H,inn,fl,S(.0088,.0075,bt)
z=np.load(OUT+'jacket.npz'); P,F=big(z['P'],tri(z['F'])); keep=bnd(F,len(P)); P=lap(P,F,2,.35,keep); JP,JF=P,F; HP,HF=fine(P,F,2); N=nr(HP,HF); at,an=armt(HP); x,y,zz=HP.T; H=np.zeros(len(HP)); trunk=at<.03; fr=trunk&(N[:,2]>.15)&(zz>0); bk=trunk&(N[:,2]<-.15)
Hf=cavity(HP,HF,60); btn=np.zeros(len(HP)); patch=np.zeros(len(HP))
for sg in(1,-1): # chest and skirt pockets, slightly toed in as they were cut
    for cx,cy,w,h,fl,bu,pt in((.092,.468,.126,.150,.052,.010,1),(.108,.045,.150,.175,.056,.013,1)):
        u=(x*sg-cx)-(y-cy)*.05*(1 if cy>.2 else -.3); d,inn,f,b=pocket(u,y-cy,w,h,fl,bu,pt); m=fr if cy>.2 else (trunk&(N[:,2]>-.2)&(zz>.0)); H+=np.where(m,d,0); btn=np.maximum(btn,np.where(m,b,0))
pl=S(-.004,-.0015,x)*S(.052,.0495,x); H+=np.where(fr,pl*.0026-.0010*(bump(x-.045,.0012)+bump(x-.003,.0012)),0)      # fly front
for yy in(.62,.53,.43,.33,.13): b=S(.0095,.0080,np.hypot(x-.024,y-yy)); H+=np.where(fr,b*.0016,0)
def seam(d,mask,puck=1): return np.where(mask,-.0019*bump(d,.0017)+.0007*bump(np.abs(d)-.0055,.0016)+.0010*puck*bump(d,.012)*vn(HP,120,4),0)
H+=seam(at-.005,(at>-.09)&(at<.05)); H+=seam(y-.605+.02*np.abs(x)/.15,bk&(np.abs(x)<.17)); H+=seam(x,bk); H+=seam(y-.205,trunk); H+=seam(an-2.6,at>.02,.6)*(1); wr=at-(at.max()-.055); H+=np.where(at>.1,-.0016*bump(wr,.0016)+.0015*S(0,.004,wr),0); tab=np.where((at>.1),S(.013,.0115,np.abs(wr-.024))*S(.55,.52,np.abs(an-1.6)),0); H+=tab*.0026
ep=np.where(trunk|(at<.04),S(.020,.0185,np.abs(zz-(-.012)))*S(.095,.097,np.abs(x))*S(.188,.185,np.abs(x))*S(.35,.5,N[:,1]),0); H+=ep*.0028; b=S(.0085,.007,np.hypot(np.abs(x)-.106,zz+.012))*(N[:,1]>.4); H+=b*.002; btn=np.maximum(btn,b)
edge=bnd(HF,len(HP)); hem=np.where(trunk,y-HP[trunk][:,1].min(),9); H+=np.where(hem<.05,-.0010*bump(hem-.022,.0014),0); H+=.00035*vn(HP,300,8)
HQ=HP+N*H[:,None]; col=dirt(HQ,N,Hf*1.4+np.minimum(0,H)*2,OD,1,1); lin=np.clip(-(np.minimum(H-lap(H[:,None],HF,3)[:,0],0))/.0006,0,1); col*=(1-.35*lin)[:,None]; wear=S(.0006,.0022,H-lap(H[:,None],HF,10)[:,0]); col=col*(1+.16*wear)[:,None]; col=np.where(btn[:,None]>.5,rgb(52,50,34)*(1+.1*vn(HP,200,2))[:,None],col)
# shoulder patch: a dark shield, a pale bird's head, a tab above it. Sewn on the left sleeve
q=(at>.0)&(x>0); pu=(an-np.pi*.5)*.062; pv=(.078-at); sh=q&(np.abs(pu)<.030*np.clip(1.0-np.clip(-pv-.006,0,1)/.034,0,1)**.6)&(pv<.026)&(pv>-.040); col[sh]=rgb(24,25,24); hd_=sh&(((pu/.0155)**2+((pv-.002)/.0165)**2)<1); col[hd_]=rgb(196,192,176); bk_=sh&(np.hypot((pu-.0145)/.0085,(pv+.004)/.0062)<1); col[bk_]=rgb(176,134,44); col[sh&(np.hypot(pu-.004,pv-.006)<.0026)]=rgb(24,22,20); col[sh&(np.hypot(pu-.016,pv+.0145)<.0032)]=rgb(150,46,34); tb=q&(np.abs(pu)<.030)&(pv>.029)&(pv<.041); col[tb]=rgb(24,25,24); col[tb&(np.abs(pv-.035)<.0028)&(np.sin(pu*900)>-.2)]=rgb(190,160,70); HQ=HQ+N*((sh|tb)*.0012)[:,None]
LP,LF=dec(lap(HP+N*lap(H[:,None],HF,12),HF,6),HF,4600); W_=skin(LP,8,3,LF); k=S(.12,-.08,LP[:,1])*(armt(LP)[0]<.0); L=1/(1+np.exp(-LP[:,0]*30)); T_=mix(len(LP)); T_[:,BI['root']]=1-.72*S(.04,-.13,LP[:,1]); T_[:,BI['upperleg01.L']]=.72*S(.04,-.13,LP[:,1])*L; T_[:,BI['upperleg01.R']]=.72*S(.04,-.13,LP[:,1])*(1-L); W_=W_*(1-k[:,None])+T_*k[:,None]
add('jacket',HQ,HF,col,.94-.05*wear,0,LP,LF,W_,1)
# ---------------------------------------------------------------- jump trousers
z=np.load(OUT+'trousers.npz'); P,F=big(z['P'],tri(z['F'])); P=lap(P,F,2,.35,bnd(F,len(P))); TP_,TF_=P,F; HP,HF=fine(P,F,2); N=nr(HP,HF); x,y,zz=HP.T; H=np.zeros(len(HP)); Hf=cavity(HP,HF,60); btn=np.zeros(len(HP)); strap=np.zeros(len(HP))
for sg,s in((1,'.L'),(-1,'.R')):
    a,b=j('upperleg01'+s),j('lowerleg01'+s); t=np.clip((a[1]-y)/(a[1]-b[1]),-.3,2); cx=a[0]+(b[0]-a[0])*t; cz=a[2]+(b[2]-a[2])*t; side=x*sg>0; th=np.arctan2((x-cx)*sg,zz-cz); u=(th-1.45)*.095; d,inn,f,bt=pocket(u,y+.135,.185,.215,.062,.030,1); m=side&(np.abs(th)<2.9); d=d+np.where(inn>.5,.0010*bump(np.abs(u)-.045,.002),0); H+=np.where(m,d,0); btn=np.maximum(btn,np.where(m,bt,0))
    st=np.where(side,S(.0125,.011,np.abs(y+.222+.012*np.cos(th))),0); H=np.where(st>.02,np.maximum(H,lap(H[:,None],HF,40)[:,0]*.45)*(1-st)+st*(lap(H[:,None],HF,40)[:,0]*.45+.0030),H); strap=np.maximum(strap,st)       # the tie-down round the thigh
    H+=seam(th-1.62,side&(y<.1),.8); H+=seam(th+1.35,side&(y<.0),.8); kn=side&(np.abs(th)<1.0); H+=np.where(kn,.0016*S(.085,.081,np.abs(y+.335))-.0008*bump(np.abs(y+.335)-.077,.0012),0)
H+=seam(x,(np.abs(x)<.03)&(y>.0)); H+=.00035*vn(HP,300,9); HQ=HP+N*H[:,None]; col=dirt(HQ,N,Hf*1.4+np.minimum(0,H)*2,OD2,1.15,5); lin=np.clip(-(np.minimum(H-lap(H[:,None],HF,3)[:,0],0))/.0006,0,1); col*=(1-.35*lin)[:,None]; wear=S(.0006,.0022,H-lap(H[:,None],HF,10)[:,0]); col*=(1+.15*wear)[:,None]; col=np.where(btn[:,None]>.5,rgb(52,50,34),col); col=np.where(strap[:,None]>.5,WEB2*(1+.12*vn(HP,160,3)+.06*np.sin(y*2600))[:,None],col)
LP,LF=dec(lap(HP+N*lap(H[:,None],HF,12),HF,6),HF,3000); W_=skin(LP,8,3,LF); add('trousers',HQ,HF,col,.94,0,LP,LF,W_,1)
if __name__=='__main__': pickle.dump(PCS,open(OUT+'cloth.pkl','wb'))
