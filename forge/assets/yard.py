"""What gathers round a house: log piles, fences, carts, a well, a washing line. what=logs | wattle | rail | cart | well | line | trough | post (a lamp post, arm towards -x, lamp hangs at 2.54 m)"""
from forge.structure import *
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q)
def life(r,what='logs'):
    L=dict(what=what,wood=pick(r,['timber/weathered','timber/silver']),wonk=u(r,.2,1),moss=u(r,0,.8))
    L.update(dict(logs=lambda:dict(W=u(r,1.4,3.8),H=u(r,.6,1.7),roof=int(r.random()<.5)),wattle=lambda:dict(W=u(r,2.2,3.4),H=u(r,.75,1.25),gap=int(r.random()<.4)),rail=lambda:dict(W=u(r,2.6,3.6),H=u(r,.9,1.2),rails=2+int(r.random()*2),gap=int(r.random()<.35)),cart=lambda:dict(W=u(r,.85,1.15),D=u(r,1.5,2.1),size=u(r,.42,.62),load=int(r.random()<.6)),well=lambda:dict(size=u(r,.6,.85),H=u(r,.7,.95),cover=pick(r,['shingle','thatch'])),line=lambda:dict(W=u(r,3.2,5.),n=2+int(r.random()*4)),trough=lambda:dict(W=u(r,1.2,2.2)),post=lambda:dict(H=2.7))[what]()); return L
def log(s,a,b,R,sd,k,bark='bark/oak'):
    a,b=V3(a),V3(b); d=(b-a).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); L=(b-a).length; V=[];U=[]; q=s.p.random(k+2)
    P=[(x*math.cos(2*math.pi*(i+q[k])/k)+y*math.sin(2*math.pi*(i+q[k])/k))*R*(.82+.32*q[i]) for i in range(k)]; V=[a+p for p in P]+[b+p for p in P]; F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    for i in range(k): U+=[(i*R*.8+sd,sd),((i+1)*R*.8+sd,sd),((i+1)*R*.8+sd,sd+L),(i*R*.8+sd,sd+L)]
    s.add(bark,V,F,U,damp=.2,moss=.35*s.mo*max(0,s.r.random()-.3)); 
    for c,fl in((P,1),(P,0)): o=a if fl else b; f=tuple(range(k)); s.add('timber/brown',[o+p for p in c],[f[::-1] if fl else f],[((p.dot(x))/.9+sd,(p.dot(y))/.9+sd) for p in (c[::-1] if fl else c)])
def build(s,what='logs',wood='timber/weathered',wonk=.5,moss=.4,**o):
    s.mo=moss; s.wood=wood; s.board='timber/brown'; s.bald=s.patch=0; g=globals()['_'+what]; g(s,wonk,**o)
def _logs(s,wonk,W=2.4,H=1.2,roof=1):
    y=0.; z=.10; k=9 if s.pc else 5; dep=.95
    if s.t=='far': s.block((0,0,H/2),W,dep,H,m='bark/oak',size=1.)
    row=0
    while z<H:
        x=-W/2+.08+(.09 if row%2 else 0); n=0
        while x<W/2-.05:
            q=s.p.random(4); R=.065+.060*q[0]; e=.10*(q[1]-.5)
            if s.t!='far': log(s,(x+R,-dep/2+e,z+.02*q[2]),(x+R,dep/2+e,z+.02*q[3]),R,s.r.random()*3,k)
            else: s.p.random(k+2)
            x+=R*1.92; n+=1
        z+=.155; row+=1
    for a in(-1,1): [s.beam((a*(W/2+.06),b*dep*.36,-.35),(a*(W/2+.06+.06*wonk),b*dep*.36,H+(.15 if not roof else .42 if b<0 else .62)),.10,.10,s.wood,up=(0,1,0),damp=.4) for b in(-1,1)]
    if roof:
        from forge.assets.house import roof as R_
        s.cover='shingle'
        with s.at((0,.62,0),-90): R_(s,0,-W/2-.3,W/2+.3,1.25,H+.38,.42,.03,over=.10,sides=(1,),spike=False,ridge=False)
def _wattle(s,wonk,W=2.8,H=1.0,gap=0):
    n=int(W/.42); q=s.p.random((n+1,4)); X=[-W/2+W*i/n for i in range(n+1)]; T=[(X[i]+(q[i,0]-.5)*.05,(q[i,1]-.5)*.05*wonk,H+.05+.22*q[i,2]) for i in range(n+1)]
    for i,(x,y,h) in enumerate(T): s.beam((X[i],0,-.45),(x,y,h),.055,.055,s.wood,up=(0,1,0),ch=.012,segs=2,damp=.4,taper=.75)
    rows=int(H/.055) if s.pc else int(H/.11) if s.t=='headset' else 1; hole=lambda i,z:gap and i==int(n*.55) and z>H*.5
    if s.t in('far','hit'): 
        for i in range(n): s.sheet('timber/brown',lambda a,b,i=i:(X[i]+(X[i+1]-X[i])*a,0,.02+(H*(.5 if hole(i,H) else 1)-.02)*b),1,1,1.)
        return
    for j in range(rows):
        z=.05+(H-.05)*j/rows
        for i in range(n):
            if hole(i,z): continue
            sg=1 if (i+j)%2 else -1; xm=(X[i]+X[i+1])/2; dz=s.j(.012); w=.026+.014*s.r.random() if s.pc else .06
            s.beam((X[i]-.02,-sg*.030,z+dz),(X[i+1]+.02,sg*.030,z+s.j(.012)),.022,w,'timber/brown',up=(0,0,1),ch=0,segs=1,ends=False,moss=.4*s.mo*(z<.35))
