import sys; sys.path.insert(0,'/home/claude/trench/sol')
from body import *
import pymeshlab
from shapely.geometry import Polygon
B=len(BN); PARTS=[]
TILE=dict(torso=(0,0,1024,1024),sleeve=(1024,0,512,512),leg=(1024,512,512,512),boot=(1536,0,512,512),wool=(1536,512,512,512),faceA=(0,1024,512,512),faceB=(512,1024,512,512),hand=(1024,1024,256,256),leather=(1280,1024,256,256),canvas=(1024,1280,256,256),paint=(1280,1280,256,256),steel=(1536,1024,256,256),wood=(1792,1024,256,256),eye=(1536,1280,256,256),paint2=(1792,1280,256,256))
AW,AH=2048,1536
def dec(P,F,n,uv=None):
    ms=pymeshlab.MeshSet()
    if uv is None:
        ms.add_mesh(pymeshlab.Mesh(P,F)); ms.meshing_merge_close_vertices(); ms.meshing_decimation_quadric_edge_collapse(targetfacenum=n,preserveboundary=True,preservenormal=True,qualitythr=.4); m=ms.current_mesh(); return m.vertex_matrix(),m.face_matrix()
    with open('/tmp/m.mtl','w') as o: o.write('newmtl a\nmap_Kd dummy.png\n')
    with open('/tmp/m.obj','w') as o:
        o.write('mtllib m.mtl\nusemtl a\n'); u=uv.reshape(-1,2); o.write(''.join('v %.6f %.6f %.6f\n'%tuple(p) for p in P)+''.join('vt %.6f %.6f\n'%tuple(p) for p in u)+''.join('f %d/%d %d/%d %d/%d\n'%(f[0]+1,3*k+1,f[1]+1,3*k+2,f[2]+1,3*k+3) for k,f in enumerate(F)))
    ms.load_new_mesh('/tmp/m.obj'); ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=n,preserveboundary=True,extratcoordw=1.0,qualitythr=.4); m=ms.current_mesh(); return m.vertex_matrix(),m.face_matrix(),m.wedge_tex_coord_matrix().reshape(-1,3,2)
def part(pid,P,F,uv,W,tile,cloth=0,name='',ao=None):
    x,y,w,h=TILE[tile]; u=np.clip(uv,.004,.996); u=np.stack([(x+u[...,0]*w)/AW,(y+(1-u[...,1])*h)/AH],-1); PARTS.append(dict(pid=pid,P=np.asarray(P,float),F=np.asarray(F,int),uv=u,W=W,cloth=cloth,name=name,ao=ao))
def one(b,n): w=np.zeros((n,B),np.float32); w[:,BI[b]]=1; return w
from scipy.spatial import cKDTree
body_ids=np.arange(13380); KT=cKDTree(V[body_ids])
def near(P,k=4): d,i=KT.query(P,k=k); w=1/(d+.004); w/=w.sum(1,keepdims=True); return (VW[body_ids][i]*w[...,None]).sum(1).astype(np.float32)
# ---- cloth: start from the figure, move out along the normals, lose the muscles
tg=np.array([[p[0] for p in f] for f in G['helper-tights']]); ids=np.unique(tg); re=-np.ones(len(V),int); re[ids]=np.arange(len(ids)); TP=V[ids]; TF=re[tg]; TW=VW[ids]
arm=[BI[n] for n in BN if n.startswith(('shoulder01','upperarm','lowerarm','wrist','metacarpal','finger'))]; hand=[BI[n] for n in BN if n.startswith(('wrist','metacarpal','finger'))]
aw=TW[:,arm].sum(1)
def nrm(P,F):
    m=trimesh.Trimesh(P,F,process=False); return m.vertex_normals
def smooth(P,F,n,l=.5):
    m=trimesh.Trimesh(P.copy(),F,process=False); trimesh.smoothing.filter_laplacian(m,lamb=l,iterations=n,volume_constraint=False); return np.asarray(m.vertices)
def sub(P,F,W,keep):
    f=F[keep[F].all(1)]; u=np.unique(f); r=-np.ones(len(P),int); r[u]=np.arange(len(u)); return P[u],r[f],W[u]
