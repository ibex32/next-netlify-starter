"""Motion: captured human running and falling, retargeted; aiming solved so both hands really hold the rifle."""
import re
from kit import *
from scipy.spatial.transform import Rotation as Ro
def bvh(f):
    t=open(f).read().split(); i=0; J_=[];st=[];ch=[]
    while t[i]!='MOTION':
        if t[i] in('ROOT','JOINT'): J_.append([t[i+1],st[-1] if st else -1,None]); st.append(len(J_)-1); i+=3
        elif t[i]=='End': st.append(-9); i+=3
        elif t[i]=='}': st.pop(); i+=1
        elif t[i]=='OFFSET':
            if st[-1]>=0: J_[st[-1]][2]=np.array(list(map(float,t[i+1:i+4])))
            i+=4
        elif t[i]=='CHANNELS': n=int(t[i+1]); ch+= [(st[-1],c) for c in t[i+2:i+2+n]]; i+=2+n
        else: i+=1
    n=int(t[i+2]); d=np.array(list(map(float,t[i+6:i+6+n*len(ch)]))).reshape(n,len(ch)); N=len(J_); Rg=np.zeros((n,N,3,3)); Pg=np.zeros((n,N,3))
    for j,(nm,p,o) in enumerate(J_):
        c=[(k,a) for k,(q,a) in enumerate(ch) if q==j]; ro=[(k,a[0]) for k,a in c if 'rot' in a]; R=Ro.from_euler(''.join(a for _,a in ro),d[:,[k for k,_ in ro]],degrees=True).as_matrix(); pos=[k for k,a in c if 'pos' in a]
        if p<0: Rg[:,j]=R; Pg[:,j]=d[:,pos]
        else: Rg[:,j]=Rg[:,p]@R; Pg[:,j]=Pg[:,p]+np.einsum('nij,j->ni',Rg[:,p],o)
    return [j[0] for j in J_],Rg,Pg
MAP={'root':'Hips','spine05':'LowerBack','spine04':'LowerBack','spine03':'Spine','spine02':'Spine','spine01':'Spine1','neck01':'Neck','neck02':'Neck1','neck03':'Neck1','head':'Head'}
for s,S in(('.L','Left'),('.R','Right')):
    for a,b in(('clavicle','Shoulder'),('shoulder01','Shoulder'),('upperarm01','Arm'),('upperarm02','Arm'),('lowerarm01','ForeArm'),('lowerarm02','ForeArm'),('wrist','Hand'),('upperleg01','UpLeg'),('upperleg02','UpLeg'),('lowerleg01','Leg'),('lowerleg02','Leg'),('foot','Foot'),('toe1-1','ToeBase')): MAP[a+s]=S+b
u=lambda v:v/np.linalg.norm(v)
def swing(a,b):
    a,b=u(a),u(b); c=np.cross(a,b); d=a@b
    if np.linalg.norm(c)<1e-8: return np.eye(3)
    return Ro.from_rotvec(u(c)*np.arccos(np.clip(d,-1,1))).as_matrix()
LIMB={'upperarm01':('lowerarm01','ForeArm','Arm'),'lowerarm01':('wrist','Hand','ForeArm'),'upperleg01':('lowerleg01','Leg','UpLeg'),'lowerleg01':('foot','Foot','Leg')}
def retarget(f,fr):
    n,R,P=bvh(f); I={k:i for i,k in enumerate(n)}; al={}
    for s,S in(('.L','Left'),('.R','Right')):
        for b,(c,sc,sb) in LIMB.items(): A_=swing(HEAD[BI[c+s]]-HEAD[BI[b+s]],P[0,I[S+sc]]-P[0,I[S+sb]]); al[b+s]=A_; al[b[:-1]+'2'+s]=A_
        al['wrist'+s]=al['lowerarm01'+s]
    sc=(HEAD[BI['root']][1]-V[:13380,1].min())/(P[0,I['Hips']][1]-P[0][:,1].min()); out=[]
    for t in fr:
        g={}
        for b,m in MAP.items(): g[b]=R[t,I[m]]@R[0,I[m]].T@al.get(b,np.eye(3))
        out.append((g,P[t,I['Hips']]*sc))
    return out,P*sc,I
