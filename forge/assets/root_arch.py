"""Two old oaks grown into an arch over a path. The path runs through it towards you, down the middle of x = 0. Walk under it: the way is clear up to about `tall` less the thickness of the wood.
kind=crossed: they lean in, twist past each other and carry on up. kind=grafted: they meet and one crown grows from the join. kind=bowed: one tree fell right over, rooted its head on the far side, and new trunks rose from its back.
kind=uneven: an old giant holds up a thin young one. gap: clear width at the ground. cords: how many ropes of wood each trunk is made of. dead=1: one side has lost its crown. beard, leaf and full are as in tree.py"""
from forge.structure import *; from forge.bench.growth import fuse,twigs,bearded,leaves
K=dict(curl=.55,flute=.15,moss=.90)
WANT=dict(master=260000,pc=62000,headset=13000,far=2100,hit=24000)
def curve(C,n):
    """a smooth line through control points (x,y,z,radius)"""
    C=[np.array(c,float) for c in C]; C=[2*C[0]-C[1]]+C+[2*C[-1]-C[-2]]; P=[]
    for i in range(1,len(C)-2):
        for q in range(n): t=q/n; a,b,c,d=C[i-1:i+3]; P.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    P.append(C[-2]); return [(V3(p[:3]),max(.012,float(p[3]))) for p in P]
def knot(P,seed,amp):      # nothing that old is smooth: wander, and swell where limbs were lost
    out=[]
    for i,(p,r) in enumerate(P): t=i/(len(P)-1); w=noise.noise_vector(V3((seed+i*.17,seed*.7,3.)))*amp*min(1,t*4); w.z*=.4; out.append((p+w,r*(1+.20*noise.noise(V3((seed,i*.31,9.))))))
    return out
def rope(P,r,n,turns,seed):
    """a trunk as several ropes of wood wound together: deep grooves between them, each a little different"""
    if n<2: return [P]
    out=[[(p,q*.80) for p,q in P]]; pr=None; X=[]
    for i,(p,q) in enumerate(P):
        d=(P[min(len(P)-1,i+1)][0]-P[max(0,i-1)][0]).normalized(); x=(pr-d*pr.dot(d)) if pr else d.orthogonal(); x.normalize(); pr=x; X.append((x,d.cross(x)))
    for c in range(n):
        a0=c/n*6.283+r.random()*.7; k=.36+.20*r.random(); ph=r.random()*50; e=int(len(P)*(.62+.38*r.random())); w=turns*(.7+.6*r.random()); Q=[]
        for i in range(e):
            t=i/(len(P)-1); a=a0+w*6.283*t+.7*noise.noise(V3((ph,t*5,1))); (p,q),(x,y)=P[i],X[i]; o=.70+.22*noise.noise(V3((ph,t*7,5))); Q.append((p+(x*math.cos(a)+y*math.sin(a))*q*o,q*k*(1 if i<e*.8 else max(.35,(e-i)/(e*.2)))))
        out.append(Q)
    return out
def roots(L,r,c,rad,n,reach,inward):
    """like hands gripping the ground. inward: the side the path is on, where they stay short and low so nobody trips"""
    for i in range(n):
        a=(i+.7*r.random())/n*6.283; d=V3((math.cos(a),math.sin(a),0)); face=max(0,d.x*inward); l=reach*(.55+.75*r.random())*(1-.62*face); r0=rad*(.40+.26*r.random())*(1-.25*face); z0=rad*(1.15+.9*r.random())*(1-.25*face); ph=r.random()*20; P=[]
        for q in range(15):
            t=q/14; o=d*(rad*.55+l*t); sd=V3((-d.y,d.x,0))*(noise.noise(V3((ph,t*2.3,1)))*l*.45*t); z=z0*(1-t)**3.0+.06*math.sin(t*9+ph)*(t>.25)*(1-.8*face)-.17*t+.02; P.append((c+o+sd+V3((0,0,z)),r0*(1-.86*t**.8)))
        L.append(P)
        if r.random()<.75: b,rb=P[6]; a2=a+(.6 if r.random()<.5 else -.6); L.append([(b+V3((math.cos(a2),math.sin(a2),0))*l*.42*t+V3((0,0,-.14*t+.03*math.sin(t*8+ph))),rb*.8*(1-.85*t)) for t in np.linspace(0,1,8)])
def limb(r,a,d,l,r0,r1,up,n,curl,clear):
    P=[(V3(a),r0)]; d=V3(d).normalized(); ph=r.random()*90
    for i in range(1,n+1):
        t=i/n; d=(d+noise.noise_vector(V3((ph+t*3,ph,2.)))*curl+V3((0,0,up*.13))).normalized(); q=P[-1][0]+d*l/n
        if q.z<clear: q.z=clear+.05; d.z=abs(d.z)
        P.append((q,(r0+(r1-r0)*t**.85)*(1+.12*noise.noise(V3((t*7+ph,1,2))))))
    return P
