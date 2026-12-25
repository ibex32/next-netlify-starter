"""A pigsty: two low rooms under one slope of slate, each with a walled run, a stone trough and trodden straw. Every wall is laid stone by stone (drystone.py), every slate is its own."""
from forge.structure import *; from forge.assets.drystone import lay,loose,stone; from forge.assets.midden import straws
ROUND=50; nz=lambda *p:noise.noise(V3(p)); TI='timber/weathered'
def life(r,**k): return dict(W=round(float(3.8+1.4*r.random()),2),D=round(float(2.2+.6*r.random()),2),bare=round(float(.6*r.random()),2))
def slating(s,f,U,V,bare,exp=.19,w=.25):
    """f(u,v): a point up the slope. Laid from the eaves up, each half over the one below; bare 0..1 how many have gone"""
    P=np.random.default_rng(s.seed*17+3); up=(f(0,V)-f(0,0)).normalized(); ax=(f(U,0)-f(0,0)).normalized(); n=ax.cross(up); n=n if n.z>0 else -n; gone=lambda a,b:nz(a*.9+s.off,b*1.1,3)>.62-bare*.55
    if not s.full:
        nu=max(2,int(U/.6)); nv=max(2,int(V/.6))
        for i in range(nu):
            for j in range(nv):
                a,b=(i+.5)/nu*U,(j+.5)/nv*V
                if not gone(a,b): s.sheet('roof/slate',lambda p,q:f((i+p)/nu*U,(j+q)/nv*V)+n*.045,1,1,5.6,rnd=.45,uvs=((i/nu*U)/5.6,(j/nv*V)/5.6))
        return
    k=0; v=-.05; w,exp=(w,exp) if s.pc else (w*1.35,exp*1.2)
    while v<V-.05:
        x=-(w/2 if k%2 else 0)-.02
        while x<U:
            q=P.random(8); ww=w*(.8+.4*q[0]); a,b=max(0,x),min(U,x+ww-.006); x+=ww
            if b-a<.06: continue
            if gone((a+b)/2,v+.1): continue
            L=.36; t=.009+.006*q[1]; sl=(q[2]-.5)*.03+(.22*(q[3]-.5) if q[4]>.95 else 0); dv=-.10*q[5] if q[4]>.95 else (q[5]-.5)*.018; A=lambda p,r,h:f(p,0)+up*(v+dv+r+sl*(p-(a+b)/2)*2)+n*(.030+h+.024*(1-r/L)+.004*q[6]); c=.018*q[7]
            pt=[A(a+c,0,0),A(b-.4*c,.004*q[0],0),A(b,L,0),A(a,L,0),A(a+c,0,t),A(b-.4*c,.004*q[0],t),A(b,L,t),A(a,L,t)]; F=[(4,5,6,7),(0,1,5,4)]+([(1,2,6,5),(3,0,4,7),(3,2,1,0)] if s.pc else [(3,2,1,0)]); o=(q[1]*3,q[2]*3); uv=lambda i:(o[0]+(pt[i]-pt[0]).dot(ax)/1.1,o[1]+(pt[i]-pt[0]).dot(up)/1.1-(.02 if i>3 else 0)); rt=(pt[1]-pt[0]).cross(pt[3]-pt[0]).dot(n)>0
            s.add('roof/slate-one',pt,F if rt else [g[::-1] for g in F],[uv(i) for g in(F if rt else [g[::-1] for g in F]) for i in g],.12+.76*q[3],.5*max(0,nz(a*2,v*2,s.off)),.1+.3*q[6])
        v+=exp; k+=1
def door(s,x0,y,w,h,open_=0):
    n=4; O=V3((x0,y,.04)); d=V3((math.cos(open_),-math.sin(open_),0)); o=V3((d.y,-d.x,0)); r=np.random.default_rng(s.seed+int(x0*10+50))
    for i in range(n): q=r.random(3); s.beam(O+d*(w*(i+.5)/n)+V3((0,0,.03*q[0])),O+d*(w*(i+.5)/n)+V3((0,0,h-.05*q[1])),w/n-.007,.028,TI,up=o,ch=.004,segs=2,damp=.6)
    if s.t!='far': [s.beam(O+d*.03+o*.028+V3((0,0,z)),O+d*(w-.03)+o*.028+V3((0,0,z+.01)),.10,.026,TI,up=o,ch=.004,segs=1) for z in(.18,h-.2)]; [s.beam(O-d*.03+o*.046+V3((0,0,z)),O+d*(w*.7)+o*.046+V3((0,0,z)),.035,.007,'iron/rust',up=o,ch=.001,segs=1) for z in(.18,h-.2)]
