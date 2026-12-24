import sys; sys.argv=['x']
"""Fit the hand to each gun: the fingers close until they touch the real surface, and nothing is allowed inside it."""
import json,base64,sys
from anim import *
from scipy.ndimage import distance_transform_edt as edt, map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
FL=np.diag([-1.,1,-1]); s_='.R'
def solid(name,lo,hi,h=.0011,parts=None,mirror=False,xf=None):
    g=json.load(open(f'guns/{name}.json')); P=np.frombuffer(base64.b64decode(g['p']),'<i2').reshape(-1,3)/20000.; I=np.frombuffer(base64.b64decode(g['i']),'<u2').astype(int); ps=g['parts'] if parts is None else [g['parts'][k] for k in parts]; T=np.concatenate([I[a:a+n].reshape(-1,3) for a,n in ps]); T=P[T]
    if xf is not None: T=T+xf
    if mirror: T=T*[-1,1,1]; T=T[:,::-1]
    lo=np.array(lo); hi=np.array(hi); n=np.ceil((hi-lo)/h).astype(int); W=np.zeros(n+[1,0,0],np.int16)
    # signed crossings along x
    a=(T-lo)/h
    for t in a:
        y0,y1=int(max(0,np.ceil(t[:,1].min()-.5))),int(min(n[1]-1,np.floor(t[:,1].max()-.5))); z0,z1=int(max(0,np.ceil(t[:,2].min()-.5))),int(min(n[2]-1,np.floor(t[:,2].max()-.5)))
        if y1<y0 or z1<z0: continue
        Y,Z=np.meshgrid(np.arange(y0,y1+1),np.arange(z0,z1+1),indexing='ij'); py=Y+.5003; pz=Z+.5007; A,B_,C_=t; d=(B_[1]-A[1])*(C_[2]-A[2])-(B_[2]-A[2])*(C_[1]-A[1])
        if abs(d)<1e-12: continue
        v=((py-A[1])*(C_[2]-A[2])-(pz-A[2])*(C_[1]-A[1]))/d; w=((B_[1]-A[1])*(pz-A[2])-(B_[2]-A[2])*(py-A[1]))/d; k=(v>=0)&(w>=0)&(v+w<=1)
        if not k.any(): continue
        x=A[0]+v[k]*(B_[0]-A[0])+w[k]*(C_[0]-A[0]); xi=np.clip(np.ceil(x-.5),0,n[0]).astype(int); np.add.at(W,(xi,Y[k],Z[k]),1 if d<0 else -1)
    W=np.cumsum(W,0)[:-1]; ins=W>0; f=gaussian_filter((edt(~ins)-edt(ins)).astype(np.float32)*h,.6)
    print(name,'solid litres*1000',round(ins.sum()*h**3*1e6,1)); return lambda p:map_coordinates(f,((p-lo)/h-.5).T,order=1,mode='nearest')
hb=[i for i,n in enumerate(BN) if n.endswith(s_) and n.startswith(('wrist','metacarpal','finger'))]; hw=VW[:,hb].sum(1); arm=[BI['lowerarm01.R'],BI['lowerarm02.R']]
f0,n0=PALM[s_]; AX=u(np.cross(f0,n0)); print('hand bones',[BN[i] for i in hb])
bone=lambda q,j:BI[f'finger{q}-{j}{s_}']
def tm(x,R0,p0):
    """bone transforms in the gun's frame. x: wrist shift(3) turn(3); four fingers x (bend1,bend2,bend3,splay); thumb base(3) bend bend"""
    RR={};PP={}; w=BI['wrist'+s_]; RR[w]=Ro.from_rotvec(x[3:6]).as_matrix()@R0; PP[w]=p0+x[:3]
    loc={}
    for k,q in enumerate(range(2,6)):
        a=x[6+k*4:10+k*4]; loc[bone(q,1)]=Ro.from_rotvec(n0*a[3])*Ro.from_rotvec(AX*a[0]); loc[bone(q,2)]=Ro.from_rotvec(AX*a[1]); loc[bone(q,3)]=Ro.from_rotvec(AX*a[2])
    t=x[22:27]; loc[bone(1,1)]=Ro.from_rotvec(t[:3]); tx=TX; loc[bone(1,2)]=Ro.from_rotvec(tx*t[3]); loc[bone(1,3)]=Ro.from_rotvec(tx*t[4])
    for i in hb:
        if i==w: continue
        p=PAR[i]; RR[i]=RR[p]@loc[i].as_matrix() if i in loc else RR[p]; PP[i]=PP[p]+RR[p]@(HEAD[i]-HEAD[p])
    return RR,PP