def _rail(s,wonk,W=3.,H=1.05,rails=3,gap=0):
    q=s.p.random((3,4)); X=[-W/2,0,W/2]
    for i in range(3): s.beam((X[i],0,-.5),(X[i]+(q[i,0]-.5)*.14*wonk,(q[i,1]-.5)*.18*wonk,H+.12*q[i,2]),.12,.10,s.wood,up=(0,1,0),segs=2,damp=.5,moss=.3*s.mo)
    d=s.p.random((6,4))
    for j in range(int(rails)):
        z=H*(.30+.62*j/max(1,rails-1)); a,b=d[j][:2]; drop=gap and j==rails-1
        s.beam((-W/2-.12,-.07,z+(a-.5)*.08),(W/2+.12,-.07,(z+(b-.5)*.10) if not drop else .06),.045,.12,s.wood,up=(0,-1,0),segs=3,warp=.02,moss=.3*s.mo)
def wheel(s,c,R,ax,tilt=0,n=12):
    c=V3(c); k=16 if s.full else 8; V3p=lambda a,r:c+V3((0,math.cos(a)*r,math.sin(a)*r))
    for i in range(k): a,b=2*math.pi*i/k,2*math.pi*(i+1)/k; s.beam(V3p(a,R-.035),V3p(b,R-.035),.055,.075,s.wood,up=(1,0,0),ch=.004,segs=1,ends=False,damp=.5); s.full and s.beam(V3p(a,R+.004),V3p(b,R+.004),.052,.010,'timber/weathered',up=(1,0,0),ch=0,segs=1,ends=False,rnd=None) if 0 else None
    if s.t=='far': return
    for i in range(n): a=2*math.pi*(i+.3)/n; s.beam(V3p(a,.05),V3p(a,R-.06),.030,.045,s.wood,up=(1,0,0),ch=.004,segs=1,ends=False)
    s.beam(c-V3((.10,0,0)),c+V3((.10,0,0)),.15,.15,s.wood,ch=.03,segs=1)
