"""Clothes that go over the uniform: greatcoat skirts, capes, smocks, hoods, scarves, helmet covers, sacking on boots.
Each is hung on the dressed man by a cloth simulation (or taken off his surface), then given his bones. python3 dress.py [names]"""
import sys,json,base64,math,time,os,numpy as np,bpy,pymeshlab as ml
from mathutils import Vector as V3,noise; from mathutils.bvhtree import BVHTree; from scipy.spatial import cKDTree
A='/home/claude/trench/site/art/'; OUT='/home/claude/trench/dress/w/'; os.makedirs(OUT,exist_ok=True)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nz=lambda *p:noise.noise(V3(p))
def man(f,n,L=0):
    d=json.load(open(A+f)); r=lambda k,t:np.frombuffer(base64.b64decode(d[k]),t); p=r('p',np.int16).reshape(-1,3)/16000; k=r('k',np.uint8); b=r('b',np.uint8).reshape(-1,4); w=r('w',np.uint8).reshape(-1,4)/255.; q=d['men'][n][L]; ix=np.frombuffer(base64.b64decode(q['i']),np.uint16).astype(int).reshape(-1,3); return p,k,b,w,ix
P0,K0,B0,W0,I0=man('para.json','Tully'); P1,K1,B1,W1,I1=man('heer.json','Mann'); P2_,K2_,_,_,I2_=man('para.json','Kowalski')
def pick(P,K,I,f): m=f(P,K); return I[m[I].all(1)]
def join(*L):
    P=[];F=[];n=0
    for p,f in L: P.append(p); F.append(f+n); n+=len(p)
    return np.vstack(P),np.vstack(F)
cloth=lambda P,K:(K==1)&(P[:,1]<.80); body=lambda P,K:((K<=2)&(P[:,1]<.76))
NECK=(np.abs(P0[:,0])<.12)&(P0[:,1]>.55)&(P0[:,1]<.84)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.gravity=(0,-9.81,0)
def mk(name,P,F): m=bpy.data.meshes.new(name); m.from_pydata([tuple(map(float,p)) for p in P],[],[tuple(map(int,f)) for f in F]); m.update(); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); return o
def got(o): e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); P=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',P); return P.reshape(-1,3)
def sim(name,P,F,pin,col,frames=70,mass=.4,bend=8,tens=22,shrink=0,damp=3,selfc=True,wind=None):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    c=mk('col',*col); c.modifiers.new('k','COLLISION'); c.collision.thickness_outer=.006; c.collision.thickness_inner=.05; c.collision.cloth_friction=14; c.collision.use_culling=False
    o=mk(name,P,F); g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(pin[i]),'REPLACE') for i in np.where(pin>0)[0]]
    m=o.modifiers.new('c','CLOTH'); s=m.settings; s.quality=8; s.mass=mass; s.tension_stiffness=s.compression_stiffness=tens; s.shear_stiffness=7; s.bending_stiffness=bend; s.tension_damping=s.compression_damping=6; s.bending_damping=.8; s.air_damping=damp; s.vertex_group_mass='pin'; s.pin_stiffness=1; m.collision_settings.distance_min=.007; m.collision_settings.collision_quality=4; m.collision_settings.use_self_collision=selfc; m.collision_settings.self_distance_min=.006; m.point_cache.frame_end=frames; t=time.time()
    for f in range(1,frames+1): sc.frame_set(f)
    Q=got(o); print(name,len(Q),'points',round(time.time()-t),'s moved',np.abs(Q-P).max().round(2),flush=True); return Q
def grid(nu,nv,f,closed=False):
    P=np.array([f(i/(nu if closed else nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)]); F=[]
    for j in range(nv-1):
        for i in range(nu if closed else nu-1): a=j*nu+i; b=j*nu+(i+1)%nu; F+=[(a,b,b+nu),(a,b+nu,a+nu)]
    return P,np.array(F),np.array([(i/(nu if closed else nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)])
def around(P,F,y,n=180,z0=-.01,lim=.32):
    """how far out the body is, all the way round, at a height"""
    T=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(f) for f in F]); o=[]
    for i in range(n):
        a=i/n*2*math.pi; d=V3((math.sin(a),0,math.cos(a))); h=T.ray_cast(V3((0,y,z0))+d*lim,-d,lim); o.append((h[0]-V3((0,y,z0))).length if h[0] else .12)
    return np.array(o)