def fk(g,root):
    RR=np.zeros((B,3,3)); PP=np.zeros((B,3))
    for i,n in enumerate(BN):
        p=PAR[i]; RR[i]=g[n] if n in g else (RR[p] if p>=0 else np.eye(3)); 
        if n in CURL: RR[i]=RR[p]@CURL[n]
        PP[i]=root if p<0 else PP[p]+RR[p]@(HEAD[i]-HEAD[p])
    return RR,PP
# fingers wrapped round something
CURL={}; PALM={}
for s in('.L','.R'):
    w=HEAD[BI['wrist'+s]]; k=HEAD[BI['finger3-1'+s]]; f=u(k-w); pn=np.cross(f,HEAD[BI['finger2-1'+s]]-HEAD[BI['finger5-1'+s]]); th=HEAD[BI['finger1-3'+s]]-k; pn=u(pn); pn=pn if pn[1]<0 else -pn; ax=np.cross(f,pn); PALM[s]=(f,pn)
    for q in range(2,6):
        for j,a in((1,58),(2,72),(3,48)): CURL[f'finger{q}-{j}{s}']=Ro.from_rotvec(u(ax)*np.radians(a*(.72 if q==2 and s=='.R' else 1))).as_matrix()
    CURL['finger1-2'+s]=Ro.from_rotvec(u(ax)*np.radians(28)).as_matrix(); CURL['finger1-3'+s]=Ro.from_rotvec(u(ax)*np.radians(30)).as_matrix()
def basis(f,n): f=u(f); n=u(n-f*(n@f)); return np.stack([f,n,np.cross(f,n)],1)
def reach(g,root,s,grip,fd,pn,pole):
    RR,PP=fk(g,root); f0,n0=PALM[s]; Rw=basis(fd,pn)@basis(f0,n0).T; wr=grip-u(fd)*.078-u(pn)*.034; a,b,c=(HEAD[BI[k+s]] for k in('upperarm01','lowerarm01','wrist')); S=PP[BI['upperarm01'+s]]; L1,L2=np.linalg.norm(b-a),np.linalg.norm(c-b); d=wr-S; D_=np.linalg.norm(d); 
    if D_>L1+L2-.004: wr=S+d/D_*(L1+L2-.004); D_=L1+L2-.004
    d=u(wr-S); x=(L1**2-L2**2+D_**2)/(2*D_); h=np.sqrt(max(L1**2-x**2,0)); po=u(pole-d*(pole@d)); E=S+d*x+po*h; Rp=RR[BI['shoulder01'+s]]; Ra=swing(Rp@(b-a),E-S)@Rp; Rl=swing(Ra@(c-b),wr-E)@Ra
    for k in('upperarm01','upperarm02'): g[k+s]=Ra
    g['lowerarm01'+s]=Rl; m=Rl.T@Rw; rv=Ro.from_matrix(m).as_rotvec(); ax=u(c-b); g['lowerarm02'+s]=Rl@Ro.from_rotvec(ax*(rv@ax)*.6).as_matrix(); g['wrist'+s]=Rw; return wr
gun=lambda d,up=np.array([0,1.,0]):(lambda z:np.stack([np.cross(u(up-z*(up@z)),z),u(up-z*(up@z)),z],1))(u(np.asarray(d,float)))
def hold(g,root,Rg,G0,fore=.36,poleR=(-.7,-1,-.2),poleL=(.6,-1,.1)):
    # one correction pass, so the weapon sits in the palm rather than near it
    reach(g,root,'.R',G0+Rg@[0,-.005,-.02],Rg@[.18,-.42,.88],Rg@[.97,.1,-.1],np.array(poleR)); reach(g,root,'.L',G0+Rg@[0,.012,fore],Rg@[-.62,.16,.76],Rg@[-.12,.98,.1],np.array(poleL))