def _cart(s,wonk,W=1.,D=1.8,size=.5,load=1):
    R=size; tip=.16; Z=lambda y,z=0:R+.10+z+(y)*math.tan(-tip)*-1; q=s.p.random(8)
    for e in(-1,1): wheel(s,(e*(W/2+.12),0,R),R,1)
    s.beam((-W/2-.2,0,R),(W/2+.2,0,R),.07,.07,s.wood)
    for e in(-1,1): s.beam((e*W*.42,-D/2-1.25,Z(-D/2-1.25)-.02),(e*W*.46,D/2,Z(D/2)),.07,.09,s.wood,segs=3)
    n=7 if s.full else 1
    for i in range(n): x=-W/2+W*(i+.5)/n; s.beam((x,-D/2-.02*s.r.random(),Z(-D/2,.06)),(x,D/2,Z(D/2,.06)),W/n-.008,.03,s.board,up=(0,0,1),ch=.003,segs=1)
    for e in(-1,1):
        for j in range(2): s.beam((e*W/2,-D/2,Z(-D/2,.17+.17*j)),(e*(W/2+.05),D/2,Z(D/2,.17+.17*j)),.03,.15,s.board,up=(0,0,1) if 0 else (e,0,0),ch=.003,segs=1) if 0 else s.beam((e*W/2,-D/2,Z(-D/2,.17+.17*j)),(e*(W/2+.03),D/2,Z(D/2,.17+.17*j)),.15,.028,s.board,up=(e,0,0),ch=.003,segs=1)
        for y in(-D*.42,0,D*.42): s.beam((e*(W/2+.03),y,Z(y)),(e*(W/2+.07),y,Z(y,.46)),.05,.05,s.wood,up=(0,1,0),segs=1)
    for j in range(2): s.beam((-W/2,D/2,Z(D/2,.17+.17*j)),(W/2,D/2,Z(D/2,.17+.17*j)),.15,.028,s.board,up=(0,1,0),ch=.003,segs=1)
    if load:
        k=8 if s.pc else 5
        for i in range(14):
            a=s.p.random(4); r_=.06+.05*a[0]; x=(a[1]-.5)*(W-.3); z=Z(0,.13+.05*(i//5)*2.2); log(s,(x,-D*.38+a[2]*.2,z+(-D*.4)*math.tan(tip)),(x+(a[3]-.5)*.2,D*.40-a[2]*.2,z+(D*.4)*math.tan(tip)),r_,s.r.random()*3,k)
def _well(s,wonk,size=.7,H=.85,cover='shingle'):
    from forge.assets.house import roof as R_
    n=11; s.cover=cover
    for j in range(int(H/.24)):
        for i in range(n): a=2*math.pi*(i+.5*(j%2))/n; s.block((math.cos(a)*size,math.sin(a)*size,.10+j*.24),.30,2*math.pi*size/n*1.10,.25,rot=a,rough=.022,moss=(.7-.2*j)*s.mo,damp=.7-.2*j)
    s.block((0,0,H*.35),size*1.55,size*1.55,.04,m='stone/slates',damp=1)
    for e in(-1,1): s.beam((e*(size+.24),0,-.4),(e*(size+.20),0,2.05),.14,.14,s.wood,up=(0,1,0),damp=.4); 
    s.beam((-size-.34,0,1.35),(size+.40,0,1.35),.13,.13,s.wood,ch=.04); s.full and s.beam((size+.42,0,1.35),(size+.42,.0,1.02),.05,.05,s.wood,up=(0,1,0)); s.beam((.05,0,1.30),(.05,0,H*.9),.022,.022,'rope/hemp',up=(0,1,0),ch=0,segs=1,ends=False)
    with s.at((0,0,0),90): R_(s,0,-size-.45,size+.45,.62,2.0,.55,.03,over=.16,spike=False)
def _line(s,wonk,W=4.,n=3):
    q=s.p.random((8,5)); zs=lambda t:1.95-.28*math.sin(math.pi*t)
    for e in(0,1): x=-W/2+W*e; s.beam((x,0,-.45),(x+(q[e,0]-.5)*.25*wonk,(q[e,1]-.5)*.2,2.0),.075,.075,s.wood,up=(0,1,0),damp=.3)
    k=8 if s.full else 3; [s.beam((-W/2+W*i/k,0,zs(i/k)),(-W/2+W*(i+1)/k,0,zs((i+1)/k)),.014,.014,'rope/hemp',up=(0,0,1),ch=0,segs=1,ends=False) for i in range(k)]
    for i in range(int(n)):
        a=q[2+i]; w=.55+.6*a[0]; h=.55+.75*a[1]; c=(i+.5)/n; f=(a[2]-.5)*.25; nu,nv=(14,12) if s.pc else (5,4) if s.full else (3,3)
        def fn(p,v,c=c,w=w,h=h,f=f,a=a): t=c+(p-.5)*w/W; z=zs(t)-h*v; return (-W/2+W*t+.03*v*math.sin(p*9+a[3]*6),(f*v*v+.05*v*math.sin(p*11+a[4]*9)+.02),z)
        s.sheet(['cloth/sack','cloth/wool','cloth/sail'][int(a[4]*3)%3],fn,nu,nv,.8,None,lambda p,v:.3*v)
        s.sheet(['cloth/sack','cloth/wool','cloth/sail'][int(a[4]*3)%3],lambda p,v:(V3(fn(p,v))+V3((0,.006,0))),nu,nv,.8,None,lambda p,v:.3*v,flip=True)
def _trough(s,wonk,W=1.6):
    for e in(-1,1): s.beam((-W/2,e*.24,.42),(W/2,e*.24,.42),.30,.06,s.wood,up=(0,e,.25),damp=.8,moss=.5*s.mo); s.beam((e*(W/2-.03),-.22,.42),(e*(W/2-.03),.22,.42),.28,.06,s.wood,up=(e,0,0),damp=.8); s.beam((e*W*.32,-.32,.12),(e*W*.32,.32,.12),.14,.22,s.wood,damp=1,moss=.4*s.mo)
    s.beam((-W/2,0,.28),(W/2,0,.28),.44,.05,s.wood,up=(0,0,1),damp=1); s.sheet('glass/dark',lambda a,b:(-W/2+.05+(W-.1)*a,-.2+.4*b,.46),1,1,1.)
def _post(s,wonk,H=2.7):
    q=s.p.random(4); lx,ly=(q[0]-.5)*.10*wonk,(q[1]-.5)*.10*wonk; z=H+.36
    s.beam((0,0,-.5),(lx,ly,z+.16+.1*q[2]),.15,.14,s.wood,up=(0,1,0),damp=.35,moss=.4*s.mo); s.beam((lx+.12,ly,z),(-.46,ly,z+.02),.09,.10,s.wood,up=(0,0,1)); s.beam((lx-.02,ly,z-.42),(-.27,ly,z-.03),.055,.06,s.wood,up=(0,1,0))
    s.t!='far' and s.beam((-.34,ly,z-.05),(-.34,ly,z-.20),.012,.012,'iron/forged',up=(0,1,0),ch=0,segs=1); s.hook((-.34,ly,z-.20))