def cyl_uv(c,ax_u): return c
rng=np.random.default_rng(3)
# tunic
keep=(TP[:,1]>.10)&(TW[:,hand].sum(1)<.75)&(TP[:,1]<.70); P,F,W=sub(TP,TF,TW,keep); a=W[:,arm].sum(1); N=nrm(P,F); off=.024-.008*np.exp(-((P[:,1]-.16)/.05)**2)*(a<.5); P1=P+N*off[:,None]; P1=.35*P1+.65*smooth(P1,F,7); N=nrm(P1,F)
t=np.arange(len(P1)); s=P1[:,0]*0; el=HEAD[BI['lowerarm01.L']]; P1+=N*((a>.5)*.006*np.sin(np.abs(P1[:,0])*95+P1[:,1]*60))[:,None]
P1,F1=dec(P1,F,1500); W1=near(P1); a=W1[:,arm].sum(1); N1=nrm(P1,F1)
fa=a[F1].mean(1)>.5
def torso_uv(P,F,y0=-.16,y1=.74):
    q=P[F]; th=np.arctan2(q[...,0],q[...,2]-.01); th=np.where((th.max(1)-th.min(1)>np.pi)[:,None]&(th<0),th+2*np.pi,th); return np.stack([.5+th/(2*np.pi)*.96*1,(q[...,1]-y0)/(y1-y0)],-1)
def limb_uv(P,F,chain,side,ref):
    pts=[HEAD[BI[c+side]] for c in chain]+[TAIL[BI[chain[-1]+side]]]; L=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(pts,pts[1:])])]; q=P[F].reshape(-1,3); best=np.full(len(q),9.); t=np.zeros(len(q)); an=np.zeros(len(q))
    for i,(p,r) in enumerate(zip(pts,pts[1:])):
        d=(r-p)/np.linalg.norm(r-p); s=(q-p)@d; sc=np.clip(s,-.3 if i==0 else 0,L[i+1]-L[i] if i<len(pts)-2 else 9); e=q-p-np.outer(sc,d); D_=np.linalg.norm(e,axis=1); u=ref-d*(ref@d); u/=np.linalg.norm(u); v=np.cross(d,u); k=D_<best; best[k]=D_[k]; t[k]=(L[i]+sc)[k]; an[k]=np.arctan2(e@v,e@u)[k]
    an=an.reshape(-1,3); an=np.where((an.max(1)-an.min(1)>np.pi)[:,None]&(an<0),an+2*np.pi,an); return np.stack([.5+an/(2*np.pi)*.96,1-(t.reshape(-1,3)/L[-1]+.12)/1.2],-1)
part(0,P1,F1[~fa],torso_uv(P1,F1[~fa]),W1,'torso',1,'tunic')
for s_,sg in (('.L',1),('.R',-1)):
    f=F1[fa&((P1[F1][...,0].mean(1)*sg)>0)]; part(0,P1,f,limb_uv(P1,f,['upperarm01','upperarm02','lowerarm01','lowerarm02'],s_,np.array([0,0,1.])),W1,'sleeve',1,'sleeve'+s_)
TM=trimesh.Trimesh(P1,F1,process=False)
def ring(mesh,y,n=30,c=(0,.01),out=.0,grid=None):
    th=np.linspace(-np.pi,np.pi,n,endpoint=False); d=np.stack([np.sin(th),0*th,np.cos(th)],1); o=np.tile([c[0],y,c[1]],(n,1)); loc,ri,_=mesh.ray.intersects_location(o,d,multiple_hits=True); R=np.zeros(n)
    for l,r in zip(loc,ri):
        q=np.hypot(l[0]-c[0],l[2]-c[1]); 
        if q<.30: R[r]=max(R[r],q)
    bad=R==0
    if bad.any(): R[bad]=np.interp(th[bad],th[~bad],R[~bad],period=2*np.pi)
    R=np.convolve(np.r_[R[-2:],R,R[:2]],[.1,.2,.4,.2,.1],'valid')+out; return th,np.stack([c[0]+np.sin(th)*R,0*th+y,c[1]+np.cos(th)*R],1)