def ring(a,R): return np.interp(a%(2*math.pi),np.linspace(0,2*math.pi,len(R)+1),np.append(R,R[0]))
def smooth(R,k):
    f=np.fft.rfft(R); f[k:]=0; return np.fft.irfft(f,len(R))
def skirt(name,y0,y1,flare,full,gap,mass,bend,nu=150,nv=52,frames=80,wave=.012,opening=0.):
    col=join((P0,pick(P0,K0,I0,cloth)),(P0,pick(P0,K0,I0,lambda P,K:(K<=1)&(P[:,1]<-.4)))); R=np.maximum(around(P0,pick(P0,K0,I0,cloth),y0),around(P1,pick(P1,K1,I1,cloth),y0)); R=np.maximum(smooth(R,7),R*.97)+.012
    def f(u,v):      # starts at the front edge and goes round to it again, lapping over
        a=gap+(2*math.pi-2*gap)*u if gap>0 else gap+(2*math.pi-2*gap)*u; y=y0+(y1-y0)*v; r=ring(a,R); r=r+(flare*v**.8)+wave*math.sin(a*full)*min(1,v*3)+.004*math.sin(a*5+1)+(.010 if gap<0 and u>.93 else 0); return (math.sin(a)*r,y,-.01+math.cos(a)*r*.96)
    P,F,U=grid(nu,nv,f); pin=np.where(U[:,1]<.03,1.,0)
    Q=sim(name,P,F,pin,col,frames,mass,bend); per=2*math.pi*(.20+flare*.5); return Q,F,np.stack([U[:,0]*per,(1-U[:,1])*(y0-y1)],1)
def nearw(Q,P=P0,B=B0,W=W0,mask=None,it=12,k=10):
    """his bones, taken from the nearest cloth and then evened out over the garment"""
    m=np.where(mask if mask is not None else (K0<=2)&(P0[:,1]<.8))[0]; T=cKDTree(P[m]); d,i=T.query(Q,k=k); M=np.zeros((len(Q),100)); g=1/(d+.01)
    for j in range(k):
        q=m[i[:,j]]
        for c in range(4): np.add.at(M,(np.arange(len(Q)),B[q,c]),W[q,c]*g[:,j])
    return M/M.sum(1,keepdims=True)
def even(M,F,it,keep=None):
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(M))[:,None]
    for _ in range(it): A_=np.zeros_like(M); np.add.at(A_,e[:,0],M[e[:,1]]); M=M*.4+.6*A_/np.maximum(n,1)
    return M/M.sum(1,keepdims=True)
def legs(Q,top=.20,low=0.):
    """a skirt: hung from the hips, carried by the thighs, both of them in the middle"""
    M=np.zeros((len(Q),100)); x,y=Q[:,0],Q[:,1]; t=.86*S(top,top-.42,y); s=S(-.13,.13,x); kn=low*S(-.24,-.44,y); M[:,1]=(1-t)*S(.05,.25,y); M[:,0]=(1-t)*(1-S(.05,.25,y))
    for sd,hip,th,lo in((s,67,68,69),(1-s,73,74,75)): M[:,hip]+=t*sd*.25*S(-.2,.1,y); r=t*sd*(1-.25*S(-.2,.1,y)); M[:,th]+=r*(1-kn); M[:,lo]+=r*kn
    return M/M.sum(1,keepdims=True)
def decim(P,F,X,n,bd=True):
    """fewer triangles, keeping the folds. X rides along"""
    ms=ml.MeshSet(); ms.add_mesh(ml.Mesh(P,F)); ms.meshing_decimation_quadric_edge_collapse(targetfacenum=n,preserveboundary=bd,boundaryweight=1.5,preservenormal=True,optimalplacement=False,qualitythr=.35); m=ms.current_mesh(); p,f=m.vertex_matrix(),m.face_matrix(); d,i=cKDTree(P).query(p); return P[i],f,[x[i] for x in X]