rx=lambda a:Ro.from_euler('x',a,degrees=True).as_matrix(); ry=lambda a:Ro.from_euler('y',a,degrees=True).as_matrix(); rz=lambda a:Ro.from_euler('z',a,degrees=True).as_matrix()
floor=V[:13380,1].min()-.016; REL=None; CL={}; GF={}
def rig_frame(g,root,Rg=None,G0=None):
    global REL
    RR,PP=fk(g,root); r=BI['wrist.R']
    if Rg is None: Rg=RR[r]@REL[0]; G0=PP[r]+RR[r]@REL[1]
    elif REL is None: REL=(RR[r].T@Rg,RR[r].T@(G0-PP[r]))
    return RR,PP,Rg,G0
def stance(k,kick=0,breath=0):
    """k 0 standing, 1 kneeling on the right knee. Weapon shouldered."""
    yaw=-42; g={}; hip=np.array([0,HEAD[BI['root']][1],HEAD[BI['root']][2]]); y=lerp_(0,-.43,k); root=hip+[0,y,0]
    g['root']=ry(yaw*.55); lean=13+4*k-kick*3
    for i,n in enumerate(('spine05','spine04','spine03','spine02','spine01')): g[n]=ry(yaw*(.55+.09*(i+1)))@rx(lean*(i+1)/5+breath)
    g['neck01']=ry(yaw*.6)@rx(lean+4); g['neck02']=g['neck03']=ry(yaw*.35)@rx(14); g['head']=ry(-6)@rx(13)@rz(-13)
    for s,sg in(('.L',1),('.R',-1)): g['clavicle'+s]=g['shoulder01'+s]=g['spine01']@(ry(-14)if s=='.L' else ry(-6))@rz(5*sg if s=='.R' else 0)
    if k<.5: LL=((-15,14,12),(10,16,-18)); fy=(4,-48)
    else: LL=((-84,86,4),(8,94,-14)); fy=(6,-30)
    for s,(h,kn,fo),yy in(('.L',LL[0],fy[0]),('.R',LL[1],fy[1])):
        H=ry(yy)@rx(h); g['upperleg01'+s]=g['upperleg02'+s]=H@rz(-4 if s=='.L' else 4); KN=ry(yy)@rx(h+kn); g['lowerleg01'+s]=g['lowerleg02'+s]=KN; g['foot'+s]=ry(yy)@rx(0 if s=='.L' or k<.5 else 62); g['toe1-1'+s]=ry(yy)@rx(0 if s=='.L' or k<.5 else 10)
    return shouldered(g,root,kick,k)
from scipy.optimize import least_squares
EYE=[n for n in BN if n.lower().startswith('eye.r')]; EYE=HEAD[BI[EYE[0]]] if EYE else None
def shouldered(g,root,kick,k):
    # the butt goes in the pocket of the shoulder and stays there. The head comes down to the sights, not the rifle up to the head
    g['clavicle.R']=g['clavicle.R']@rz(-9)@ry(10); g['shoulder01.R']=g['clavicle.R']
    RR,PP=fk(g,root); sh=PP[BI['upperarm01.R']]; Rg=gun([0,.03*kick,1]); pocket=sh+np.array([.046,.014,.064-.02*kick]); G0=pocket-Rg@np.array([0,-.045,-.342]); sight=G0+Rg@np.array([0,.103,-.12]); base={n:g[n] for n in('neck01','neck02','neck03','head')}
    def put(x):
        h=dict(g); fwd=RR[BI['spine01']]
        for n,w in(('neck01',.45),('neck02',.7),('neck03',.9),('head',1)): h[n]=ry(x[1]*w)@rx(x[0]*w+(x[3] if n=='head' else 0))@rz(x[2]*w)
        return h
    def err(x):
        h=put(x); R_,P_=fk(h,root); e=P_[BI['head']]+R_[BI['head']]@(EYE-HEAD[BI['head']]); f=R_[BI['head']]@np.array([0,0,1.]); return np.r_[(e-sight)*[14,14,4],(f-[0,-.05,1])*[1,1.4,.5],x*np.array([.004,.004,.006,.006])]
    x=least_squares(err,[20,0,-10,-10],bounds=([-20,-50,-40,-45],[60,50,40,25])).x; h=put(x); R_,P_=fk(h,root); e=P_[BI['head']]+R_[BI['head']]@(EYE-HEAD[BI['head']]); print('stance',k,'eye off sights cm',((e-sight)*100).round(1),'neck',x.round(0)); g.update(h)
    hold(g,root,Rg,G0,.33,(-1,-.45,-.15),(.30,-1,0)); return g,root,Rg,G0