def loft(rows,close=True):
    n=len(rows[0]); P=np.concatenate(rows); F=[]
    for i in range(len(rows)-1):
        for k in range(n if close else n-1): a=i*n+k;b=i*n+(k+1)%n;c=a+n;d=b+n; F+=[[a,b,d],[a,d,c]]
    return P,np.array(F)
# skirt of the tunic, hanging over the hips
full=trimesh.Trimesh(TP,TF,process=False); rows=[]
for i,y in enumerate(np.linspace(.17,-.15,6)):
    _,r=ring(full if y<.16 else TM,max(y,-.0),30,out=(.024 if y<.16 else .002)+.072*(i/5)**1.1); r[:,1]=y; r[:,[0,2]]*=1+.012*np.sin(np.arange(30)*2.1+i)[:,None]*(i/5); rows.append(r)
P,F=loft(rows); F=F[:,::-1]; W=np.zeros((len(P),B),np.float32); k=np.clip((.10-P[:,1])/.25,0,1)**1.0*.92; L_=1/(1+np.exp(-P[:,0]*38)); W[:,BI['upperleg01.L']]=k*L_; W[:,BI['upperleg01.R']]=k*(1-L_); W[:,BI['root']]=1-k
part(0,P,F,torso_uv(P,F),W,'torso',1,'skirt'); SK=trimesh.Trimesh(P,F,process=False)
# trousers and marching boots
keep=(TP[:,1]<.14)&(TP[:,1]>-.56)&(aw<.3); P,F,W=sub(TP,TF,TW,keep); N=nrm(P,F); b=.024+.012*np.exp(-((P[:,1]+.14)/.13)**2)-.014*np.clip((-.40-P[:,1])/.1,0,1); P1=P+N*b[:,None]; P1=.4*P1+.6*smooth(P1,F,5); P1+=nrm(P1,F)*(.005*np.sin(P1[:,1]*70+P1[:,0]*40))[:,None]; P1,F1=dec(P1,F,800); W1=near(P1)
for s_,sg in (('.L',1),('.R',-1)):
    f=F1[(P1[F1][...,0].mean(1)*sg)>0]; part(0,P1,f,limb_uv(P1,f,['upperleg01','upperleg02','lowerleg01','lowerleg02'],s_,np.array([0,0,1.])),W1,'leg',1,'leg'+s_)
    keep=(TP[:,1]<-.44)&(TP[:,0]*sg>0); P,F,W=sub(TP,TF,TW,keep); sh=P[:,1]>-.70; N=nrm(P,F); Q=P+N*(.018+.007*(P[:,1]>-.5))[:,None]; Q=.3*Q+.7*smooth(Q,F,4)
    fo=P[P[:,1]<-.66]; fo=np.concatenate([fo+[0,0,0],fo+[.012,0,.0],fo-[.012,0,0],fo+[0,.0,.02],fo+[0,.012,0]]); h=trimesh.convex.convex_hull(fo); h=h.subdivide().subdivide(); hp=np.asarray(h.vertices); lo=P[:,1].min(); hp=smooth(hp,h.faces,3); hp[:,1]=np.maximum(hp[:,1],lo-.006); so=hp[:,1]<lo+.022; hp[so,1]=lo-.016; hp[so]+=nrm(hp,h.faces)[so]*[.006,0,.006]
    p2,f2=dec(hp,h.faces,190); w2=np.zeros((len(p2),B),np.float32); q=np.clip((p2[:,2]-.10)/.05,0,1); q2=np.clip((p2[:,1]+.70)/.05,0,1)*(1-q); w2[:,BI['toe1-1'+s_]]=q*.8; w2[:,BI['lowerleg02'+s_]]=q2*.6; w2[:,BI['foot'+s_]]=1-w2.sum(1)
    p1,f1=dec(Q[:],F[(P[F][...,1].mean(1)>-.735)],230); w1=near(p1)
    def buv(P_,F_,r): q=P_[F_]; th=np.arctan2(q[...,0]-HEAD[BI['foot'+s_]][0],q[...,2]-.03); th=np.where((th.max(1)-th.min(1)>np.pi)[:,None]&(th<0),th+2*np.pi,th); return np.stack([.5+th/(2*np.pi)*.96,(q[...,1]+.86)/.44],-1)
    part(0,p1,f1,buv(p1,f1,0),w1,'boot',0,'shaft'+s_); part(0,p2,f2,buv(p2,f2,0),w2,'boot',0,'foot'+s_)