# the thumb bends about its own axis
_a=HEAD[bone(1,2)]-HEAD[bone(1,1)]; _c=HEAD[bone(1,3)]-HEAD[bone(1,2)]; tip=V[VW[:,bone(1,3)]>.8]; tipc=tip[np.argmax((tip-HEAD[bone(1,3)])@u(_c))]
TX=u(np.cross(u(tipc-HEAD[bone(1,2)]),n0)); print('thumb axis',TX.round(2),'finger axis',AX.round(2))
rng=np.random.default_rng(1); sel=np.where(hw>.6)[0]
def nrm():
    F=bi; n=np.zeros_like(V); 
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(n,F[:,k],fn) for k in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
bi=np.array([[p[0] for p in q] for q in G['body']]); used=np.zeros(len(V),bool); used[np.unique(bi)]=True; sel=sel[used[sel]]; VN=nrm(); print('hand points',len(sel))
def pads(b,th=.35,far=0.): 
    d=VN@n0 if b not in(bone(1,2),bone(1,3)) else VN@u(np.cross(TX,u(_c)))*1
    k=np.where((VW[:,b]>.55)&used&(d>th))[0]; return k
idx={v:i for i,v in enumerate(sel)}
def skin(RR,PP,vs): 
    o=np.zeros((len(vs),3)); s=0
    for b in hb: w=VW[vs,b][:,None]; o+=w*((V[vs]-HEAD[b])@RR[b].T+PP[b]); s=s+w
    return o/np.maximum(s,1e-6)
