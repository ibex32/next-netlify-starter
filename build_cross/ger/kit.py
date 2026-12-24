from pieces import *
PCS.clear(); from skimage import measure
import scipy.ndimage as nd
_j=pickle.load(open(OUT+'cloth.pkl','rb'))[0]; JM=trimesh.Trimesh(_j['LP'],_j['LF'],process=False); TM=trimesh.Trimesh(TP_,TF_,process=False)
def grid(nu,nv,close=True):
    F=[]; 
    for i in range(nv-1):
        for k in range(nu if close else nu-1): a=i*nu+k;b=i*nu+(k+1)%nu;c=a+nu;d=b+nu; F+=[[a,b,d],[a,d,c]]
    return np.array(F)
def orient(P,F,c=None):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); q=P[F].mean(1)-(P.mean(0) if c is None else c); return F if (n*q).sum()>0 else F[:,::-1]
def sdf(f,lo,hi,h,it=2):
    lo,hi=np.array(lo)-h*3,np.array(hi)+h*3; n=np.ceil((hi-lo)/h).astype(int)+1; X=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1); D=f(X.reshape(-1,3)).reshape(n); P,F,_,_=measure.marching_cubes(D,0,spacing=(h,)*3); P=P+lo; F=orient(P,F[:,::-1]); return lap(P,F,it,.5),F
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
def rb(P,c,s,r): q=np.abs(P-np.array(c))-(np.array(s)/2-r); return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def rot(P,a,ax,c): from scipy.spatial.transform import Rotation as Ro; return Ro.from_euler(ax,a).apply(P-np.array(c))+np.array(c)
cloth=lambda P,F,base,s=0,k=1:dirt(P,nr(P,F),cavity(P,F,20)*1.6,base,k,s)
weave=lambda P,a=900:.05*np.sign(np.sin(P[:,0]*a)*np.sin(P[:,1]*a)*np.cos(P[:,2]*a))
# ---------------------------------------------------------------- helmet, net, scrim, straps
C0=np.array([0,.862,.041]); A,Bz=.1180,.1380
def helm(u,v,off=0):
    """u round (0 front), v 0 crown to 1 rim"""
    fr=np.cos(u); vv=np.clip(v/.70,0,1)*np.pi/2; r=np.sin(vv)**.92; y=.106*np.cos(vv)**.95; t=np.clip((v-.70)/.30,0,1); side=1-S(.35,.86,fr); r=r+t**1.15*(.105*side+.150*(1-side)*np.clip(fr,0,1)); y=y-t**.9*(.021+.040*side+.006*np.clip(-fr,0,1)); P=np.stack([np.sin(u)*r*A*.985,y,np.cos(u)*r*Bz],-1); return P