# head and hands, keeping the photograph on the skin
bf=G['body']; bi=np.array([[p[0] for p in f] for f in bf]); bt=np.array([[T[p[1]] for p in f] for f in bf]); hw=VW[:,[BI[n] for n in BN if n not in ('root',) and (n.startswith(('head','neck','jaw','orbic','oculi','oris','leva','riso','temp','special')) )]].sum(1); inner=np.zeros(len(V),bool)
hf=((hw[bi].mean(1)>.55)&(V[bi][...,1].mean(1)>.695)); uvc=bt[hf].mean(1); hf2=np.where(hf)[0][(uvc[:,0]>.60)&(uvc[:,1]>.075)]; UVH=bt[hf2]; ub=(UVH[...,0].min(),UVH[...,0].max(),UVH[...,1].min(),UVH[...,1].max()); print('head uv box',np.round(ub,3),len(hf2))
def crop(uv,b): return np.stack([(uv[...,0]-b[0])/(b[1]-b[0]),(uv[...,1]-b[2])/(b[3]-b[2])],-1)
def comp(fi):
    u=np.unique(fi); r=-np.ones(len(V),int); r[u]=np.arange(len(u)); return V[u],r[fi]
P,F=comp(bi[hf2]); p,f,uv=dec(P,F,1150,UVH); part(0,p,f,crop(uv,ub),near(p,2),'faceA',0,'head'); HB=ub
# neck and throat: the scan keeps these elsewhere, so borrow clean cheek
nk=np.where((V[bi][...,1].mean(1)>.655)&(V[bi][...,1].mean(1)<.80)&(np.abs(V[bi][...,0].mean(1))<.085)&(bt.mean(1)[:,0]<=.60)&(hw[bi].mean(1)>.05))[0]; P,F=comp(bi[nk]); p,f=dec(P,F,170); q=p[f]; part(0,p,f,np.stack([.60+q[...,0]*.35,.62+(q[...,1]-.72)*.5],-1),near(p,2),'faceA',0,'neck'); print('neck',len(f))
hb=[]; 
for s_ in ('.L','.R'):
    hw_=VW[:,[BI[n] for n in BN if n.startswith(('wrist','metacarpal','finger')) and n.endswith(s_)]].sum(1); k=np.where(hw_[bi].mean(1)>.45)[0]; P,F=comp(bi[k]); uvb=bt[k]; b=(uvb[...,0].min(),uvb[...,0].max(),uvb[...,1].min(),uvb[...,1].max()); hb.append(b); p,f,uv=dec(P,F,330,uvb); c=crop(uv,b); c[...,0]=c[...,0]*.5+(0 if s_=='.L' else .5); part(0,p,f,c,near(p,2),'hand',0,'hand'+s_)
for g,s_ in (('helper-l-eye','.L'),('helper-r-eye','.R')):
    f=np.array([[p[0] for p in x] for x in G[g]]); P,F=comp(f); c=P.mean(0); q=(P[F]-c)/.017; part(0,P,F,np.stack([.5+q[...,0]*.5,.5+q[...,1]*.5],-1),one('head',len(P)),'eye',0,'eye'+s_)
# ---- hard kit
def boxuv(P,F,s=None):
    q=P[F]; n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); a=np.abs(n).argmax(1); lo=P.min(0); sz=(P.max(0)-lo).max()+1e-9; out=np.zeros((len(F),3,2)); 
    for k,(i,j) in enumerate(((2,1),(0,2),(0,1))): m=a==k; out[m,:,0]=(q[m][...,i]-lo[i])/sz; out[m,:,1]=(q[m][...,j]-lo[j])/sz
    return out*.96+.02