def crown(L,T,r,P,t0,n,l,clear,side=0,depth=0):
    """limbs off a limb, then smaller ones off those"""
    ph=r.random()*6.28
    for i in range(n):
        t=t0+(1-t0)*(i+r.random()*.8)/n; j=min(len(P)-2,int(t*(len(P)-1))); a,ra=P[j]; d=(P[j+1][0]-a).normalized(); s_=Matrix.Rotation(ph+i*2.4+r.random(),3,d)@d.orthogonal().normalized(); ll=l*(.62+.55*r.random())*(1-.38*t); rr=ra*(.44+.22*r.random()); Q=limb(r,a,d*.5+s_*.95+V3((side*.35,0,.30)),ll,rr,max(.006,rr*.22),.6,10 if depth==0 else 7,.32+.12*depth,clear)
        (L if rr>.028 else T).append(Q)
        if depth<2: crown(L,T,r,Q,.30,(4,2)[depth],ll*(.68,.6)[depth],clear,0,depth+1)
def build(s,kind='crossed',gap=2.6,tall=3.6,thick=.42,cords=4,turns=.6,skew=.5,crown_=1.,dead=0,beard=0.,leaf='',full=1.,size=1.):
    seed=int(s.p.integers(1,9999)); r=np.random.default_rng(seed); L=[];T=[]; w=gap/2; A=thick; B=thick*(.42 if kind=='uneven' else .80+.15*r.random()); cords=int(cords); sy=skew*(1 if r.random()<.5 else -1); h=tall+.0; J=lambda a:(r.random()-.5)*2*a; clear=tall*.62; foot=1.55; tops=[]
    def side(sg,R,C,n_c,name):
        P=knot(curve(C,7),seed*.013+sg*7,.30); P=[(p,q*(1+(foot-1)*math.exp(-max(0,p.z)/.40))) for p,q in P]
        for Q in rope(P,r,n_c,turns*sg,seed): L.append(Q)
        roots(L,r,V3((C[1][0],C[1][1],0)),R,9 if R>.3 else 6,2.9*(R/.42)**.6,-sg); return P
    xa,xb=-(w+A*1.15),w+B*1.15; ya,yb=J(.25),J(.25)
    if kind in('crossed','uneven'):
        P=side(-1,A,[(xa+.05,ya,-.45,A*1.05),(xa,ya,0,A),(xa-.12+J(.1),ya+J(.1),h*.36,A*.92),(xa*.80,ya-sy*.25,h*.74,A*.84),(-w*.10,-sy*.34,h*1.03,A*.76),(w*.62,-sy*.55,h*1.30,A*.62),(w*.95+J(.3),-sy*.75,h*1.72,A*.46),(w*.95+J(.5),-sy*.5+J(.4),h*2.2,A*.27)],cords,'a')
        top=1.0 if kind=='crossed' else .78; Q=side(1,B,[(xb-.05,yb,-.45,B*1.05),(xb,yb,0,B),(xb+.12+J(.1),yb+J(.1),h*.36,B*.92),(xb*.80,yb+sy*.25,h*.74,B*.84),(w*.06,sy*.34,h*(1.00+.06*J(1)),B*.76),(-w*.66,sy*.58,h*1.24,B*.60),(-w*1.0+J(.3),sy*.8,h*1.62*top,B*.44),(-w*1.1+J(.5),sy*.5+J(.4),h*2.05*top,B*.25)],cords if kind=='crossed' else 2,'b'); tops=[(P,.62,1),(Q,.62,-1)]
    elif kind=='grafted':
        P=side(-1,A,[(xa+.05,ya,-.45,A*1.05),(xa,ya,0,A),(xa-.15+J(.1),ya,h*.38,A*.90),(xa*.74,ya*.5,h*.80,A*.82),(-w*.16,.02,h*1.10,A*.86),(.05+J(.1),0,h*1.42,A*.80),(J(.35),J(.35),h*1.85,A*.52),(J(.7),J(.6),h*2.35,A*.26)],cords,'a')
        Q=side(1,B,[(xb-.05,yb,-.45,B*1.05),(xb,yb,0,B),(xb+.15+J(.1),yb,h*.38,B*.90),(xb*.74,yb*.5,h*.78,B*.82),(w*.22,.02,h*1.08,B*.84),(.10,.05,h*1.38,B*.62),(w*.45+J(.3),sy*.8,h*1.80,B*.42),(w*.95+J(.4),sy*1.1,h*2.2,B*.22)],cords,'b'); tops=[(P,.66,0),(Q,.68,1)]
    else:      # bowed: over the path and into the ground again
        P=side(-1,A,[(xa+.05,ya,-.45,A*1.05),(xa,ya,0,A),(xa+.02,ya,h*.42,A*.94),(xa*.70,ya*.5,h*.86,A*.88),(0,sy*.2,h*1.06,A*.80),(xb*.72,sy*.35,h*.84,A*.70),(xb*1.02,yb,h*.40,A*.62),(xb,yb,0,A*.62),(xb-.03,yb,-.45,A*.55)],cords,'a'); roots(L,r,V3((xb,yb,0)),A*.62,8,2.2,-1); m=len(P)
        for i,t in enumerate((.40,.56,.70)[:2+int(r.random()<.6)]): j=int(t*(m-1)); a,ra=P[j]; Q=limb(r,a-V3((0,0,ra*.3)),(J(.35)+(t-.5)*.9,J(.35),1),h*(.95+.45*r.random()),ra*(.62-.10*i),ra*.16,.5,14,.16,clear); L.append(Q); tops.append((Q,.34,[-1,0,1][i]))
    for i,(P,t0,sd) in enumerate(tops):
        if dead and i==len(tops)-1:      # snapped off: a few bare stubs, no fine wood
            m=int(len(P)*(t0+.12)); cut=P[m][0].copy()
            for q,X in enumerate(L):
                if X[0][0]==P[0][0] or(kind!='bowed' and (X[0][0]-P[0][0]).length<P[0][1]*1.3 and len(X)>16):
                    k=[(p,rr) for p,rr in X[:m+1]]; e=k[-1]; k.append((e[0]+(e[0]-k[-2][0])*(.6+.9*r.random())+V3((J(.05),J(.05),0)),max(.012,e[1]*.25))); L[q]=k
            for q in range(2): b,rb=P[int(m*(.80+.12*q))]; L.append(limb(r,b,(J(1),J(1),.5),.35+.5*r.random(),rb*.34,rb*.12,.2,5,.2,clear))
            continue
        crown(L,T,r,P,t0,5 if kind!='bowed' else 3,tall*1.12*crown_,clear,sd)
    # a few thin aerial roots coming down the inside of the legs and gripping them
    for sg,(x,R) in((-1,(xa,A)),(1,(xb,B))):
        for q in range(2 if R>.3 else 1): a=J(1.2); y=J(.5)*R; L.append(curve([(x-sg*R*.2,y,h*(.62+.1*J(1)),R*.16),(x-sg*R*.95,y+J(.12),h*.40,R*.13),(x-sg*R*1.05,y+J(.15),h*.18,R*.12),(x-sg*R*1.25,y+J(.2),.05,R*.13),(x-sg*R*1.5,y+J(.3),-.2,R*.08)],4))
    k=dict(K); k['r']=thick; k['moss']=K['moss']*(.75+.4*r.random())
    fuse(s,L,k,seed,.030,WANT); E=[P for P in L if P[-1][0].z>clear+.4 and P[0][0].z>clear*.8]
    if s.t in('master','pc','headset'): twigs(s,[P for P in L if P in E],T,k,'oak',seed,leaf,full,low=clear,per=5,fine=2)
    elif leaf and s.t=='far': leaves(s,E+T,seed,'leaf/'+leaf,full)
    if beard: bearded(s,[P for P in L if P[0][0].z>clear*.8] ,k,seed,beard,floor=1.75); 
    if beard and s.t!='hit':      # and under the arch itself, where the wet gathers
        from forge.bench.growth import curtain
        q=np.random.default_rng(seed+51)
        for P in L[:cords+1]:
            u=[p for p in P if p[0].z>tall*.72 and abs(p[0].x)<w*1.1]
            if len(u)>3: curtain(s,u,q,beard*.6,floor=1.75,long=.8)
    if size!=1: s.warp(lambda p:p*size)
def life(r,**fixed):
    """what kind, how big, what it is made of, what has happened to it since"""
    k=str(r.choice(['crossed','grafted','bowed','uneven'])); L=dict(kind=k,gap=round(float(r.uniform(2.0,3.8)),2),tall=round(float(r.uniform(3.1,4.5)),2),thick=round(float(r.uniform(.34,.56)),2),cords=int(r.integers(2,6)),turns=round(float(r.uniform(.2,1.1)),2),skew=round(float(r.uniform(.2,.9)),2),crown_=round(float(r.uniform(.8,1.3)),2),dead=int(r.random()<.3),beard=round(float(r.choice([0,0,.6,1.])),1),leaf=str(r.choice(['','','','oak-brown']))); L.update(fixed); L['tall']=max(L['tall'],round(L['gap']*.55+1.9,2)); return L