lerp_=lambda a,b,t:a+(b-a)*t
def lowest(RR,PP): return min((RR[BI['foot'+s]]@(np.array([HEAD[BI['foot'+s]][0],floor,z])-HEAD[BI['foot'+s]])+PP[BI['foot'+s]])[1] for s in('.L','.R') for z in(-.03,.16))
frames=[]; 
def add(name,fr): CL[name]=(len(frames),len(fr)); frames.extend(fr)
def ground(f):  # stand the lower foot on y=0
    RR,PP,Rg,G0=f; o=np.array([0,-lowest(RR,PP),0]); return RR,PP+o,Rg,G0+o
def pose(k,kick,br=0): f=rig_frame(*stance(k,kick,br)); f=ground(f); return f
add('aim',[pose(0,0),pose(0,1),pose(0,0,.8)]); kn=pose(1,0); 
def kfix(f): # kneeling: rest on the right knee and left foot
    RR,PP,Rg,G0=f; kk=(PP[BI['lowerleg01.R']][1]-.07); lf=min((RR[BI['foot.L']]@(np.array([HEAD[BI['foot.L']][0],floor,z])-HEAD[BI['foot.L']])+PP[BI['foot.L']])[1] for z in(-.03,.16)); o=np.array([0,-min(kk,lf),0]); return RR,PP+o,Rg,G0+o
add('kneel',[kfix(rig_frame(*stance(1,0))),kfix(rig_frame(*stance(1,1))),kfix(rig_frame(*stance(1,0,.8)))])
# pinned: folded over the front knee, face down, one arm over the helmet's edge, rifle hugged in
def cower(br=0,side=1):
    g,root,Rg,G0=stance(1); root=root+np.array([0,-.06,-.03])
    for i,n in enumerate(('spine05','spine04','spine03','spine02','spine01')): g[n]=ry(-18*side)@rx(22+10*(i+1)+br)
    g['neck01']=ry(-14*side)@rx(78+br); g['neck02']=g['neck03']=ry(-10*side)@rx(88); g['head']=ry(12*side)@rx(74)@rz(10*side)
    for q in('.L','.R'): g['clavicle'+q]=g['shoulder01'+q]=g['spine01']@rx(8)
    RR,PP=fk(g,root); c=RR[BI['spine01']]; o=PP[BI['spine01']]; Rg=gun([.42,.52,.74]); G0=o+np.array([-.12,-.20,.24]); hold(g,root,Rg,G0,.33,(-1,-.5,-.3),(1,-.5,0)); return g,root,Rg,G0
add('pinned',[kfix(rig_frame(*cower(0))),kfix(rig_frame(*cower(5,.8)))])
# hand to hand: rifle low at the hip, drawn back, then driven forward at arm's length
def lunge(u):
    g,root,Rg,G0=stance(0); lean=[8,2,24][u]; yaw=[-34,-46,-16][u]; hip=root+np.array([0,[-.05,-.06,-.12][u],[0,-.05,.10][u]])
    g['root']=ry(yaw*.6)
    for i,n in enumerate(('spine05','spine04','spine03','spine02','spine01')): g[n]=ry(yaw*(.6+.08*(i+1)))@rx(lean*(i+1)/5)
    g['neck01']=ry(yaw*.5)@rx(lean*.6); g['neck02']=g['neck03']=ry(yaw*.25)@rx(lean*.35); g['head']=rx(4)
    for q in('.L','.R'): g['clavicle'+q]=g['shoulder01'+q]=g['spine01']
    for q,(h,kn,yy) in {'.L':((-24,20,4),(-14,14,8),(-46,44,2))[u],'.R':((14,18,-38),(20,24,-42),(30,8,-30))[u]}.items():
        H=ry(yy)@rx(h); g['upperleg01'+q]=g['upperleg02'+q]=H; g['lowerleg01'+q]=g['lowerleg02'+q]=ry(yy)@rx(h+kn); g['foot'+q]=ry(yy)@rx(0 if q=='.L' else (0,0,26)[u]); g['toe1-1'+q]=ry(yy)
    RR,PP=fk(g,hip); c=PP[BI['spine03']]; Rg=gun([[-.02,.10,1],[-.02,.16,1],[-.01,.10,1]][u]); G0=c+np.array([[-.17,-.02,.10],[-.20,.05,-.10],[-.10,.10,.46]][u]); hold(g,hip,Rg,G0,.33,(-1,-.6,-.6),(.6,-1,0)); return g,hip,Rg,G0