def solid(pid,m,tile,w,name,cloth=0): P=np.asarray(m.vertices);F=np.asarray(m.faces); part(pid,P,F,boxuv(P,F),one(w,len(P)) if isinstance(w,str) else w,tile,cloth,name)
def rbox(sz,c,rot=(0,0,0),r=.2):
    e=np.array(sz)/2; k=min(e)*r*2; pts=np.array([[sx*(e[0]-(k if i==0 else 0)),sy*(e[1]-(k if i==1 else 0)),sz_*(e[2]-(k if i==2 else 0))] for sx in(-1,1) for sy in(-1,1) for sz_ in(-1,1) for i in range(3)]); m=trimesh.convex.convex_hull(pts); m.apply_transform(trimesh.transformations.euler_matrix(*rot)); m.apply_translation(c); return m
def cylz(r,l,c,n=12,rot=(0,0,0),r2=None):
    m=trimesh.creation.cylinder(r,l,sections=n)
    if r2: v=m.vertices.copy(); v[v[:,2]>0,:2]*=r2/r; m.vertices=v
    m.apply_transform(trimesh.transformations.euler_matrix(*rot)); m.apply_translation(c); return m
# M40-style helmet: the brow is level, the skirt drops and flares over ears and neck
def shell(prof,n=30,brim=None,c=(0,.872,.032),sx=.88):
    rows=[]
    for i,(r,y) in enumerate(prof):
        th=np.linspace(-np.pi,np.pi,n,endpoint=False); t=i/(len(prof)-1); fr=np.cos(th); R=np.full(n,r); Y=np.full(n,y)
        if brim: k=np.clip((t-.55)/.45,0,1); back=np.clip(-fr*.9+.35,0,1); R=R+k*(.012+.014*np.clip(fr,0,1)**2+.010*back); Y=Y-k*brim*back**1.0+k*.004*np.clip(fr,0,1)
        rows.append(np.stack([np.sin(th)*R*sx,Y,np.cos(th)*R*1.06],1)+c)
    P,F=loft(rows); return P,F[:,::-1]
pr=[(.004,.128),(.05,.121),(.088,.096),(.108,.062),(.118,.028),(.121,.0),(.122,-.012),(.128,-.026),(.136,-.034)]
P,F=shell(pr,28,.046); nF=len(F); P2=P-(P-np.array([0,.85,.03]))*.035; part(1,np.r_[P,P2],np.r_[F,F[:,::-1]+len(P)],boxuv(np.r_[P,P2],np.r_[F,F[:,::-1]+len(P)]),one('head',2*len(P)),'paint',0,'stahlhelm')
P,F=shell([(.004,.125),(.05,.12),(.09,.098),(.112,.062),(.123,.024),(.126,-.006),(.127,-.022),(.134,-.030)],26,.004,c=(0,.880,.034)); part(3,P,F,boxuv(P,F),one('head',len(P)),'paint2',0,'m1')
rows=[]; th=np.linspace(-np.pi,np.pi,24,endpoint=False)
for r,y in ((.108,-.02),(.113,.03),(.108,.075),(.06,.092),(.005,.09)): rows.append(np.stack([np.sin(th)*r*.86,y+.012*np.cos(th)*(y<.0)+0*th,np.cos(th)*r*1.03],1)+[0,.875,.032])
P,F=loft(rows); part(2,P,F[:,::-1] if False else F,boxuv(P,F),one('head',len(P)),'wool',1,'cap'); solid(2,rbox((.125,.008,.075),(0,.868,.165),(.32,0,0)),'wool','head','peak',1)
# chin strap
for x in (-1,1): solid(1,rbox((.004,.13,.014),(x*.077,.80,.045),(.12,0,x*.16)),'leather','head','strap')
# belt, braces, pouches
def ribbon(pid,C,Nn,w,t,tile,Wt,name,close=False,side=None):
    C=np.asarray(C);n=len(C); d=np.gradient(C,axis=0) if not close else np.roll(C,-1,0)-np.roll(C,1,0); d/=np.linalg.norm(d,axis=1,keepdims=True); s=np.cross(d,Nn); s/=np.linalg.norm(s,axis=1,keepdims=True); rows=[C-s*w/2,C-s*w/2+Nn*t,C+s*w/2+Nn*t,C+s*w/2]; P=np.concatenate(rows);F=[]
    for r in range(3):
        for k in range(n if close else n-1): a=r*n+k;b=r*n+(k+1)%n;c=a+n;e=b+n; F+=[[a,b,e],[a,e,c]]
    F=np.array(F); q=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); m=2*(n if close else n-1)
    if (q[m:2*m]*Nn[(F[m:2*m,0]%n)]).sum()<0: F=F[:,::-1]
    part(pid,P,F,boxuv(P,F),np.concatenate([Wt]*4),tile,0,name)