def shell(nu,nv): u,v=np.meshgrid(np.linspace(0,2*np.pi,nu,endpoint=False),np.linspace(.0008,1,nv)); P=helm(u.ravel(),v.ravel()); F=orient(P,grid(nu,nv)); return P,F,u.ravel(),v.ravel()
P,F,u,v=shell(900,360); N=nr(P,F); q=np.stack([np.sin(u),np.cos(u)],1)*(np.arccos(np.clip(P[:,1]/.112,-1,1))**1.0*.122+np.maximum(0,-P[:,1])*1.0)[:,None]; q+=.0022*np.stack([vn(P,45,1),vn(P,45,2)],1); g=.0128; a=(q[:,0]+q[:,1])/g/1.414*2**.5/1.414; b=(q[:,0]-q[:,1])/g/1.414; da=np.abs(a-np.round(a))*g; db=np.abs(b-np.round(b))*g; st=np.maximum(np.sqrt(np.clip(1-(da/.00125)**2,0,1)),np.sqrt(np.clip(1-(db/.00125)**2,0,1))); kn=np.clip(1-(np.hypot(da,db)/.0027)**2,0,1)**.5; net=np.maximum(st*.0017,kn*.0029); tw=np.sin((q[:,0]*1.0+q[:,1]*.3)*5200)*.12
net=net*0;st=st*0
scr=(fbm(P,34,3)>.02)&(st>.2)|(fbm(P,34,3)>.16)&(vn(P,190,2)>-.1); sc=scr*(.0016+.0014*vn(P,230,5)); H=.0004*vn(P,120,3)+.0012*sum(S(.0052,.0040,np.linalg.norm(P-helm(np.array([a_]),np.array([.60])),axis=1)) for a_ in(1.45,-1.45,np.pi))+.0011*bump(v-.985,.012); scr=scr*0>1
band=np.zeros(len(P)); H=np.where(band>.02,H*(1-band*.75)+band*.0042,H)                 # elastic band holding the net down
paint=rgb(60,65,56)*(1+.16*fbm(P,18,4)+.10*vn(P,260,5))[:,None]; chip=(fbm(P,60,8)>.42)&(v>.9); paint=np.where(chip[:,None],rgb(74,60,48),paint); nc=rgb(98,92,62)*(1+.18*vn(P,60,3)+tw)[:,None]; sk=np.where((vn(P,26,9)>0)[:,None],rgb(104,86,54),rgb(76,84,48))*(1+.25*vn(P,240,1))[:,None]; col=paint*(1-.35*np.clip(lap((net>.0004).astype(float)[:,None],F,4)[:,0],0,1))[:,None]; t=S(.0003,.0008,net)[:,None]; col=col*(1-t)+nc*t; col=np.where(scr[:,None],sk,col); col=col*(1-band[:,None])+rgb(74,74,50)*(1+.1*np.sin(P[:,1:2]*4200))*band[:,None]; rg=np.where((net<.0004)&~scr,.62,.95)
ph=np.hypot(u-np.pi*2*(u>np.pi),0)  # the spade the regiment painted on the side
W1=one('head',1)
LPh,LFh,lu,lv=shell(48,17); LPh=LPh+nr(LPh,LFh)*.0016
def rim(P,F,u,nu,nv):
    k=(nv-1)*nu; a=P[k:]; I=[a]; 
    for s,dy in((.965,.0025),(.93,.012),(.80,.045),(.5,.075)): I.append(a*[s,1,s]+[0,dy,0])
    Q=np.concatenate(I[1:]); FF=grid(nu,5); m=np.concatenate([np.arange(k,k+nu),len(P)+np.arange(4*nu)]); return np.r_[P,Q],np.r_[F,m[FF]]
HP_,HF_=rim(P+N*H[:,None],F,u,900,360); LP_,LF_=rim(LPh,LFh,lu,48,17); ex=len(HP_)-len(P); ug=col*(1+.10*fbm(P,70,6))[:,None]; rg=np.full(len(P),.70)
for nm_,c_ in(('helmet',ug),('helmetw',(lambda m:ug*(1-m)+rgb(168,172,172)*(1+.10*fbm(P,40,5)-.12*S(.2,.7,fbm(P,22,9)))[:,None]*m)((S(-.32,-.05,fbm(P,26,7)+.35*fbm(P,90,3))*S(1.0,.93,v)*(1-.6*(vn(P,170,4)>.55)))[:,None]))): add(nm_,HP_+C0,HF_,np.r_[c_,np.tile(rgb(58,50,40),(ex,1))],np.r_[rg,np.full(ex,.8)],0,LP_+C0,LF_,np.tile(W1,(len(LP_),1)),0,1.0)
# loose ends of scrim standing off the net, so the outline is not a clean dome
Q=[];FQ=[];CQ=[]; r2=np.random.default_rng(4)
for i in range(120):
    uu=r2.uniform(0,2*np.pi); vv=r2.uniform(.25,.92); p=helm(np.array([uu]),np.array([vv]))[0]; n=p/np.linalg.norm(p); d=np.cross(n,r2.normal(size=3)); d/=np.linalg.norm(d); s=np.cross(n,d); L=r2.uniform(.022,.052); w=r2.uniform(.006,.012); b0=len(Q)*0+sum(len(x) for x in Q); pts=[]
    for k in range(4): t=k/3; c=p+n*(.004+.015*np.sin(t*2.6)*r2.uniform(.4,1.3))+d*L*(t-.5); pts+=[c-s*w/2*(1-.4*t),c+s*w/2*(1-.4*t)]
    Q.append(np.array(pts)); FQ+= [[b0+a for a in f] for k in range(3) for f in((2*k,2*k+1,2*k+3),(2*k,2*k+3,2*k+2))]; CQ.append(np.tile(rgb(*[(104,86,54),(78,86,50),(92,88,60)][i%3])*r2.uniform(.75,1.1),(8,1)))
