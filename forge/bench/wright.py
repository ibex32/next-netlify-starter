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
@part('trunk-post','standing trunk','Standing trunk','a whole trunk set upright in the ground: round, bowed and knotty, with its bark on or off, and a point hewn with an axe if asked',['pile','stake','palisade trunk','round post'],['timber','wall'])
def trunk(s,a,b,R,m='timber/oak-dark',point=0.,cut='timber/oak',bow=.03,taper=.86,knots=.5,damp=.5,moss=0.,k=12,snap=False,eat=None):
    """from a, in the ground, to b, its tip. point: how much of the top was hewn to a point, in metres. snap: broken off instead. cut: what the axe laid bare. moss: how much on the side facing -y, less elsewhere. eat: the height water has gnawed it thin at"""
    a,b=V3(a),V3(b); r=s.own(); L=(b-a).length; d=(b-a).normalized(); x=V3((1,0,0)) if abs(d.x)<.9 else V3((0,1,0)); x=(x-d*x.dot(d)).normalized(); y=d.cross(x); n=k if s.pc else 8 if s.full else 4; sd=float(r.random()*60); ph=r.random()*6.28; g=max(.12,L-point) if point else L; hs=[g*i/(7 if s.pc else 2 if s.full else 1) for i in range((7 if s.pc else 2 if s.full else 1)+1)]
    if eat is not None and s.full: hs=sorted(set(hs)|{h for h in(eat-a.z-.28,eat-a.z-.10,eat-a.z,eat-a.z+.12,eat-a.z+.3) if 0<h<g-.05}); gone=lambda h:1-.16*math.exp(-((h-eat+a.z)/.16)**2)
    else: gone=lambda h:1.
    K=[(r.random()*.8+.1,r.random()*6.28,(.05+.10*r.random())*knots) for _ in range(3)]; ax=lambda h:(x*math.cos(ph)+y*math.sin(ph))*bow*math.sin(3.14*min(1,h/L)); lump=lambda h,f:1+(.05*nz(math.cos(f)*1.3+sd,math.sin(f)*1.3,h*.7)+.03*nz(math.cos(f)*3+sd,math.sin(f)*3,h*2.2)+sum(q*math.exp(-((h/L-t)/.035)**2-((f-w+3.14)%6.28-3.14)**2*2) for t,w,q in K) if s.pc else 0)
    ring=lambda h,q=lambda f:1.:[a+d*h+ax(h)+(x*math.cos(f)+y*math.sin(f))*R*(1+(taper-1)*h/L)*lump(h,f)*gone(h)*q(f) for f in[6.2832*i/n for i in range(n)]]; mo=lambda P:[max(0,min(1,moss*(.30+.9*max(0,-(p-a-d*(p-a).dot(d)).normalized().y))*(1.15*math.exp(-max(0,(p-a).dot(d)-.5)/(.5*L))-.12))) for p in P]
    def lay(m_,Q,ends):
        z=SIZE.get(m_,s.strip(m_)[2]); o=r.random(2); V=[p for q in Q for p in q+[q[0]]]; F=[];U=[]; per=6.2832*R; at=[0.]; [at.append(at[-1]+(sum(q,V3())/n-sum(p,V3())/n).length) for p,q in zip(Q,Q[1:])]; w=n+1; turned_=not m_.startswith('bark')      # planed wood runs along the picture, bark runs up it
        for i in range(len(Q)-1):
            for j in range(n): F.append((i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j)); U+=[((o[1]+at[i_]/z,o[0]+per*j_/n/z) if turned_ else (o[0]+per*j_/n/z,o[1]+at[i_]/z)) for i_,j_ in((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
        s.add(m_,V,F,U,moss=mo(V),damp=[damp*max(.15,1-(p-a).dot(d)/L*1.1) for p in V]); top=Q[-1]
        if ends: s.add(cut,top,[tuple(range(n))],[((p-top[0]).dot(x)/.6+.3,(p-top[0]).dot(y)/.6+.3) for p in top],damp=.3)
    lay(m,[ring(h) for h in hs],not point and not snap)
    if s.pc or (s.full and a.z>-.2): q=ring(0); s.add(cut,q[::-1],[tuple(range(n))],[((p-a).dot(x)/.6+.3,(p-a).dot(y)/.6+.3) for p in q[::-1]],damp=.3)      # its other end, when that is out of the ground
    if point and not snap:      # three or four flats struck off with an axe, meeting a little off the middle
        c=(4 if r.random()<.6 else 3) if n==12 else 4; w=6.2832*int(r.random()*n)/n; e=(x*(r.random()-.5)+y*(r.random()-.5))*R*.5; T=.08+.30*r.random()**2; top=ring(g); mid=sum(top,V3())/n; tip=b+ax(L)+e; flat=lambda f:math.cos(math.pi/c)/max(.5,math.cos((f-w+1e-4)%(2*math.pi/c)-math.pi/c)); Q=[top]
        for t in ((.03,.35,.70,1.) if s.pc else (.5,1.) if s.full else (1.,)): kf=min(1,t*3.2); Q.append([mid.lerp(tip,t)+(p-mid)*(1-(1-T)*t)*(1+(flat(6.2832*i/n)-1)*kf*.9) for i,p in enumerate(top)])
        lay(cut,Q,True)
    if snap:
        top=ring(g); mid=sum(top,V3())/n; Q=[top,[mid+(p-mid)*.80+d*((.08+.42*r.random()**2) if s.full else .15) for p in top]]; lay(cut,Q,True)
@part('crock-broken','broken pot','Broken crock','a thrown pot with a bite gone out of its side, standing or lying, and the sherds that came off it',['sherds','broken jar','potsherd'],['clay','yard','rubbish'])
def crock(s,c,R=.14,H=.27,m='clay/earthen',bite=.5,sherds=4,tip=0,turn=0,th=.009):
    """c: the middle of its foot. bite: how much of the wall has gone, 0 to 1. tip: degrees it has fallen over, 90 is on its side. sherds: how many lie in front of it (-y before it is turned)"""
    r=s.own(); c=V3(c); sd=float(r.random()*50); T=Matrix.Rotation(math.radians(turn),3,'Z'); A=Matrix.Rotation(math.radians(tip),3,'X'); lift=V3((0,0,R*1.03*math.sin(math.radians(min(90,abs(tip)))))) if tip else V3()
    pr=lambda t:R*(.62+.40*math.sin(min(1.,t/.62)*1.5708) if t<.62 else 1.02-.30*((t-.62)/.30)**1.5 if t<.92 else .72+.07*(t-.92)/.08); a0=-1.5708 if tip<30 else 1.5708+(r.random()-.5)*1.7      # belly, shoulder, neck, rolled rim. A pot that has fallen over lies on its sound side
    def top(a):      # the rim runs level round the back, then drops in steps where it broke
        d=abs((a-a0+math.pi)%(2*math.pi)-math.pi); w=.35+1.9*bite; k=max(0.,min(1.,(w-d)/(.30+.25*bite)+.30*nz(math.cos(a)*3+sd,math.sin(a)*3,2))); return 1-k*(.30+.55*bite)*(.85+.45*nz(math.cos(a)*6+sd,math.sin(a)*6,7))
    n=40 if s.pc else 16 if s.full else 9; v=9 if s.pc else 4 if s.full else 2; put=lambda p:c+T@(A@p+lift); rim=[max(.10,top(6.2832*i/n)) for i in range(n)]; rim.append(rim[0]); tp=lambda a:rim[int(round(a*n))]
    out=lambda a,b,d=0.:put(V3((math.cos(a*6.2832)*(pr(b)-d),math.sin(a*6.2832)*(pr(b)-d),max(d*1.2,H*b))))
    s.sheet(m,lambda a,b:out(a,b*tp(a)),n,v,.45,None,lambda a,b:.5*(1-b),span=(6.28*R,H))
    if s.full:
        s.sheet(m,lambda a,b:out(a,b*tp(a),th),n,v,.45,None,lambda a,b:.7*(1-b),flip=True,span=(6.28*R,H),rnd=.25); s.sheet(m,lambda a,b:out(a,tp(a),th*b),n,1,.45,span=(6.28*R,th),rnd=.85)      # the broken edge is paler than the skin
        s.sheet(m,lambda a,b:put(V3((math.cos(a*6.2832)*(pr(0)-th)*b,math.sin(a*6.2832)*(pr(0)-th*.6)*b,th*1.2))),n,1,.45,span=(2*R,R),rnd=.2,damp=lambda a,b:.8)
    s.sheet(m,lambda a,b:put(V3((math.cos(-a*6.2832)*pr(0)*b,math.sin(-a*6.2832)*pr(0)*b,0))),n,1,.45,span=(2*R,R))
    if s.t=='far': return
    for i in range(int(sherds)):      # each is a piece out of the same wall, lying hollow side down or up
        q=r.random(7); L=R*(.35+.65*q[0]**1.5); W=L*(.55+.4*q[1]); g=q[2]*6.283; f=(q[3]-.5)*2.2-1.5708; dd=R*(1.15+1.5*q[4]); o=c+T@V3((math.cos(f)*dd,math.sin(f)*dd,0)); K=[(.72+.5*r.random()) for _ in range(6)]; up=q[5]<.65; k=12 if s.pc else 6; G=Matrix.Rotation(g,3,'Z'); tl=(q[6]-.5)*.5
        def lie(a,b,d,o=o,L=L,W=W,K=K,up=up,G=G,tl=tl):
            t=a*6; j=int(t)%6; h=K[j]+(K[(j+1)%6]-K[j])*(t-int(t)); x,y=math.cos(a*6.2832)*L/2*h*b,math.sin(a*6.2832)*W/2*h*b; z=(math.sqrt(max(0,R*R-x*x))-math.sqrt(R*R-(L*.5)**2*.9 if L<1.9*R else 0)); z=max(z,0) if up else (R-math.sqrt(max(0,R*R-x*x))); return o+G@V3((x,y,max(.002,z+tl*y*.5+abs(tl)*W*.25)+d))
        if s.t=='hit': s.sheet(m,lambda a,b:lie(a,b,th*.9),k,1,.45,span=(L*2,L/2)); continue
        s.sheet(m,lambda a,b:lie(a,b,th*.9),k,3 if s.pc else 2,.45,span=(L*2,L/2),rnd=.6 if up else .25); s.sheet(m,lambda a,b:lie(a,b,0),k,2 if s.pc else 1,.45,flip=True,span=(L*2,L/2),rnd=.25); s.sheet(m,lambda a,b:lie(a,1,th*.9*b),k,1,.45,span=(L*3,th),rnd=.9)
@part('windlass-ground','a winch on the ground for hauling','Hauling windlass','a log on two forked posts with holes for hand bars and rope wound round it, for dragging boats and timber up a slope',['winch','capstan','boat winch'],['timber','rope','fishing','yard'])
def windlass(s,c,W=1.5,R=.13,h=.72,rope=.6,to=None,m='timber/oak-silver'):
    """c: the middle, on the ground. The log lies along x. rope 0 to 1: how much is wound on. to: where the loose end goes, or it hangs down"""
    from forge.bench.bent import pipe
    c=V3(c); q=s.p.random((6,5)); a,b=c+V3((-W/2-.16,0,h)),c+V3((W/2+.16,0,h+.03*(q[0,0]-.5)))
    for e in(-1,1):      # each post forks to hold the log, with a strut behind it against the pull
        k=1 if e>0 else 0; f=c+V3((e*W/2,0,-.7)); t=c+V3((e*W/2+.04*(q[k,1]-.5),.03*(q[k,2]-.5),h-R*.75)); trunk(s,f,t,.105,'timber/oak-dark',0,cut='timber/oak',taper=.95,damp=.7,k=10)
        for g in(-1,1): s.beam(t+V3((0,g*(R*.98),-.10)),t+V3((0,g*(R*1.14),R*1.9)),.10,.060,'timber/oak-dark',up=(0,1,0),segs=1,ch=.012,taper=.8,damp=.2)
        s.beam(t+V3((0,-.06,-.12)),c+V3((e*W/2,-.72-.1*q[k,3],-.12)),.085,.075,'timber/weathered',up=(0,0,1),segs=2,damp=.6)
    trunk(s,a,b,R,m,0,cut='timber/oak',taper=1.,bow=.004,damp=.05,knots=.4,k=14); d=(b-a).normalized()
    for i,x in enumerate((-.33,.33)):      # two bars through each end, one left in and one drawn half out
        for j in(0,1):
            an=q[2+i,j]*3.14+j*1.57; w=V3((0,math.cos(an),math.sin(an))); o=a.lerp(b,.5+x+j*.055); ln=.50+.12*q[4,i]; sl=(q[2+i,3]-.5)*.3
            if q[4,2+i]<.25 and j: continue
            low=lambda s_:max(.06,min(1,(o.z-c.z-.03)/max(1e-3,-(w*s_).z*ln))) if (w*s_).z<0 else 1
            s.beam(o-w*ln*(1-sl)*min(1,low(-1)),o+w*ln*(1+sl)*min(1,low(1)*.86),.046,.046,'timber/oak-worn',up=(1,0,0),segs=2,ch=.014,taper=.85)
    if rope and s.full:
        n=max(3,int(9*rope)); rr=.013; pts=[]; k=8 if s.pc else 6; st=-n*rr*1.05
        for i in range(n*k+1): t=6.2832*i/k; pts.append(a.lerp(b,.5)+d*(st+2.15*rr*i/k+.006*nz(i*.4,s.off,2))+V3((0,math.cos(t),math.sin(t)))*(R*1.05+rr))
        end=pts[0]; go=[V3(to)] if to else [c+V3((st-.02,-R-.05,.30)),c+V3((st+.05,-R-.10,.015)),c+V3((st+.25,-R-.34,.014)),c+V3((st+.05,-R-.55,.014))]; pipe(s,go[::-1]+pts,rr,'rope/hemp',k=5 if s.pc else 3,n=2 if s.pc else 1)
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