th,r=ring(TM,.155,30,out=.004); n_=np.stack([np.sin(th),0*th,np.cos(th)],1); wb=np.zeros((30,B),np.float32); wb[:,BI['spine05']]=.6; wb[:,BI['root']]=.4
sk=ring(SK,.15,30,out=.006)[1]; R1=np.maximum(np.hypot(r[:,0],r[:,2]-.01),np.hypot(sk[:,0],sk[:,2]-.01)); r=np.stack([np.sin(th)*R1,0*th+.155,.01+np.cos(th)*R1],1); ribbon(0,r,n_,.045,.004,'leather',wb,'belt',True); belt=(th,R1)
bp=lambda a,o=0,y=.155:np.array([np.sin(a)*(np.interp(a,th,R1)+o),y,.01+np.cos(a)*(np.interp(a,th,R1)+o)])
solid(0,rbox((.052,.042,.008),bp(0,.008)),'steel','spine05','buckle')
for x in (-1,1): # Y-straps: up the front, over the shoulder, crossing low on the back
    pts=[]; path=[(x*.085,.17,1),(x*.088,.30,1),(x*.092,.42,1),(x*.098,.53,1),(x*.10,.62,1),(x*.098,.68,.3),(x*.085,.66,-1),(x*.06,.56,-1),(x*.032,.45,-1),(x*.012,.36,-1),(x*.006,.18,-1)]
    for X,Y,s in path:
        if s==.3: o=np.array([[X,1.2,-.015]]); d=np.array([[0,-1.,0]])
        else: o=np.array([[X,Y,s*1.]]); d=np.array([[0,0,-s*1.]])
        l,ri,ti=TM.ray.intersects_location(o,d,multiple_hits=False)
        if len(l): pts.append((l[0],TM.face_normals[ti[0]]))
    C=np.array([p[0]+p[1]*.004 for p in pts]); Nn=np.array([p[1] for p in pts]); ts=np.linspace(0,len(C)-1,20); C=np.stack([np.interp(ts,range(len(C)),C[:,k]) for k in range(3)],1); Nn=np.stack([np.interp(ts,range(len(Nn)),Nn[:,k]) for k in range(3)],1); Nn/=np.linalg.norm(Nn,axis=1,keepdims=True); ribbon(9,C,Nn,.024,.003,'leather',near(C-Nn*.02),'ystrap')
rootw=lambda n:np.tile(wb[0],(n,1))
def kit(pid,m,tile,name,cloth=0): solid(pid,m,tile,rootw(len(m.vertices)),name,cloth)
for x in (-1,1):
    for i,a in enumerate((.42,.66,.90)): c=bp(x*a,.022,.142); kit(4,rbox((.058,.075,.036),c,(0,x*a,0)),'leather','k98pouch'); kit(4,rbox((.060,.026,.040),c+[0,.026,0],(0,x*a,0)),'leather','flap')
    for i,a in enumerate((.40,.60,.80)): c=bp(x*a,.022,.09); kit(5,rbox((.046,.20,.034),c,(0,x*a,0)),'canvas','mp40pouch')