def frame(fd,pn,palm): R0=basis(np.array(fd,float),np.array(pn,float))@basis(f0,n0).T; return R0,np.array(palm)-u(np.array(fd,float))*.078-u(np.array(pn,float))*.030
sub=sel[rng.permutation(len(sel))[:1100]]; PADS={(q,j):pads(bone(q,j)) for q in range(1,6) for j in(1,2,3)}; PALMV=np.where((VW[:,[i for i in hb if BN[i].startswith(('wrist','metacarpal'))]].sum(1)>.7)&used&(VN@n0>.5))[0]
PADS={k:v[rng.permutation(len(v))[:60]] for k,v in PADS.items()}; PALMV=PALMV[rng.permutation(len(PALMV))[:140]]; print({k:len(v) for k,v in PADS.items()},len(PALMV))
GL=.0016 # leather
OUT={}
def fit(name,sdf,fd,pn,palm,bend,thumb,trigger=None,free=(.03,.6),roof=None,wpalm=1.,skip=()):
    R0,p0=frame(fd,pn,palm); x0=np.zeros(27); 
    for k in range(4): x0[6+k*4:9+k*4]=np.radians(bend[k] if np.ndim(bend[0]) else bend)
    x0[22:27]=thumb; tipi=PADS[(2,3)]
    allv=np.concatenate([sub,*PADS.values(),PALMV]); cut=np.cumsum([len(sub)]+[len(v) for v in PADS.values()]); keys=list(PADS)
    W=np.r_[np.full(3,.35/free[0]*.03),np.full(3,.35/free[1]*.6),np.tile([.22,.22,.22,.9],4),.5,.5,.5,.3,.3]
    lo=np.r_[np.full(3,-.05),np.full(3,-.9),np.tile([-.3,0,0,-.3],4),-1.1,-1.1,-1.1,-.6,-.4]; hi=np.r_[np.full(3,.05),np.full(3,.9),np.tile([1.65,1.95,1.3,.3],4),1.1,1.1,1.1,1.2,1.3]
    def err(x,full=False,pw=60.):
        RR,PP=tm(x,R0,p0); p=skin(RR,PP,allv); d=sdf(p)-GL; e=[np.maximum(0,-d)*pw*(20/np.sqrt(len(d)))*3]; con={}
        for k,a,b in zip(keys,cut[:-1],cut[1:]):
            q,j=k
            if trigger is not None and q==2 or q in skip or (q==1 and j==1): continue
            dd=d[a:b]; m=np.sort(dd)[:8].mean(); con[k]=m; e.append([np.clip(m,-.004,.03)*{1:14,2:40,3:62}[j]])
        m=np.sort(d[cut[-1]:])[:30].mean(); con['palm']=m; e.append([np.clip(m,-.004,.03)*70*wpalm])
        if trigger is not None: a=cut[keys.index((2,3))]; t=p[a:a+len(tipi)].mean(0); e.append((t-trigger)*np.array([60,110,110])*(1 if pw>20 else 2)); con['trig']=np.linalg.norm(t-trigger)
        if roof is not None: e.append(np.maximum(0,p[:len(sub),1]-roof)*40/np.sqrt(len(sub))*8); w_=BI['wrist'+s_]; el=PP[w_]+RR[w_]@(-f0)*.26; e.append([max(0,el[1]+.045)*14,max(0,-el[0]+.05)*8])
        e.append((x-x0)*W*.16); 
        # neighbours bend alike
        for c in range(3): e.append(np.diff(x[[10+c,14+c,18+c]])*.05)
        if full: return d,con,RR,PP
        return np.concatenate([np.ravel(v) for v in e])
    best=None
    for t in range(4):
        x=np.clip(x0+(rng.normal(0,.12,27)*np.r_[np.full(3,.05),np.full(21+3,1)] if t else 0),lo+1e-6,hi-1e-6)
        for pw in((4.,15.,60.,140.) if trigger is not None else (15.,60.,140.)): r=least_squares(lambda y:err(y,pw=pw),x,bounds=(lo,hi),max_nfev=30,diff_step=1e-4); x=r.x
        if best is None or r.cost<best[0]: best=(r.cost,x)
    x=best[1].copy()
    # hand settled: now each finger closes on its own until it lies on the surface
    for q in(3,4,5,2,1):
        if q==2 and trigger is not None or q in skip: continue
        ii=np.arange(6+(q-2)*4,10+(q-2)*4) if q>1 else np.arange(22,27); vs=np.where((VW[:,[bone(q,j) for j in(1,2,3)]].sum(1)>.3)&used)[0]; pp=[(j,PADS[(q,j)]) for j in(1,2,3)]; nb=[]
        for q2 in(2,3,4,5):
            if abs(q2-q)==1 and q>1: nb.append(q2)
        RR,PP=tm(x,R0,p0); other=[skin(RR,PP,np.where((VW[:,[bone(k,j) for j in(2,3)]].sum(1)>.6)&used)[0]) for k in nb]; trees=[cKDTree(o) for o in other]; mine=np.where((VW[:,[bone(q,j) for j in(2,3)]].sum(1)>.6)&used)[0]
        def e1(y):
            z=x.copy(); z[ii]=y; RR,PP=tm(z,R0,p0); d=sdf(skin(RR,PP,vs))-GL; o=[np.maximum(0,-d)*260]; 
            for j,v in pp:
                if q==1 and j==1: continue
                m=np.sort(sdf(skin(RR,PP,v))-GL)[:6].mean(); o.append([np.clip(m,-.004,.05)*{1:25,2:80,3:110}[j]])
            if roof is not None: o.append(np.maximum(0,skin(RR,PP,vs)[:,1]-roof)*40)
            if q>1:   # keep clear of the neighbour
                P_=skin(RR,PP,mine[::6]); 
                for t_ in trees: dd,_=t_.query(P_); o.append(np.maximum(0,.0045-dd)*30)
            o.append((y-(x[ii] if q==1 else y*0+[y[0],y[1],y[1]*.62,0]))*([.12]*5 if q==1 else [0,0,.25,.5])); return np.concatenate([np.ravel(k) for k in o])
        b=None; starts=[x[ii]]+([np.r_[np.radians([a,c_,c_*.62]),0] for a in(5,35,65) for c_ in(25,60,95)] if q>1 else [])
        for y0 in starts:
            r=least_squares(e1,np.clip(y0,lo[ii]+1e-6,hi[ii]-1e-6),bounds=(lo[ii],hi[ii]),max_nfev=25,diff_step=1e-4)
            if b is None or r.cost<b[0]: b=(r.cost,r.x)
        x[ii]=b[1]
    d,con,RR,PP=err(x,True); print(f'{name:12s} deepest {max(0,-d.min())*1000:.1f} mm, buried points {100*(d<-.001).mean():.1f}%, gaps mm',{(k if isinstance(k,str) else f'{k[0]}{k[1]}'):round(float(v)*1000,1) for k,v in con.items()},'shift',(x[:3]*1000).round(),'turn',np.degrees(x[3:6]).round(),flush=True)
    OUT[name]=dict(x=x,R0=R0,p0=p0); return x