def normals(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,c],n) for c in range(3)]; return N/np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True))
def shade(P,F,N,col,far=.22,n=56):
    T=BVHTree.FromPolygons([tuple(p) for p in np.vstack([P,col[0]])],[tuple(f) for f in np.vstack([F,col[1]+len(P)])]); r=np.random.default_rng(2); D=r.normal(size=(n,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); o=np.ones(len(P))
    for i in range(len(P)):
        h=t=0; q=V3(P[i])+V3(N[i])*.006
        for d in D:
            c=float(d@N[i])
            if c<.08: continue
            t+=c; z=T.ray_cast(q,V3(d),far)[3]
            if z is not None: h+=c*(1-(z/far)**.7)
        o[i]=1-h/max(t,1e-6)
    return o
def curve(P,F,N,it=10):
    """hollows and ridges of the folds: hollows dark, ridges worn light"""
    Q=even(np.hstack([P,np.ones((len(P),1))]),F,it) if 0 else None; e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(P))[:,None]; L=P.copy()
    for _ in range(it): A_=np.zeros_like(L); np.add.at(A_,e[:,0],L[e[:,1]]); L=L*.4+.6*A_/np.maximum(n,1)
    return ((P-L)*N).sum(1)
def flipout(P,F,c=(0,None,-.01)):
    N=normals(P,F); d=P.copy(); d[:,0]-=c[0]; d[:,1]=0 if c[1] is None else d[:,1]-c[1]; d[:,2]-=c[2]; return F[:,::-1] if (N*d).sum()<0 else F
R={}
def keep(name,P,F,U,M,tris,col=None,c=(0,None,-.01),lay='coat',ao=1.):
    F=flipout(P,F,c); N=normals(P,F); a=shade(P,F,N,col or (P0,pick(P0,K0,I0,body)))*ao+(1-ao); k=curve(P,F,N); a=np.clip(a*(1+np.clip(k*26,-.38,.30)),.12,1.25); L=[]
    for n in tris:
        p,f,(u,m,nn,s)=decim(P,F,[U,M,N,a],n); L.append((p,f,u,m,nn,s)); 
    R[name]=dict(L=L,lay=lay); np.save(OUT+'one_'+name+'.npy',R[name],allow_pickle=True); np.savez(OUT+name+'.npz',P=P,F=F,U=U,M=M,a=a); print(name,[len(q[1]) for q in L],flush=True)
want=sys.argv[1:]; on=lambda n:not want or n in want
if on('coat'):
    Q,F,U=skirt('coat',.232,-.46,.13,17,-.10,.62,14); M=even(legs(Q,low=.55),F,8); keep('coat',Q,F,U,M,(1500,420))
if on('coatb'):      # hem turned up and buttoned back in front, the way men wore it to walk
    Q,F,U=skirt('coatb',.232,-.30,.12,14,.10,.55,11); M=even(legs(Q,low=.3),F,8); keep('coatb',Q,F,U,M,(1300,380))
if on('smock'):
    Q,F,U=skirt('smock',.225,-.17,.115,21,-.06,.24,3,nv=34); M=even(legs(Q,low=0),F,6); keep('smock',Q,F,U,M,(1100,320),lay='linen')
def disc(name,rad,hole,mass,bend,lay,tris,frames=95,off=(0,.02)):
    col=join((P0,pick(P0,K0,I0,body))); n,k=150,46
    def f(u,v): a=u*2*math.pi; r=hole+(rad(a)-hole)*v; return (math.sin(a)*r+off[0],.735+.03*v+.012*math.sin(a*9)*v,math.cos(a)*r+off[1])
    P,F,U=grid(n,k,f,True); pin=np.where(U[:,1]<.02,.92,0); Q=sim(name,P,F,pin,col,frames,mass,bend,damp=2); uv=np.stack([P[:,0],P[:,2]],1); M=even(nearw(Q),F,22); keep(name,Q,F,uv,M,tris,lay=lay,c=(0,.4,0))
if on('sheet'): disc('sheet',lambda a:.66+.10*abs(math.cos(2*a))+.05*math.cos(a+2),.095,.22,2.2,'linen',(1900,520))
if on('zelt'): disc('zelt',lambda a:.60+.30*max(0,math.cos(1.5*(a-math.pi/3)) if False else math.cos(a*2)**2)*.9,.10,.38,7,'splinter',(1700,480))
if on('scarf'):
    rng=np.random.default_rng(3)
    def f(u,v):
        a=u*2*math.pi*2.15-1.2; b=v*2*math.pi; lay_=(a+1.2)/(2*math.pi); R_=.083+.012*lay_+.006*math.sin(a*3); y=.700+.040*lay_+.010*math.sin(a+.6)-.022*math.cos(a); r1,r2=.030,.024; w=1+.22*nz(a*2.2,math.cos(b)*1.5,math.sin(b)*1.5)+.10*nz(a*6,math.cos(b)*3,math.sin(b)*3); return (math.sin(a)*(R_+math.cos(b)*r2*w),y+math.sin(b)*r1*w,.030+math.cos(a)*(R_+math.cos(b)*r2*w))
    P,F,U=grid(110,16,f,False); g=lambda u,v:(-.045+.055*u+.012*math.sin(v*7),.690-.24*v,.155+.035*math.sin(v*2.4)+.010*nz(u*4,v*5,2)+.012*math.sin(u*9+v*3)*v); P2,F2,U2=grid(9,22,g); P_,F_=join((P,F),(P2,F2)); U_=np.vstack([U*[1.2,.17],U2*[.055,.24]]); m=np.zeros((len(P_),100)); y=P_[:,1]; h=S(.70,.78,y); m[:,13]=h*.45; m[:,10]=(1-h)*S(.62,.70,y)*.8+h*.55; m[:,7]=1-m.sum(1); keep('scarf',P_,F_,U_,m,(900,260),c=(0,.70,.03))