add('stab',[ground(rig_frame(*lunge(u))) for u in(0,1,2)])
# running
def cycle(f,name,n,lean,crouch):
    _,P,I=retarget(f,[1]); L=P[:,I['LeftFoot']]-P[:,I['Hips']]; z=L[:,2]; best=None
    for a in range(8,len(z)-60):
        for T_ in range(66,min(112,len(z)-a-1)): e=np.linalg.norm(P[a]-P[a,I['Hips']]*[1,0,1]-(P[a+T_]-P[a+T_,I['Hips']]*[1,0,1]),axis=1).mean()+np.linalg.norm((P[a+1]-P[a])-(P[a+T_+1]-P[a+T_]),axis=1).mean()*4; best=min(best or (9,),(e,a,T_))
    e,a,T_=best; stride=np.linalg.norm((P[a+T_,I['Hips']]-P[a,I['Hips']])[[0,2]]); hd=P[a+T_,I['Hips']]-P[a,I['Hips']]; ya=np.arctan2(hd[0],hd[2]); Y=Ro.from_euler('y',-ya).as_matrix(); idx=[a+int(round(i*T_/n)) for i in range(n)]; src,_,_=retarget(f,idx); fr=[]
    for i,(g,root) in enumerate(src):
        g={k:Y@v for k,v in g.items()}; h=np.array([0,root[1]-crouch,0]); 
        for j,nm in enumerate(('spine05','spine04','spine03','spine02','spine01','neck01','clavicle.L','clavicle.R','shoulder01.L','shoulder01.R')): g[nm]=rx(lean*min(1,(j+1)/4))@g[nm]
        g['head']=rx(4)@ry(0)@Ro.from_matrix(g['head']).as_matrix()*0+rx(6)@ry(Ro.from_matrix(g['spine01']).as_euler('yxz',True)[0]*.25)
        g['neck02']=g['neck03']=rx(lean*.7)@ry(Ro.from_matrix(g['spine01']).as_euler('yxz',True)[0]*.6); RR,PP=fk(g,h); c=RR[BI['spine01']]; o=PP[BI['spine01']]; Rg=c@gun([.70,.50,.42]); G0=o+c@(np.array([-.17,.335,.20])-HEAD[BI['spine01']]); hold(g,h,Rg,G0,.36,(-1,-.6,-.5),(1,-.8,.0)); fr.append(rig_frame(g,h,Rg,G0))
    lo=min(lowest(f[0],f[1]) for f in fr); fr=[(R,P_-[0,lo,0],Rg,G-[0,lo,0]) for R,P_,Rg,G in fr]; add(name,fr); GF[name]=stride; print(name,'loop error',round(e,4),'frames',T_,'stride m',round(stride,2))