B1=([-.10,-.15,-.13],[.10,.12,.10])

z=np.load('guns/grips.npz',allow_pickle=True); OUT={}
for k in z.files: n,a=k.rsplit('__',1); OUT.setdefault(n,{})[a]=z[k]
z=np.load('guns/grips_colt.npz',allow_pickle=True)
for k in z.files: n,a=k.rsplit('__',1); OUT.setdefault(n,{})[a]=z[k]
print('fits kept',list(OUT))
# pose the low hand and write it out
L=np.load('guns/hand_low.npz'); us=np.where(used&(VW[:,hb+arm].sum(1)>.5))[0]; dd,nn=cKDTree(V[us]).query(L['rest'],k=4); print('low hand to anatomy mm',dd[:,0].max()*1000); wk=1/np.maximum(dd,1e-4)**2; wk/=wk.sum(1,keepdims=True); bs=hb+arm; WW=np.einsum('nk,nkb->nb',wk,VW[us][nn][:,:,bs]); WW/=WW.sum(1,keepdims=True); co,rest=L['co'],L['rest']; vi=L['vi']; nl=L['n']
# the pose the low hand was modelled in, by fitting each bone's movement
TO={}
for k,b in enumerate(bs):
    m=WW[:,k]>.92 if (WW[:,k]>.92).sum()>8 else WW[:,k]>np.sort(WW[:,k])[-12]
    a,c=rest[m],co[m]; ca,cc=a.mean(0),c.mean(0); U_,_,Vt=np.linalg.svd((a-ca).T@(c-cc)); D_=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U_.T))]); R=Vt.T@D_@U_.T; TO[b]=(R,cc-R@ca)
def pose(RR,PP,flip):
    A3=np.zeros((len(co),3,3)); t3=np.zeros((len(co),3)); w=BI['wrist'+s_]; dW=RR[w]@TO[w][0].T; tW=(PP[w]-RR[w]@HEAD[w])-dW@TO[w][1]
    for k,b in enumerate(bs):
        if b in arm: R,t=dW,tW                       # the forearm goes with the wrist
        else: R=RR[b]@TO[b][0].T; t=(PP[b]-RR[b]@HEAD[b])-R@TO[b][1]
        A3+=WW[:,k][:,None,None]*R; t3+=WW[:,k][:,None]*t
    p=np.einsum('nij,nj->ni',A3,co)+t3; n=np.einsum('nij,nj->ni',A3[vi],nl); n/=np.linalg.norm(n,axis=1,keepdims=True)
    if flip: p=p*[-1,1,1]; n=n*[-1,1,1]
    return p,n
poses={'open':(co,nl)}
for k,v in OUT.items(): RR,PP=tm(v['x'],v['R0'],v['p0']); poses[k]=pose(RR,PP,False)
uv=L['uv']; key=np.c_[vi,np.round(uv*8192),np.round(nl*50)].astype(np.int64); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); b64=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode()
ea,wa=HEAD[BI['lowerarm01.R']],HEAD[BI['wrist.R']]; ta=(rest-ea)@u(wa-ea); print('along the arm',ta.min(),ta.max()); fd_=(ta>.0365).astype(float)
out=dict(f=b64(np.round(fd_[vi[ix]]*255),'u1'),u=b64(np.round(np.clip(uv[ix],0,1)*65535),'<u2'),i=b64(inv.ravel(),'<u2'),k={k:dict(p=b64(np.round(p[vi[ix]]*20000),'<i2'),n=b64(np.round(n[ix]*127),'i1')) for k,(p,n) in poses.items()}); json.dump(out,open('guns/hand.json','w')); print('hand verts',len(ix),'poses',len(poses))