HEL=lambda P,K:(K==0)&(P[:,1]>.80)
def shell(P,I,K,cen,nu,nv,lat0,lat1,off,wr,face=None):
    f_=pick(P,K,I,HEL); T=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(f) for f in f_]); 
    def f(u,v):
        a=u*2*math.pi; e=lat0(a)+(lat1-lat0(a))*v; d=V3((math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e))); h=T.ray_cast(V3(cen)+d*.5,-d,.5); r=(h[0]-V3(cen)).length if h[0] else None; return a,e,d,r
    return f
def smooth2(R_,it=3,closed=True):
    for _ in range(it): R_=(R_+np.roll(R_,1,1)+np.roll(R_,-1,1)+np.vstack([R_[:1],R_[:-1]])+np.vstack([R_[1:],R_[-1:]]))/5
    return R_
def headw(P): m=np.zeros((len(P),100)); y=P[:,1]; h=S(.70,.80,y); m[:,13]=h; m[:,10]=(1-h)*S(.60,.70,y); m[:,7]=1-m.sum(1); return m
for nm,(P,K,I) in(('covus',(P2_,K2_,I2_)),('covde',(P1,K1,I1))):
    if on(nm):
        nu,nv=72,26; cen=(0,.875,.020); f=shell(P,I,K,cen,nu,nv,lambda a:math.radians(-8 if nm=='covus' else -16-8*abs(math.sin(a))),math.pi/2,.006,.004); G=[[f(i/nu,j/(nv-1)) for i in range(nu)] for j in range(nv)]; R_=np.array([[q[3] or np.nan for q in r] for r in G]); fill=np.nanmean(R_,1); 
        for j in range(nv):
            b=np.isnan(R_[j]); R_[j][b]=np.interp(np.where(b)[0],np.where(~b)[0],R_[j][~b],period=nu) if (~b).any() else R_[min(nv-1,j+1)][b]
        for j in range(nv): R_[j]=np.where(np.isnan(R_[j]),np.nanmean(R_[j-1]) if j else .13,R_[j])
        R_=np.maximum(smooth2(R_,3),R_)+(.0045 if nm=='covde' else .003); Q=[]
        for j in range(nv):
            for i in range(nu): a,e,d,_=G[j][i]; w=.0045*nz(math.sin(a)*3,e*6,math.cos(a)*3)+.0035*abs(nz(math.sin(a)*8+4,e*9,math.cos(a)*8)); w+= .003*math.sin(a*23)*max(0,1-j/4); Q.append(V3(cen)+d*(R_[j,i]+w))
        F=[]
        for j in range(nv-1):
            for i in range(nu): p,q=j*nu+i,j*nu+(i+1)%nu; F+=[(p,q,q+nu),(p,q+nu,p+nu)]
        Q=np.array(Q); keep(nm,Q,np.array(F),np.stack([Q[:,0],Q[:,2]+Q[:,1]],1),headw(Q)*0+np.eye(100)[13],(620,200),c=(0,.86,.02),lay='linen',ao=.7)