def trough(s,x,y,turn):
    with s.at((x,y,0),turn):
        L,W,H=.95,.40,.28
        for c,l,w,h in(((0,-W/2+.04,H/2),L,.08,H),((0,W/2-.04,H/2),L,.08,H),((-L/2+.045,0,H/2),.09,W-.155,H),((L/2-.045,0,H/2),.09,W-.155,H),((0,0,.05),L-.17,W-.155,.10)): stone(s,c,V3((1,0,0)),V3((0,1,0)),V3((0,0,1)),l,w,h,'stone/hewn',rnd=.5,damp=.3,rough=.35,skip=()) if s.t!='far' else s.block(c,l,w,h,m='stone/hewn',k=1)
        if s.t!='far': s.sheet('glass/ice' if getattr(s,'game',0) else 'snow/fresh',lambda a,b:V3(((a-.5)*(L-.17),(b-.5)*(W-.15),.215)),2,1,1.2,rnd=.6)
def build(s,W=4.4,D=2.5,bare=.12,yard=1.9):
    x0,y0=-W/2,-D/2; lo,hi=1.32,2.02; T=.42; flat=lambda h:(lambda x:h+.025*nz(x*2+s.off,h,1)); K=dict(T=T,T1=.38,cope=False,ends=(1,1),flush=True,coarse=1.1 if s.pc else 1.75,moss=.35,z0=-.5)
    d1,d2=(.62,1.22),(W-1.5,W-.90)
    with s.at((x0,y0,0)): lay(s,W,flat(lo),holes=[(d1[0],d1[1],-.6,.98),(d2[0],d2[1],-.6,.98)],**K)
    with s.at((x0,-y0,0)): lay(s,W,flat(hi),**K)
    for x in(x0+T/2,-x0-T/2):
        with s.at((x,y0+T/2,0),90): lay(s,D-T,lambda t:lo+(hi-lo)*(t+T/2)/D-.02,faces=(1,) if x<0 else (-1,),**K)
    a,b=V3((x0-.16,y0-.36,lo+.03)),V3((x0-.16,-y0+.30,hi+.115)); U,Vv=W+.32,(b-a).length; up=(b-a)/Vv; f=lambda p,q:a+V3((p,0,-.035*math.sin(p*1.1)-.02*nz(p*1.7,q,s.off)))+up*q
    for i in range(7): p=.16+i*(U-.32)/6; s.beam(f(p,.02)-V3((0,0,.055)),f(p,Vv-.02)-V3((0,0,.055)),.075,.095,TI,up=(1,0,0),segs=2)
    if s.t!='far': [s.beam(f(.02+(U-.04)*i/4,q)-V3((0,0,.012)),f(.02+(U-.04)*(i+1)/4,q)-V3((0,0,.012)),.045,.022,TI,up=(0,0,1),ch=.003,segs=1) for q in np.arange(.06,Vv,.19 if s.pc else .38) for i in range(4)]
    slating(s,f,U,Vv,bare)
    if s.full: P=np.random.default_rng(s.seed+5); [stone(s,(x0+.2+i*W/5.5,-y0+.12,hi+.16),V3((1,.04,0)).normalized(),V3((0,1,0)),V3((0,0,1)),.26+.1*P.random(),.2,.09,'stone/hewn',rnd=P.random()) for i in range(6)]      # stones to keep the top row down
    door(s,x0+d1[0]+.02,y0-.02,.56,.92); door(s,x0+d2[0]+.02,y0-T/2-.01,.56,.92,1.25)
    J=dict(T=.36,T1=.28,coarse=.95 if s.pc else 1.32,moss=.5,ends=(1,1),z0=-.6); top=lambda x:.80+.05*nz(x*1.7+s.off,3,1); y1=y0-yard; L=yard-T/2-.02
    for x in(x0+.18,.05,-x0-.18):
        with s.at((x,y1+.18,0),90): lay(s,L-.17,top,**J)
    g1,g2=(1.05,1.75),(W-1.25,W-.55)
    for p,q in((.36,g1[0]),(g1[1],W/2-.13),(W/2+.23,g2[0]),(g2[1],W-.36)):
        if q-p>.15:
            with s.at((x0+p,y1+.18,0)): lay(s,q-p,top,**J)
    trough(s,x0+1.55,y0-.75,96); trough(s,-x0-1.65,y0-.62,4); loose(s,7,-x0+.35,y1+.1,.4,.5,.26)
    if s.full:
        z=lambda x,y:.0; [straws(s,z,1,1,70 if s.pc else 22+k,at=lambda q,c=c:(c+(q[0]-.5)*1.5,y0-.25-1.3*q[1])) for k,c in enumerate((x0+1.1,-x0-1.1))]
