"""What a wheelwright, a cooper and a smith make, for any recipe to borrow: bent and turned pieces, wheels with real joints, barrels, sacks, crates, bales.
tube() sweeps a section along a path, turned() is a lathe, wheel() is a dished cartwheel with a nave, spokes, felloes and an iron tyre."""
from forge.bench import *
SIZE={'iron/forged':.5,'iron/steel':.6,'rope/hemp':1.,'cloth/sail':1.2,'cloth/tilt':2.4,'cloth/waxed':2.4,'cloth/hessian':1.2,'cloth/sack':.6,'cloth/wool':.4,'timber/brown':1.8,'timber/weathered':2.,'timber/silver':2.}
circle=lambda r,k,t=0:[(r*math.cos(2*math.pi*(i+t)/k),r*math.sin(2*math.pi*(i+t)/k)) for i in range(k)]
def box(w,h,c=0): X,Y=w/2,h/2; return [(-X+c,-Y),(X-c,-Y),(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c)] if c else [(-X,-Y),(X,-Y),(X,Y),(-X,Y)]
@part('swept-rings','skin over rings','Skin over rings','a skin drawn over a row of rings, for any bent or swelling length',[],['shape'])
def sweep(s,m,R,ends=True,loop=False,moss=0,damp=0,rnd=None):
    """skins a row of rings, each going round anticlockwise as seen looking back along the path. The grain runs along it"""
    k=len(R[0]); C=[sum(r,V3())/k for r in R]; at=[0.]; [at.append(at[-1]+(b-a).length) for a,b in zip(C,C[1:])]; per=[0.]; W=max(range(len(R)),key=lambda i:(R[i][0]-R[i][k//2]).length); [per.append(per[-1]+(R[W][(q+1)%k]-R[W][q]).length) for q in range(k)]
    v0,v1,sz,o=s.strip(m); z=SIZE.get(m,sz)
    side=(lambda p:v0+(v1-v0)*abs((p*2/max(per[-1]/2,.02))%2-1)) if m in PLANKS else (lambda p:o+p/(.12 if m=='rope/hemp' else z)); V=[];F=[];U=[]
    for i in range(len(R)-1):
        for q in range(k): e=(q+1)%k; b=len(V); V+=[R[i][q],R[i][e],R[i+1][e],R[i+1][q]]; F.append((b,b+1,b+2,b+3)); A,B=o+at[i]/z,o+at[i+1]/z; U+=[(A,side(per[q])),(A,side(per[q+1])),(B,side(per[q+1])),(B,side(per[q]))]
    if ends and not loop:
        for r,fl in((R[0],1),(R[-1],0)): b=len(V); V+=r; f=tuple(b+i for i in range(k)); F.append(f[::-1] if fl else f); U+=[(o+.02*math.cos(i),v0+(v1-v0)*(.5+.4*math.sin(i*6.28/k))) for i in range(k)]
    s.add(m,V,F,U,rnd,moss=moss,damp=damp)
@part('bent-length','bent length of any section','Bent length','a length of any cross section bent along a path: a hoop, a shaft, a felloe, a rope',['hoop', 'rim', 'rail'],['timber', 'iron', 'rope'])
def tube(s,m,P,sec,up=(0,0,1),loop=False,scale=None,**k):
    """a section [(across, up)...] carried along the points P. scale(t) can taper it"""
    P=[V3(p) for p in P]; n=len(P); R=[]
    for i,p in enumerate(P):
        d=(P[(i+1)%(n-1)]-P[(i-1)%(n-1)]) if loop else P[min(i+1,n-1)]-P[max(i-1,0)]; d.normalize(); x=V3(up).cross(d); x=x if x.length>1e-4 else d.orthogonal(); x.normalize(); y=d.cross(x); f=scale(i/(n-1)) if scale else 1; R.append([p+x*a*f+y*b*f for a,b in sec])
    sweep(s,m,R,loop=loop,**k)
@part('turned','turned or coopered piece','Turned or coopered piece','a round piece off a lathe, or built of staves',['lathe', 'staves'],['timber', 'iron'])
def turned(s,m,c,A,prof,k,staves=False,ends=True,damp=0,moss=0):
    """a lathe: prof is [(how far along the axis A, radius)...] from c. staves: every side is its own board"""
    c,A=V3(c),V3(A).normalized(); x=A.orthogonal().normalized(); y=A.cross(x); R=[[c+A*a+(x*math.cos(2*math.pi*i/k)+y*math.sin(2*math.pi*i/k))*r for i in range(k)] for a,r in prof]
    if not staves: return sweep(s,m,R,ends=ends,damp=damp,moss=moss)
    for q in range(k):
        e=(q+1)%k; v0,v1,sz,o=s.strip(m); V=[];F=[];U=[]
        for i in range(len(R)-1): b=len(V); V+=[R[i][q],R[i][e],R[i+1][e],R[i+1][q]]; F.append((b,b+1,b+2,b+3)); a0,a1=o+prof[i][0]/sz,o+prof[i+1][0]/sz; U+=[(a0,v0),(a0,v1),(a1,v1),(a1,v0)]
        s.add(m,V,F,U,damp=damp,moss=moss)
@part('wheel-spoked','spoked cartwheel','Spoked cartwheel','a dished cartwheel with a nave, spokes, felloes and an iron tyre, some spokes gone if asked',['cartwheel', 'waggon wheel', 'barrow wheel'],['wheel', 'cart', 'timber'])
def wheel(s,c,R,out,n=10,wood='timber/weathered',iron='iron/forged',width=.075,dish=.10,start=0.,damp=.5,gone=()):
    """c: the middle of the nave. out: which way the axle points. n spokes, two to a felloe. gone: spokes that have broken away"""
    c,A=V3(c),V3(out).normalized(); B=V3((0,0,1)).cross(A); B=B.normalized() if B.length>1e-3 else V3((0,1,0)); C=A.cross(B); at=lambda a,r,x=0:c+A*x+(B*math.cos(a)+C*math.sin(a))*r
    d=.085; h=R*.19; rim=R*dish; q=s.p.random(n); fine=dict(master=6,pc=5,headset=3).get(s.t,2); nf=n//2; low=lambda a:damp*(1. if math.sin(a)<-.3 else .6)      # the rim sits further out than the nave: the dish that keeps a wheel from folding
    for j in range(nf):
        a0,a1=start+2*math.pi*(j-.25)/nf,start+2*math.pi*(j+.75)/nf; g=.004 if s.pc else 0; tube(s,wood,[at(a0+g+(a1-a0-2*g)*i/fine,R-d/2,rim) for i in range(fine+1)],box(d,width,.014) if s.pc else box(d,width),up=A,ends=s.pc,damp=low((a0+a1)/2))
    k=nf*fine; tube(s,iron,[at(start+2*math.pi*(i-.5*0)/k,R+.005,rim) for i in range(k+1)],box(.012,width*.94) if s.full else box(.014,width),up=A,loop=True,damp=.25)
    for i in range(n):
        a=start+2*math.pi*(i+.0)/n+.03*(q[i]-.5); 
        if i in gone: b=at(a,h*.9+(R*.18*q[i]),rim*.25)
        else: b=at(a,R-d*.95,rim)
        sec=box(.036,.058,.010) if s.pc else box(.036,.055); tube(s,wood,[at(a,h*.75,.0),at(a,h*.75,0).lerp(b,.5),b] if s.pc else [at(a,h*.75,0),b],sec,up=A,ends=False,scale=lambda t:1.12-.28*t)
    L=.17; kk=14 if s.pc else 8 if s.full else 7
    turned(s,wood,c,A,[(-L,h*.74),(-L*.55,h*.98),(-.02,h*1.12),(L*.45,h*.98),(L*1.05,h*.66)] if s.full or s.t=='hit' else [(-L,h*.8),(L,h*.8)],kk,damp=.2)
    if s.full:
        for x,r in((-L*.92,.82),(-L*.42,1.06),(L*.42,1.04),(L*.98,.74)): turned(s,iron,c,A,[(x-.013,h*r+.004),(x+.013,h*r+.006)],kk,ends=True)
        turned(s,iron,c,A,[(L,h*.34),(L*1.22,h*.30)],8); 
        if s.pc: p=c+A*L*1.16; tube(s,iron,[p-C*h*.62,p+C*h*.66],box(.010,.022),up=A)      # the pin that keeps it on
@part('barrel','barrel','Barrel','a coopered barrel of staves with iron hoops, open or shut',['cask', 'tub'],['timber', 'store'])
def barrel(s,c,H=.62,r=.21,A=(0,0,1),damp=.2,open_=False):
    k=16 if s.pc else 9; b=lambda t:r*(.84+.16*math.sin(math.pi*t)); n=6 if s.pc else 3 if s.full else 2; c,A=V3(c),V3(A).normalized(); turned(s,'timber/brown',c,A,[(H*i/n,b(i/n)) for i in range(n+1)],k,staves=s.pc,ends=not s.pc,damp=damp)
    if s.pc:
        turned(s,'timber/brown',c,A,[(H-.03,b(1)*.96),(H-.028,b(1)*.96)],k); turned(s,'timber/brown',c,A,[(.0,b(0)*.99),(.004,b(0)*.99)],k); turned(s,'timber/brown',c,A,[(H,b(1)),(H,b(1)*.93),(H-.03,b(1)*.92)],k,ends=False)
    if s.full: [turned(s,'iron/forged',c,A,[(H*t-.017,b(t-.02)+.005),(H*t+.017,b(t+.02)+.005)],k,ends=False) for t in(.06,.28,.72,.94)]
@part('sack-lying','full sack lying down','Sack lying down','a full sack on its side, ends pulled in',['grain sack'],['cloth', 'store'])
def sack(s,c,L=.6,W=.36,H=.24,turn=0,m='cloth/hessian',slump=.5,seed=0.):
    """a full sack lying down, its ends pulled in and its corners like ears. c is the middle of its underside"""
    nu,nv=(18,10) if s.pc else (10,5) if s.full or s.t=='hit' else (6,3); p=lambda a,e:math.copysign(abs(a)**e,a); a=math.radians(turn); off=V3((s.off+seed*9,seed*5,0))
    def fn(u,v):
        f=2*math.pi*u; t=(v-.5)*math.pi; ce=p(math.cos(t),.55); x,y,z=p(math.cos(f),.55)*ce,p(math.sin(f),.62)*ce,p(math.sin(t),.8); ear=abs(x*y)**2; q=V3((x*L/2*(1+.10*ear),y*W/2*(1+.12*ear),(z*(1-.42*abs(x)**3)*(1-.12*ear)+1)*H/2)); q.z=max(q.z*(1-slump*.18*(1-abs(z))),0) if z<0 else q.z; n=noise.noise_vector(q*5+off)*.030+noise.noise_vector(q*13+off)*.010; q+=V3((n.x,n.y,n.z*.7 if z>-.6 else 0)); return V3(c)+V3((q.x*math.cos(a)-q.y*math.sin(a),q.x*math.sin(a)+q.y*math.cos(a),q.z))
    s.sheet(m,fn,nu,nv,SIZE[m],span=(L+W+H,W+H))
@part('crate','boarded crate','Boarded crate','a nailed crate of boards with corner battens',['box'],['timber', 'store'])
def crate(s,c,L=.6,W=.4,H=.36,turn=0,m='timber/brown'):
    with s.at(c,turn):
        if not s.full: s.beam((-L/2,0,H/2),(L/2,0,H/2),W,H,m,ch=0,segs=1); return
        n=3
        for e in(-1,1):
            for j in range(n): z=H*(j+.5)/n; s.beam((-L/2,e*W/2,z),(L/2,e*W/2,z),H/n-.006,.018,m,up=(0,e,0),ch=.003,segs=1); s.beam((e*L/2,-W/2,z),(e*L/2,W/2,z),H/n-.006,.018,m,up=(e,0,0),ch=.003,segs=1)
            for f in(-1,1): s.beam((e*(L/2-.05),f*(W/2+.016),0),(e*(L/2-.05),f*(W/2+.016),H),.055,.018,m,up=(0,f,0),ch=.003,segs=1)
        for j in range(4): y=-W/2+W*(j+.5)/4; s.beam((-L/2-.008,y,H),(L/2+.008,y,H),W/4-.005,.018,m,ch=.003,segs=1)
@part('bale','roped bale','Roped bale','cloth or fleeces roped into a block',['bundle'],['cloth', 'trade'])
def bale(s,c,L=.7,W=.42,H=.34,turn=0,m='cloth/wool',seed=0.):
    """cloth or fleeces roped into a block, pinched in where the rope goes round"""
    a=math.radians(turn); nu,nv=(28,12) if s.pc else (10,5) if s.full or s.t=='hit' else (4,3); off=V3((s.off+seed*7,3,seed)); p=lambda a,e:math.copysign(abs(a)**e,a); at=lambda q:V3(c)+V3((q.x*math.cos(a)-q.y*math.sin(a),q.x*math.sin(a)+q.y*math.cos(a),q.z)); pin=lambda x:1-.09*sum(math.exp(-((x-t*L)/.035)**2) for t in(-.27,.27))
    def fn(u,v): f=2*math.pi*u; t=(v-.5)*math.pi; ce=p(math.cos(t),.3); x=p(math.cos(f),.35)*ce*L/2; k=pin(x); q=V3((x,p(math.sin(f),.35)*ce*W/2*k,(p(math.sin(t),.35)*k+1)*H/2)); return at(q+noise.noise_vector(q*6+off)*.018)
    s.sheet(m,fn,nu,nv,SIZE[m],span=(L+W+H,W+H))
    if s.pc: [tube(s,'rope/hemp',[at(V3((t*L,p(math.sin(f),.35)*W/2*.95,(p(-math.cos(f),.35)*.95+1)*H/2))) for f in [2*math.pi*i/20 for i in range(21)]],circle(.010,5),up=(1,0,0),loop=True) for t in(-.27,.27)]
@part('rock','loose rock','Loose rock','a loose stone with flats knocked off it',['boulder'],['stone', 'ground'])
def rock(s,c,r,m='stone/hewn',flat=.9,moss=0,damp=.2):
    """a loose stone: a ball with flats knocked off it"""
    nu,nv=(16,9) if s.pc else (8,5); q=s.p.random((10,4)); sd=V3((q[0][0]*50,3,0)); N_=[(V3((g[0]-.5,g[1]-.5,g[2]-.45)).normalized(),.62+.34*g[3]) for g in q]; c=V3(c)
    def fn(a,b): f=2*math.pi*a; g=(b-.5)*math.pi; p=V3((math.cos(f)*math.cos(g),math.sin(f)*math.cos(g),math.sin(g))); k=r*(min([1.12]+[d/max(p.dot(w),.05) for w,d in N_])+.10*noise.noise(p*2.4+sd)); return c+V3((p.x*k*1.2,p.y*k,p.z*k*flat))
    s.sheet(m,fn,nu,nv,1.6,(lambda a,b:moss*max(0,b-.4)*1.6) if moss else None,lambda a,b:damp*(1-b),span=(5.6*r,3*r))
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