C_=D+'cmu-mocap/data/'; cycle(C_+'035/35_22.bvh','jog',18,16,.0); cycle(C_+'009/09_01.bvh','run',18,12,.0)
def dash(f,name,a,T_,n,lean,swing,look):
    """A real sprint, bent over the rifle. The loop's end is eased onto its start, and the stride is read off the planted foot so nobody skates."""
    _,P,I=retarget(f,[1]); hd=P[a+T_,I['Hips']]-P[a,I['Hips']]; Y=Ro.from_euler('y',-np.arctan2(hd[0],hd[2])).as_matrix(); idx=[a+int(round(i*T_/n)) for i in range(n+1)]; src,_,_=retarget(f,idx); G_=[({k:Y@v for k,v in g.items()},r) for g,r in src]; g0,r0=G_[0]; gn,rn=G_[n]; fix={k:Ro.from_matrix(g0[k]@gn[k].T).as_rotvec() for k in g0}; fr=[]
    for i,(g,root) in enumerate(G_[:n]):
        u=i/n; g={k:Ro.from_rotvec(fix[k]*u).as_matrix()@v for k,v in g.items()}; h=np.array([0,root[1]+(r0[1]-rn[1])*u,0])
        for k in g:
            if k.startswith(('upperleg','lowerleg')): e=Ro.from_matrix(g[k]).as_euler('yxz',True); g[k]=Ro.from_euler('yxz',[e[0]*.5,e[1]*swing,e[2]*.6],degrees=True).as_matrix()
        for j,nm in enumerate(('spine05','spine04','spine03','spine02','spine01','neck01','clavicle.L','clavicle.R','shoulder01.L','shoulder01.R')): g[nm]=rx(lean*min(1,(j+1)/3.5))@g[nm]
        tw=Ro.from_matrix(g['spine01']).as_euler('yxz',True)[0]; g['neck02']=g['neck03']=rx(lean*.75)@ry(tw*.5); g['head']=rx(look)@ry(tw*.2)
        RR,PP=fk(g,h); c=RR[BI['spine01']]; o=PP[BI['spine01']]; Rg=c@gun([.70,.44,.50]); G0=o+c@(np.array([-.17,.325,.20])-HEAD[BI['spine01']]); hold(g,h,Rg,G0,.36,(-1,-.6,-.5),(1,-.8,.0)); fr.append(rig_frame(g,h,Rg,G0))
    lo=min(lowest(f_[0],f_[1]) for f_ in fr); fr=[(R,P_-[0,lo,0],Rg,G-[0,lo,0]) for R,P_,Rg,G in fr]
    ft=np.array([[R[BI['foot'+q]]@(np.array([HEAD[BI['foot'+q]][0],floor,.08])-HEAD[BI['foot'+q]])+P_[BI['foot'+q]] for q in('.L','.R')] for R,P_,_,_ in fr]); v=[]
    for i in range(n):
        for q in(0,1):
            p,z=ft[i,q],ft[(i+1)%n,q]
            if max(p[1],z[1])<.075: v.append(p[2]-z[2])
    GF[name]=float(np.median(v)*n)*(.87 if name=='dash' else 1); add(name,fr); print(name,'stride m',round(GF[name],2),'planted',len(v),'of',2*n,'head height',round(float(np.mean([P_[BI['head']][1] for _,P_,_,_ in fr])),2))
def fall(f,a,b,n,name,turn=0):
    src,P,I=retarget(f,[int(x) for x in np.linspace(a,b,n)]); h0=src[0][1]; hd=Ro.from_matrix(src[0][0]['root']).as_euler('yxz')[0]; Y=Ro.from_euler('y',-hd+turn).as_matrix(); fr=[]
    for g,root in src:
        g={k:Y@v for k,v in g.items()}; r=Y@(root-h0); r[1]=root[1]; r[[0,2]]*=.7; fr.append(rig_frame(g,r))
    out=[]
    for i,(R,P_,Rg,G) in enumerate(fr):
        body=min(P_[BI[k]][1]-q for k,q in(('spine01',.13),('root',.12),('head',.08),('lowerleg01.L',.06),('lowerleg01.R',.06),('wrist.L',.04),('wrist.R',.04))); lo=min(body,lowest(R,P_)); out.append((R,P_-[0,lo,0],Rg,G-[0,lo,0]))
    add(name,out)
def inspect(f):
    n,R,P=bvh(f); I={k:i for i,k in enumerate(n)}; h=P[:,I['Hips'],1]/P[0,I['Hips'],1]; hd=P[:,I['Head'],1]/P[0,I['Head'],1]; return [(t,round(h[t],2),round(hd[t],2)) for t in range(1,len(h),25)]
if __name__=='__main__': print(inspect(C_+'090/90_16.bvh')); print(inspect(C_+'090/90_18.bvh')); print(CL)