if on('hood'):      # a snow hood pulled up over the helmet, gathered under the chin, open for the face
    P,K,I=P1,K1,I1; nu,nv=84,34; cen=V3((0,.845,.015)); f_=np.vstack([pick(P,K,I,HEL),pick(P,K,I,lambda P,K:(K==3)&(P[:,1]>.62)),pick(P,K,I,cloth)]); T=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(q) for q in f_]); R_=np.zeros((nv,nu)); D=[]
    for j in range(nv):
        e=math.radians(-78+168*j/(nv-1))
        for i in range(nu): a=i/nu*2*math.pi; d=V3((math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e))); D.append((a,e,d)); h=T.ray_cast(cen+d*.42,-d,.42); R_[j,i]=min(.215,(h[0]-cen).length if h[0] else .13)
    R_=np.maximum(smooth2(R_,5),R_*.995)+.010; Q=np.array([cen+d*(R_[n//nu,n%nu]+.009*nz(math.sin(a)*2.5,e*4,math.cos(a)*2.5)+.007*abs(nz(math.sin(a)*7,e*8,math.cos(a)*7))) for n,(a,e,d) in enumerate(D)]); F=[]
    face=lambda n:(lambda a,e:abs(((a+math.pi)%(2*math.pi))-math.pi)<math.radians(50)*math.sqrt(max(0,1-((math.degrees(e)-(-14))/37)**2)))(D[n][0],D[n][1])
    for j in range(nv-1):
        for i in range(nu):
            p,q=j*nu+i,j*nu+(i+1)%nu
            for t in((p,q,q+nu),(p,q+nu,p+nu)):
                if not any(face(n) for n in t): F.append(t)
    F=np.array(F); u=np.unique(F); r=-np.ones(len(Q),int); r[u]=np.arange(len(u)); Q=Q[u]; F=r[F]; keep('hood',Q,F,np.stack([Q[:,0]+Q[:,2],Q[:,1]],1),even(headw(Q),F,6),(1000,300),c=(0,.84,.015),lay='linen',ao=.8)
if on('wraps'):
    f_=pick(P0,K0,I0,lambda P,K:(K<=1)&(P[:,1]<-.50)); u=np.unique(f_); r=-np.ones(len(P0),int); r[u]=np.arange(len(u)); ms=ml.MeshSet(); ms.add_mesh(ml.Mesh(P0[u],r[f_])); ms.generate_resampled_uniform_mesh(cellsize=ml.PureValue(.009),offset=ml.PureValue(.010),mergeclosevert=True,absdist=False); ms.meshing_remove_connected_component_by_face_number(mincomponentsize=400); ms.apply_coord_laplacian_smoothing(stepsmoothnum=6); m=ms.current_mesh(); P,F=m.vertex_matrix(),m.face_matrix(); keepv=P[:,1]<-.575+.030*np.sin(np.arctan2(P[:,0]-np.sign(P[:,0])*.185,P[:,2])*3+np.sign(P[:,0]))+.012*np.sin(np.arctan2(P[:,0]-np.sign(P[:,0])*.185,P[:,2])*11); F=F[keepv[F].all(1)]; u=np.unique(F); r=-np.ones(len(P),int); r[u]=np.arange(len(u)); P=P[u]; F=r[F]; N=normals(P,F); s=np.sign(P[:,0]); P=P+N*np.array([.014*nz(p[0]*14,p[1]*16,p[2]*14)+.009*abs(nz(p[0]*30,p[1]*22,p[2]*30))-.004-.012*(math.exp(-((p[1]+.62+.1*p[2])/.008)**2)+math.exp(-((p[1]+.695-.05*p[2])/.008)**2)+math.exp(-((p[2]-.12)/.008)**2)*(p[1]<-.70)) for p in P])[:,None]
    P[:,1]=np.maximum(P[:,1],-.832); M=even(nearw(P,mask=(K0<=1)&(P0[:,1]<-.45)),F,4); keep('wraps',P,F,np.stack([P[:,0]*1.0+P[:,2],P[:,1]],1),M,(1500,420),c=(0,None,.05),lay='burlap',ao=.8)
import glob
if 'again' in want:      # from what was already hung
    for n,t,l in(('coat',(1500,420),'coat'),('coatb',(1300,380),'coat'),('smock',(1100,320),'linen'),('sheet',(1900,520),'linen'),('zelt',(1700,480),'splinter'),('scarf',(900,260),'coat')):
        z=np.load(OUT+n+'.npz'); N=normals(z['P'],z['F']); L=[]
        for k in t: p,f,(u,m,nn,a)=decim(z['P'],z['F'],[z['U'],z['M'],N,z['a']],k); L.append((p,f,u,m,nn,a))
        np.save(OUT+'one_'+n+'.npy',dict(L=L,lay=l),allow_pickle=True)
print(sorted(glob.glob(OUT+'one_*')))