P=np.concatenate(Q); F=np.array(FQ); F2=np.r_[F,F[:,::-1]+len(P)]; P2=np.r_[P,P-P/np.linalg.norm(P,axis=1,keepdims=True)*.0006]; hp,hf=trimesh.remesh.subdivide(P2,F2); hp,hf=trimesh.remesh.subdivide(hp,hf); c=np.concatenate(CQ+CQ); ci=cKDTree(P2).query(hp)[1]; add('scrim',hp+C0,hf,c[ci]*(1+.25*vn(hp,300,2))[:,None],.96,0,P2+C0,F2,np.tile(W1,(len(P2),1)),0,.8)
BMf=tri(QUADS['body']); BM=trimesh.Trimesh(V,BMf,process=False)
def ribbon(name,C,Nn,w,t,col,wt,lown,rough=.92,edge=.0,cloth_=0,ser=1):
    C=np.asarray(C,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; Nn=np.asarray(Nn,float)
    def build(n,m):
        s=np.linspace(0,d[-1],n); c=np.stack([np.interp(s,d,C[:,k]) for k in range(3)],1); c=nd.gaussian_filter1d(c,n/len(C)*.5,axis=0,mode='nearest'); nn=np.stack([np.interp(s,d,Nn[:,k]) for k in range(3)],1); nn=nd.gaussian_filter1d(nn,n/len(C)*.8,axis=0,mode='nearest'); nn/=np.linalg.norm(nn,axis=1,keepdims=True); tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); sd=np.cross(tg,nn); sd/=np.linalg.norm(sd,axis=1,keepdims=True); a=np.linspace(-1,1,m); pr=[(x,t) for x in a]+[(1,0)]+[(-1,0)]; k=len(pr); P=np.concatenate([[c[i]+sd[i]*x*w/2+nn[i]*h for x,h in pr] for i in range(n)]); F=orient(P,grid(k,n)); F=F if (np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])*nn[np.minimum(F[:,0]//k,n-1)]).sum()>0 else F[:,::-1]; return P,F,np.repeat(s,k),np.tile([x for x,_ in pr],n)
    P,F,s,x=build(max(40,int(d[-1]/.0012)),15); cc=np.asarray(col)*(1+.06*np.sign(np.sin(s*2600))+.12*fbm(P,30,3)-.22*bump(np.abs(x)-1,.12)*ser)[:,None]; LPp,LFp,_,_=build(lown,2); add(name,P,F,cc,rough,0,LPp,LFp,wt(LPp),cloth_)
# chin straps: down past the ear, round under the jaw, with the leather cup
def plane_path(p0,p1,p2,n=26):
    nn=np.cross(p1-p0,p2-p0); nn/=np.linalg.norm(nn); sec=trimesh.intersections.mesh_plane(BM.submesh([np.where((V[BMf][...,1].min(1)>.66)&(np.abs(V[BMf][...,0]).max(1)<.1))[0]],append=True),nn,p0).reshape(-1,3); c=(p0+p2)/2; e1=(p2-p0)/np.linalg.norm(p2-p0); e2=np.cross(nn,e1); e2*=np.sign((p1-c)@e2); a=np.arctan2((sec-c)@e2,(sec-c)@e1); r=np.linalg.norm(sec-c,axis=1); out=[]; no=[]
    for th in np.linspace(np.pi,0,n): k=np.abs(a-th)<.09; R=r[k].max() if k.any() else np.nan; out.append(R)
    R=np.array(out); ok=~np.isnan(R); R=np.interp(np.arange(n),np.arange(n)[ok],R[ok]); R=nd.gaussian_filter1d(nd.maximum_filter1d(R,3),1.2); th=np.linspace(np.pi,0,n); D=np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2; return c+D*(R+.0045)[:,None],D
C,Nn=plane_path(np.array([-.078,.850,.028]),np.array([0,.722,.098]),np.array([.078,.850,.028])); ribbon('chinstrap',C,Nn,.0155,.0018,rgb(48,38,30),lambda P:one('head',len(P)),22)
k=slice(8,18); ribbon('chincup',C[k]+Nn[k]*.0012,Nn[k],.030,.0026,LEA*.9,lambda P:one('head',len(P)),9,.6)
# ---------------------------------------------------------------- knitted cap worn under the helmet, or alone
_hd=pickle.load(open(OUT+'heads.pkl','rb')); _sk=[trimesh.Trimesh(_hd[k]['P'],_hd['geo']['F'],process=False) for k in ('Mann','Vogt','Brandt')]; _c0=np.array([0,.852,.028])
def _rad():
    U,V_=np.meshgrid(np.linspace(0,2*np.pi,72,endpoint=False),np.linspace(.0,2.1,48)); D=np.stack([np.sin(U)*np.sin(V_),np.cos(V_),np.cos(U)*np.sin(V_)],-1).reshape(-1,3); R=np.zeros(len(D))
    for m in _sk:
        o,i,_=m.ray.intersects_location(np.tile(_c0,(len(D),1)),D,multiple_hits=False); r=np.zeros(len(D)); r[i]=np.linalg.norm(o-_c0,axis=1); R=np.maximum(R,r)
    R=R.reshape(U.shape); ear=(np.abs(np.sin(U))>.8)&(V_>1.35); R=np.where(ear,np.minimum(R,.083),R); R[R==0]=np.nan; R=np.where(np.isnan(R),np.nanmedian(R),R); return nd.gaussian_filter(R,(2.2,2.2),mode=('nearest','wrap'))
_R=_rad(); print('skull',_R.min().round(3),_R.max().round(3),_R[0].mean().round(3))
def cap(nu,nv):
    u,v=np.meshgrid(np.linspace(0,2*np.pi,nu,endpoint=False),np.linspace(.004,1,nv)); u,v=u.ravel(),v.ravel(); fr=np.cos(u); ph=np.clip(v/.8,0,1)*(1.66-.02*fr+.20*np.clip(-fr,0,1)-.05*np.abs(np.sin(u))**4); r=nd.map_coordinates(_R,[ph/2.1*47,u/(2*np.pi)*72],order=1,mode='grid-wrap'); r=r+.0075+.004*np.exp(-(ph/.5)**2)+.0045*S(.55,.74,v); D=np.stack([np.sin(u)*np.sin(ph),np.cos(ph),np.cos(u)*np.sin(ph)],1); P=D*r[:,None]; k=np.clip((v-.8)/.2,0,1); p2=ph-k*.27; r2=nd.map_coordinates(_R,[p2/2.1*47,u/(2*np.pi)*72],order=1,mode='grid-wrap')+.0120+.0050*np.minimum(k*5,1)**.5; Q=np.stack([np.sin(u)*np.sin(p2),np.cos(p2),np.cos(u)*np.sin(p2)],1)*r2[:,None]; P=np.where((v>.8)[:,None],Q,P)
    F=orient(P,grid(nu,nv)); m=v[F].min(1)>=.795; F=F.copy(); F[m]=F[m][:,::-1]; return P,F,u,v     # past the crease the wool shows its other side
P,F,u,v=cap(700,240); N=nr(P,F); H=.0024*fbm(P,26,3)*S(.78,.4,v)-.0012*bump(v-.40+.05*np.cos(u),.006)+.0008*bump(np.sin(u*.5),.02)*S(.8,.6,v)-.0010*bump(v-.93,.004); P=P+N*H[:,None]+_c0; L_,LF_,lu,lv=cap(36,13); L_=L_+_c0; cc=cloth(P,F,rgb(84,90,78),3,.4); 
def peak(nu,nv):
    a,b=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); a,b=a.ravel(),b.ravel(); an=a*.98; edge=P[(v>.70)&(v<.80)]; ea=np.arctan2(edge[:,0]-_c0[0],edge[:,2]-_c0[2]); er=np.hypot(edge[:,0]-_c0[0],edge[:,2]-_c0[2]); r0=np.array([er[np.argsort(np.abs(ea-q))[:20]].mean() for q in an]); ext=.047*np.sqrt(np.clip(1-a**2,0,1))**.8; r=r0-.004+b*ext; yb=np.interp(np.abs(an),[0,1],[0,-.006]); Q=np.stack([np.sin(an)*r,_c0[1]-.004+yb-b*.016*np.sqrt(np.clip(1-a**2,0,1))-.010*np.abs(a)**2*b,np.cos(an)*r+_c0[2]],1); F_=grid(nu,nv,False); n_=np.cross(Q[F_[:,1]]-Q[F_[:,0]],Q[F_[:,2]]-Q[F_[:,0]]); F_=F_ if n_[:,1].sum()>0 else F_[:,::-1]; return Q,F_
q1,f1=peak(160,50); q2,f2=peak(12,4); dn=[0,-.0032,0]; HPc=np.r_[P,q1,q1+dn]; HFc=np.r_[F,f1+len(P),f1[:,::-1]+len(P)+len(q1)]; cp=cloth(q1,f1,rgb(80,86,74),5,.4); LPc=np.r_[L_,q2,q2+dn]; LFc=np.r_[LF_,f2+len(L_),f2[:,::-1]+len(L_)+len(q2)]; cc=np.where((np.minimum(np.hypot(P[:,0]-.010,P[:,1]-_c0[1]-.018),np.hypot(P[:,0]-.010,P[:,1]-_c0[1]-.002))<.0062)[:,None]&(P[:,2]>.08)[:,None],rgb(110,112,104),cc); add('fieldcap',HPc,HFc,np.r_[cc,cp,cp*.7],.96,0,LPc,LFc,one('head',len(LPc)),1)
# ---------------------------------------------------------------- collar and scarf
rn=lambda th,y:0
def neck(th): return .068+.008*np.abs(np.sin(th)), .072+.006*np.clip(-np.cos(th),0,1)
def collar(nu,nv):
    th,t=np.meshgrid(np.linspace(.20,2*np.pi-.20,nu),np.linspace(0,1,nv)); th,t=th.ravel(),t.ravel(); a=np.abs((th+np.pi)%(2*np.pi)-np.pi); up=S(0,.34,t); out=S(.30,1,t); f=S(.9,.2,a); y=.700+.010*np.clip(-np.cos(th),0,1)*2-.022*f+.036*np.sin(np.clip(t/.42,0,1)*np.pi/2)-out*(.060+.020*f); rr=.0+.008*up+.010*np.sin(np.clip((t-.3)/.3,0,1)*np.pi/2)+out*(.022+.020*f); X,Z=neck(th); P=np.stack([np.sin(th)*(X+rr),y,.012+np.cos(th)*(Z+rr)],1); P[:,1]+=.004*vn(P,22,2)*out; return P,grid(nu,nv,False),t,a
P,F,t,a=collar(420,110); F=orient(P,F,[0,.60,.0]); N=nr(P,F); H=-.0010*(bump(t-.955,.012)+bump(a-.27,.012)*(t>.5))+.0014*fbm(P,60,2); HP=P+N*H[:,None]; th_=np.r_[HP,HP-N*.003]; hf=np.r_[F,F[:,::-1]+len(P)]; cc=cloth(HP,F,rgb(62,70,58),2); L_,LF_,_,_=collar(26,8); LF_=orient(L_,LF_,[0,.60,0]); n_=nr(L_,LF_); LL=np.r_[L_,L_-n_*.003]; LFF=np.r_[LF_,LF_[:,::-1]+len(L_)]; w=skin(LL,8); w[:,BI['head']]*=.2; add('collar',th_,hf,np.r_[cc,cc*.7],.94,0,LL,LFF,w,1)
def scarf(nu,nv):
    th,b=np.meshgrid(np.linspace(0,2*np.pi,nu,endpoint=False),np.linspace(0,2*np.pi,nv)); th,b=th.ravel(),b.ravel(); X,Z=neck(th); f=np.clip(np.cos(th),0,1); R=.017+.004*f; P=np.stack([np.sin(th)*(X+.012+R*np.cos(b)),.722-.012*f+(.026+.006*f)*np.sin(b)-.010*np.cos(th)*0,.014+np.cos(th)*(Z+.014+R*np.cos(b)*1.1)],1); return P,grid(nu,nv),th,b
P,F,th,b=scarf(700,150); F=orient(P,F,[0,.72,.014]) ; c=np.stack([np.sin(th)*.09,0*th+.72,.014+np.cos(th)*.1],1); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=F if (n*(P[F[:,0]]-c[F[:,0]])).sum()>0 else F[:,::-1]; N=nr(P,F)
fold=.0060*np.sin(b*3+th*1.0+1.4*fbm(P,20,2))+.0030*np.sin(b*7-th*2+2*fbm(P,30,3)); H=fold*S(-1,-.2,np.cos(b))+.0007*np.sin(th*520)*np.sin(b*70); HP=P+N*H[:,None]; L_,LF_,lt,lb=scarf(34,13); LF_=LF_ if (np.cross(L_[LF_[:,1]]-L_[LF_[:,0]],L_[LF_[:,2]]-L_[LF_[:,0]])*nr(P,F)[cKDTree(P).query(L_[LF_[:,0]])[1]]).sum()>0 else LF_[:,::-1]; dl,il=cKDTree(P).query(L_); L_=L_+N[il]*lap(H[:,None],F,30)[il]; w=skin(L_,10); w=w*.6; w[:,BI['neck01']]+=.4; add('scarf',HP,F,rgb(104,106,100)*(1+.18*np.clip(H/.006,-1,1)+.12*np.sin(th*520)*np.sin(b*70)+.1*fbm(P,30,4))[:,None],.97,0,L_,LF_,w,2)
# ---------------------------------------------------------------- belt, cartridge pouches, suspenders
def ringR(m,y,n=72,c=(0,.012),lim=.27):
    th=np.linspace(0,2*np.pi,n,endpoint=False); d=np.stack([np.sin(th),0*th,np.cos(th)],1); l,ri,_=m.ray.intersects_location(np.tile([c[0],y,c[1]],(n,1)),d,multiple_hits=True); R=np.zeros(n)
    for p,r in zip(l,ri): q=np.hypot(p[0]-c[0],p[2]-c[1]); R[r]=max(R[r],q if q<lim else 0)
    return th,R
BY=.200; R=np.max([ringR(JM,y)[1] for y in(BY-.022,BY-.011,BY,BY+.011,BY+.022)],0); th=np.linspace(0,2*np.pi,72,endpoint=False); R=nd.gaussian_filter1d(R,2,mode='wrap')+.002
bp=lambda a,o=0,y=BY:np.array([np.sin(a)*(np.interp(a%(2*np.pi),np.r_[th,2*np.pi],np.r_[R,R[0]])+o),y,.012+np.cos(a)*(np.interp(a%(2*np.pi),np.r_[th,2*np.pi],np.r_[R,R[0]])+o)])
aa=np.linspace(0,2*np.pi,90); bw=lambda P:mix(len(P),spine05=.55,root=.45); ribbon('belt',np.array([bp(a) for a in aa]),np.array([[np.sin(a),0,np.cos(a)] for a in aa]),.056,.0032,WEB*.95,bw,40)
def placed(fn,lo,hi,h,at,yaw,pit=0,rol=0):
    from scipy.spatial.transform import Rotation as Ro
    P,F=sdf(fn,lo,hi,h); M=Ro.from_euler('YXZ',[yaw,pit,rol]).as_matrix(); return P,F,(lambda Q:Q@M.T+at)
def pouchf(w,h,d): 
    def f(P): q=P.copy(); b=rb(q,(0,0,d/2),(w,h,d),.008); b2=rb(q,(0,h*.16,d/2+.0022),(w+.003,h*.70,d+.0016),.007); return np.minimum(b+.0015*np.sin(np.clip(q[:,1]/h+.5,0,1)*np.pi),b2)
    return f
HPs=[];HFs=[];CS=[];LPs=[];LFs=[]; nh=nl=0; w,h,d=.052,.070,.024; P,F=sdf(pouchf(w,h,d),(-w/2,-h/2,0),(w/2,h/2,d+.006),.00125); N=nr(P,F); H=.0010*vn(P,90,2)-.0009*(bump(np.abs(P[:,0])-w/2+.005,.0010)+bump(P[:,1]+h*.185,.0010))*(P[:,2]>d*.8); sn=S(.0062,.005,np.hypot(P[:,0],P[:,1]+h*.10))*(P[:,2]>d*.8); H+=sn*.0022; P=P+N*H[:,None]; cb=cloth(P,F,WEB,6,.4)*(1+weave(P))[:,None]; cb=np.where(sn[:,None]>.5,rgb(92,90,84),cb); lp,lf=dec(P,F,60)
for a in(.36,.80,1.24,1.68,2.12): 
    for sg in(1,-1):
        aq=a*sg; from_=np.array([[np.cos(aq),0,np.sin(aq)],[0,1,0],[-np.sin(aq),0,np.cos(aq)]]); T_=lambda Q:Q@from_.T+bp(aq,.002); HPs.append(T_(P)); HFs.append(F+nh); nh+=len(P); CS.append(cb*(1+.08*vn(T_(P),20,5))[:,None]); LPs.append(T_(lp)); LFs.append(lf+nl); nl+=len(lp)
LL=np.concatenate(LPs); add('pouches',np.concatenate(HPs),np.concatenate(HFs),np.concatenate(CS),.93,0,LL,np.concatenate(LFs),bw(LL),0)
def cast(m,o,d): l,ri,ti=m.ray.intersects_location(np.array([o],float),np.array([d],float),multiple_hits=True); return None if not len(l) else (lambda k:(l[k],m.face_normals[ti[k]]))(np.argmin(np.linalg.norm(l-np.array(o),axis=1)))
for x,nm in((1,'suspL'),(-1,'suspR')):
    C=[];Nn=[]
    for X,Y,s in [(x*.080,.222,1),(x*.082,.29,1),(x*.084,.36,1),(x*.087,.43,1),(x*.090,.50,1),(x*.094,.565,1),(x*.097,.615,1)]+[(x*.098,z_,0) for z_ in(.055,.028,.0,-.028,-.05)]+[(x*.094,.60,-1),(x*.078,.53,-1),(x*.060,.46,-1),(x*.044,.39,-1),(x*.034,.32,-1),(x*.030,.225,-1)]:
        r=cast(JM,(X,.9,Y),(0,-1,0)) if s==0 else cast(JM,(X,Y,s*.6),(0,0,-s))
        if r: C.append(r[0]); Nn.append(r[1])
    C=np.array(C); Nn=nd.gaussian_filter1d(np.array(Nn),1.2,axis=0,mode='nearest'); C=np.stack([nd.gaussian_filter1d(C[:,k],.6,mode='nearest') for k in range(3)],1)+Nn*.0055; ribbon(nm,C,Nn,.046 if 1 else .03,.0034,WEB,lambda P:skin(P,10),30)
if __name__=='__main__': pickle.dump(PCS,open(OUT+'kit1.pkl','wb'))
