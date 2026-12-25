"""A midden: dung and wet straw thrown up a forkful at a time beside a yard, one side steep where it is cut away for the fields. Straw sticks out everywhere. fork=1 leaves a fork standing in it."""
from forge.structure import *
ROUND=60; nz=lambda *p:noise.noise(V3(p)); pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q); FL=True; DU,SR,RO='mud/peat','straw/loose','straw/rotten'
def life(r,**k): return dict(W=u(r,2.6,4.2),D=u(r,2.,3.2),H=u(r,.7,1.3),fresh=u(r,.2,.7),fork=int(r.random()<.4))
def mound(s,W,D,H):
    o=s.off
    def z(x,y):
        a,b=x/(W/2),y/(D/2); k=1+.16*nz(a*1.4+o,b*1.4,1); r=(abs(a*k)**2.6+abs(b*k)**2.6)**(1/2.6); steep=max(.0,min(1.,(1.02-r)/(.46-.24*max(0,min(1,a*1.4))))); return H*(steep*steep*(3-2*steep))**.8*(1+.20*nz(x*1.5+o,y*1.5,4))+.05*nz(x*5+o,y*5,2)*steep-.05
    return z
def forkful(s,z,x,y,R,m,q,damp):
    """one lump as it left the fork: flat, ragged, folded over whatever it landed on"""
    n,k=(16,3) if s.pc else (9,2); sd=q[0]*50; e=.05; nx=V3((-(z(x+e,y)-z(x-e,y))/(2*e),-(z(x,y+e)-z(x,y-e))/(2*e),1)).normalized(); X=nx.cross(V3((math.cos(sd),math.sin(sd),.01))).normalized(); Y=nx.cross(X); c=V3((x,y,z(x,y))); t=.03+.075*q[1]
    def fn(a,b):
        f=a*6.28318; r=R*b*(1+.30*nz(math.cos(f)*1.7+sd,math.sin(f)*1.7,b)+.16*nz(math.cos(f)*5+sd,math.sin(f)*5,3)); p=c+X*(r*math.cos(f)*1.25)+Y*(r*math.sin(f)*.85); g=z(p.x,p.y); p.z=.35*p.z+.65*g if abs(g-p.z)<.4 else p.z; return p+nx*(t*(1-b**2.5)-.022*b+.022*nz(p.x*13+sd,p.y*13,5)*(1-.4*b))
    s.sheet(m,fn,n,k,1.6 if m==DU else 1.2,None,lambda a,b:damp+.25*b,span=(R*5.5,R),rnd=.15+.7*q[2],uvs=(q[3]*3,q[4]*3),flip=FL)
def straws(s,z,W,D,n,at=None):
    """loose stalks, flattened and bent once"""
    P=np.random.default_rng(s.seed*13+n)
    for i in range(n):
        q=P.random(8); x,y=((q[0]-.5)*W*1.05,(q[1]-.5)*D*1.05) if at is None else at(q); h=z(x,y); L=.10+.26*q[2]**1.5; a=q[3]*6.283; up=(q[4]-.15)*.55; d=V3((math.cos(a),math.sin(a),up)).normalized(); w=d.cross(V3((0,0,1))).normalized()*(.0035+.003*q[5])*(1 if s.pc else 1.7); c=V3((x,y,h+.05+.03*q[6])); m=c+d*L*.55; e=m+(d+V3((0,0,-.5*q[7]))).normalized()*L*.45
        V=[c-w,c+w,m+w,m-w,e+w*.6,e-w*.6]; F=[(0,1,2,3),(3,2,4,5)]; o=q[5]; U=[(o,o),(o+.01,o),(o+.01,o+L/2),(o,o+L/2),(o,o+L/2),(o+.01,o+L/2),(o+.01,o+L),(o,o+L)]; s.add(SR,V+V,F+[tuple(6+i for i in f[::-1]) for f in F],U+U[3::-1]+U[:3:-1],rnd=.1+.6*q[6],damp=.25+.6*(q[4]<.6))
def heap(s,W,D,H,fresh,n=None):
    z=mound(s,W,D,H); nx,ny=(44,34) if s.pc else (20,15) if s.full else (26,20) if s.t=='hit' else (9,7)
    s.sheet(RO,lambda a,b:(lambda x,y:V3((x,y,z(x,y)+(.045 if s.t=='hit' and z(x,y)>.05 else .02 if s.t=='far' else 0))))((a-.5)*W*1.12,(b-.5)*D*1.12),nx,ny,1.2,None,lambda a,b:.5,rnd=.35)
    if not s.full: return z
    P=np.random.default_rng(s.seed*101+7); n=n or int((46 if s.pc else 30)*W*D*.62)
    for i in range(n):
        q=P.random(9); x,y=(q[5]-.5)*W*.98,(q[6]-.5)*D*.98
        if z(x,y)<.03: continue
        st=False; forkful(s,z,x,y,(.07+.05*q[8]) if st else .09+.15*q[8],SR if st else DU if q[7]>.72 else RO,q,(.45 if st else .25)+.45*q[0])
    straws(s,z,W,D,int(420*W*D*.62*(.5+fresh)) if s.pc else int(110*W*D*.62*(.5+fresh))); return z
def fork(s,p,lean=(.32,.2)):
    p=V3(p); d=V3((lean[0],lean[1],1)).normalized(); x=d.cross(V3((0,1,0))).normalized(); y=d.cross(x); a=p+d*.22; s.beam(a,p+d*1.45,.034,.034,'timber/oak-worn',ch=.012,segs=3)
    if s.t=='far': return
    s.beam(p+d*.16,p+d*.36,.042,.042,'iron/rust',ch=.012,segs=1); s.beam(a-d*.05-x*.10,a-d*.05+x*.10,.014,.014,'iron/rust',ch=.003,segs=1)
    for k in(-1,-.33,.33,1): s.beam(a-d*.05+x*.10*k,a-d*.24+x*.105*k+y*.03,.009,.009,'iron/rust',ch=.002,segs=1); s.beam(a-d*.24+x*.105*k+y*.03,a-d*.40+x*.10*k+y*.0,.008,.008,'iron/rust',ch=.002,segs=1)
def build(s,W=3.6,D=2.7,H=1.1,fresh=.45,fork=0):
    z=heap(s,W,D,H,fresh)
    if fork: globals()['fork'](s,(.35,-.2,z(.35,-.2)-.02))