kit(6,rbox((.10,.14,.045),bp(-.75,.026,.12),(0,-.75,0)),'leather','toolpouch'); kit(6,rbox((.05,.17,.04),bp(.85,.026,.10),(0,.85,.1)),'leather','holster')
kit(10,cylz(.058,.24,bp(2.45,.075,.12),14,(0,1.25,.35)),'paint','gasmask'); kit(10,rbox((.20,.20,.05),bp(-2.2,.035,.05),(0,-2.2,0)),'canvas','breadbag'); kit(10,cylz(.045,.15,bp(-2.3,.09,.07),10,(np.pi/2,0,0)),'canvas','canteen'); kit(10,cylz(.047,.055,bp(-2.3,.09,.155),10,(np.pi/2,0,0)),'paint','cup'); kit(10,rbox((.15,.19,.018),bp(1.75,.026,.05),(0,1.75,0)),'leather','shovel'); kit(10,cylz(.014,.22,bp(1.75,.03,-.12),6,(np.pi/2,0,0)),'wood','handle')
pk=near(np.array([[0,.45,-.12]]))[0]; pw=lambda n:np.tile(pk,(n,1)); zb=TM.ray.intersects_location([[0,.45,-1.]],[[0,0,1.]],multiple_hits=False)[0][0][2]
for m,t,nm in ((cylz(.085,.10,(0,.50,zb-.055),14),'paint','messtin'),(rbox((.30,.10,.10),(0,.35,zb-.05)),'canvas','roll')): solid(11,m,t,pw(len(m.vertices)),nm)
# ---- weapons, held along +Z from the pistol grip
GUNP=[]
def ext(poly,w,y0=0):
    m=trimesh.creation.extrude_polygon(Polygon(poly),w-.012); m.apply_translation([0,0,-(w-.012)/2]); m2=trimesh.creation.extrude_polygon(Polygon(poly).buffer(-.006),w); m2.apply_translation([0,0,-w/2]); m=trimesh.util.concatenate([m,m2]); v=np.asarray(m.vertices); m.vertices=np.stack([-v[:,2],v[:,1],v[:,0]],1); return m
def gp(pid,m,tile,name): solid(pid,m,tile,'wrist.R',name); PARTS[-1]['gun']=1
gz=lambda r,l,z,y=.05,n=8: cylz(r,l,(0,y,z),n)
stock=[(-.36,.02),(-.36,-.10),(-.33,-.105),(-.17,-.045),(-.07,-.045),(-.02,-.03),(.04,.004),(.2,.012),(.46,.026),(.46,.062),(.1,.066),(-.02,.06),(-.08,.036),(-.14,.034)]
gp(4,ext(stock,.044),'wood','k98stock'); gp(4,gz(.011,.36,.60,.060),'steel','barrel'); gp(4,gz(.014,.20,.0,.068),'steel','receiver'); gp(4,cylz(.007,.07,(-.035,.055,-.03),6,(0,np.pi/2-.3,0)),'steel','bolt'); gp(4,rbox((.05,.045,.014),(0,.045,.44)),'steel','band'); gp(4,rbox((.006,.018,.012),(0,.082,.75)),'steel','sight'); gp(4,rbox((.010,.022,.06),(0,.075,.13)),'steel','rear')
gp(5,gz(.021,.26,.06,.06,10),'steel','tube'); gp(5,gz(.010,.25,.31,.06),'steel','b'); gp(5,rbox((.03,.045,.2),(0,.035,.10)),'paint','fore'); gp(5,rbox((.026,.10,.036),(0,-.02,-.02),(-.25,0,0)),'paint','grip'); gp(5,rbox((.022,.25,.034),(0,-.09,.17)),'steel','mag')
for x in(-.012,.012): gp(5,cylz(.005,.25,(x,.03,-.18),5,(.12,0,0)),'steel','stockrod')
gp(5,rbox((.035,.12,.012),(0,.0,-.305)),'steel','butt')
gp(6,rbox((.055,.085,.36),(0,.05,.10)),'steel','rec'); gp(6,rbox((.05,.055,.50),(0,.06,.52)),'steel','jacket'); gp(6,cylz(.018,.09,(0,.06,.81),8,r2=.028),'steel','flash'); gp(6,ext([(-.34,.085),(-.34,-.06),(-.31,-.065),(-.16,.02),(-.08,.02),(-.08,.085)],.045),'wood','butt'); gp(6,rbox((.028,.10,.04),(0,-.03,-.02),(-.25,0,0)),'wood','grip')
for x in(-1,1): gp(6,cylz(.007,.27,(x*.045,-.05,.62),5,(np.pi/2-.25,0,x*.33)),'steel','bipod')
gp(6,rbox((.08,.018,.16),(-.075,.05,.12),(0,0,.5)),'steel','beltfeed')
gp(7,ext([(-.34,.015),(-.345,-.115),(-.32,-.12),(-.15,-.06),(-.05,-.055),(0,-.004),(.2,.0),(.52,.026),(.52,.062),(.05,.066),(-.03,.06),(-.08,.032)],.046),'wood','garand'); gp(7,gz(.010,.22,.60,.066),'steel','gb'); gp(7,rbox((.036,.03,.22),(0,.075,.05)),'steel','grec'); gp(7,rbox((.05,.012,.35),(0,.077,.32)),'wood','hg')
gp(8,rbox((.05,.08,.32),(0,.05,.10)),'steel','brec'); gp(8,ext([(-.42,.05),(-.425,-.08),(-.40,-.085),(-.22,-.02),(-.08,.0),(-.08,.075)],.046),'wood','bst'); gp(8,rbox((.055,.06,.24),(0,.045,.38)),'wood','bf'); gp(8,gz(.013,.42,.68,.062),'steel','bb'); gp(8,rbox((.026,.16,.08),(0,-.06,.14)),'steel','bm'); gp(8,rbox((.03,.10,.04),(0,-.03,-.02),(-.25,0,0)),'wood','bg')

# ---- things that make one man not another (US side). 12 knitted cap 13 scarf 14 long coat 15 beard 16 satchel
rows=[]; th=np.linspace(-np.pi,np.pi,22,endpoint=False)
for r,y in ((.111,-.034),(.116,-.030),(.117,.004),(.113,.008),(.112,.035),(.103,.072),(.078,.102),(.040,.117),(.004,.121)): rows.append(np.stack([np.sin(th)*r*.87,y+.016*np.cos(th)*(y<.03)-.010*np.clip(-np.cos(th),0,1)*(y>.09)+0*th,np.cos(th)*r*1.04],1)+[0,.880,.030])
P,F=loft(rows); part(12,P,F[:,::-1],boxuv(P,F[:,::-1]),one('head',len(P)),'canvas',0,'beanie')
rows=[]; th=np.linspace(-np.pi,np.pi,18,endpoint=False)
for k in range(7):
    a=k/6*2*np.pi; r=.082+.024*np.cos(a); y=.690+.030*np.sin(a); rows.append(np.stack([np.sin(th)*r*1.02,y+.012*np.sin(th*3)*.6-.018*np.cos(th),np.cos(th)*r*1.08],1)+[0,0,.012])
P,F=loft(rows); part(13,P,F,boxuv(P,F),near(P,3),'canvas',0,'scarf'); solid(13,rbox((.055,.19,.018),(.045,.57,.135),(-.12,0,.12)),'canvas','spine01','tail')
rows=[]
for i,y in enumerate(np.linspace(.15,-.50,8)):
    _,r=ring(full if y<.16 else TM,max(y,-.0),30,out=.052+.045*min(1,i/3)**.8+.02*(i/7)); r[:,1]=y; r[:,[0,2]]*=1+.03*np.sin(np.arange(30)*2.1+i*.3)[:,None]*(i/7); rows.append(r)
P,F=loft(rows); F=F[:,::-1]; W=np.zeros((len(P),B),np.float32); k=np.clip((.10-P[:,1])/.45,0,1)**.8*.94; L_=1/(1+np.exp(-P[:,0]*22)); W[:,BI['upperleg01.L']]=k*L_; W[:,BI['upperleg01.R']]=k*(1-L_); W[:,BI['root']]=1-k
part(14,P,F,torso_uv(P,F,-.55,.74),W,'torso',1,'coat')
solid(16,rbox((.10,.20,.26),(.215,.02,.0),(0,0,.1)),'canvas','root','satchel')
if __name__=='__main__': print('triangles',sum(len(p['F']) for p in PARTS)); 
