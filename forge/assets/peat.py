"""Cut peat put up to dry. Hearth fuel for the fen and for Moorrand, whose cutters dig it. Never beside a pyre: ash-burner doctrine forbids burning the dead with it.
kind = wall (a long stack, the turves leaning one way then the other, course by course), rick (a round one), feet (fresh turves stood in little huts on the ground) or tip (a loose heap by a door).
cap = thatch, boards, sods or none. used = how much of one end has gone on the fire."""
from forge.assets.wright import *
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q); PT='mud/turf'; SIZE.update({PT:1.,'roof/thatch':5.,'ground/forest':2.35})
TL,TW,TH=.30,.135,.105                    # a dried turf, long, wide and thick
def life(r,kind=None):
    k=kind or pick(r,['wall','wall','rick','feet','tip']); return dict(kind=k,L=u(r,1.6,4.2),W=u(r,.75,1.15),H=u(r,.7,1.35),cap=pick(r,['thatch','boards','sods','none']),used=pick(r,[0,0,.3,.55]),lean=u(r,-.09,.09),loose=u(r,.2,1.),tool=int(r.random()<.45),moss=u(r,0,.6))
def build(s,kind='wall',L=2.8,W=.95,H=1.15,cap='thatch',used=0,lean=.04,loose=.5,tool=0,moss=.3):
    s.mo=moss; s.wood='timber/silver'
    if kind=='wall':
        cut=L*used; ns=max(3,round(H/.205)); full=L-cut; rick(s,full,W,ns,(-cut/2,0)); top=ns*.205
        if used:
            low=max(1,int(ns*.35)); rick(s,max(.05,cut-.35),W*.92,low,(full/2+.18,0),fresh=True); tip(s,(full/2+cut*.35,.05,low*.205-.05),.40,.24,14)
        with s.at((-cut/2,0,0)): crown(s,cap,full,W*.90,top)
    elif kind=='rick': ns=max(4,round(H*1.25/.205)); rick(s,.04,W*1.75,ns,(0,0)); crown(s,cap if cap!='boards' else 'thatch',.04,W*1.62,ns*.205)
    elif kind=='feet': feet(s,L*.95,W*2.4)
    else: tip(s,(0,0,-.03),W*1.25,H*.62,int(150*W)); 
    if kind!='feet': scatter(s,L if kind=='wall' else W*1.7,W if kind=='wall' else W*1.7,int(3+9*loose))
    if tool and kind in('wall','rick'): spade(s,(-L*.18 if kind=='wall' else 0),(W/2 if kind=='wall' else W*.87)+(.17 if cap!='none' else 0),H)      # clear of the eaves
    if kind in('wall','rick'): z=max(.6,H); s.warp(lambda p:V3((p.x+.03*math.sin(p.z*1.7+s.off)*max(0,p.z),p.y+lean*max(0,p.z)**1.3/z**.3,p.z)))
def turf(s,c,X,Y,Z,l=TL,w=TW,h=TH,rnd=None,damp=0,moss=0,seed=None,m=PT,rough=.013):
    """one turf: X runs along it, Y across, Z through. Spade-cut faces, crumbled corners, shrunk unevenly as it dried"""
    c=V3(c); sd=V3((s.r.random()*60 if seed is None else seed,0,0)); n=3 if s.pc else 1; g=[-1,-.72,.72,1] if s.pc else [-1,1]; rnd=s.r.random() if rnd is None else rnd; V=[];F=[];U=[]; o=s.r.random(2)
    def pt(p):
        e=sum(abs(a)>.99 for a in p); q=V3((p[0]*l/2,p[1]*w/2,p[2]*h/2))*(1-(.10 if e==3 else .045 if e==2 else 0)) if s.pc else V3((p[0]*l/2,p[1]*w/2,p[2]*h/2))*.97; q+=(noise.noise_vector(q*(9 if m==PT else 5)+sd)*rough if s.pc else V3()); q.z+=.012*math.cos(p[0]*1.6)*(1 if s.full else 0); return c+X*q.x+Y*q.y+Z*q.z
    for ax in range(3):
        for sg in(-1,1):
            b=len(V); D=(l,w,h); a1,a2=(ax+1)%3,(ax+2)%3
            for j in g:
                for i in g: p=[0,0,0]; p[ax]=sg; p[a1]=i*sg; p[a2]=j; V.append(pt(p))
            for j in range(n):
                for i in range(n): f=(b+j*(n+1)+i,b+j*(n+1)+i+1,b+(j+1)*(n+1)+i+1,b+(j+1)*(n+1)+i); F.append(f); U+=[(o[0]+g[(k-b)%(n+1)]*D[a1]/2+ax*.3,o[1]+g[(k-b)//(n+1)]*D[a2]/2) if a1==0 or a2!=0 else (o[0]+g[(k-b)//(n+1)]*D[a2]/2+ax*.3,o[1]+g[(k-b)%(n+1)]*D[a1]/2) for k in f]
    s.add(m,V,F,[(x/SIZE[m],y/SIZE[m]) for x,y in U],rnd,damp=damp,moss=moss)
def track(L,r):
    """round a stadium: two straights and two half circles. gives length and a function to a point, the way along and the way out"""
    P=2*L+2*math.pi*r
    def at(d):
        d%=P
        if d<L: return V3((-L/2+d,-r,0)),V3((1,0,0)),V3((0,-1,0))
        d-=L
        if d<math.pi*r: a=d/r-math.pi/2; return V3((L/2+r*math.cos(a),r*math.sin(a),0)),V3((-math.sin(a),math.cos(a),0)),V3((math.cos(a),math.sin(a),0))
        d-=math.pi*r
        if d<L: return V3((L/2-d,r,0)),V3((-1,0,0)),V3((0,1,0))
        a=(d-L)/r+math.pi/2; return V3((-L/2+r*math.cos(a),r*math.sin(a),0)),V3((-math.sin(a),math.cos(a),0)),V3((math.cos(a),math.sin(a),0))
    return P,at
def rick(s,L,W,ns,o,fresh=False):
    """courses of turves on edge, slanting right then left like a woven cloth, round a packed middle"""
    ch=.205; ang=math.radians(40); o=V3((o[0],o[1],0)); st=max(.0,L-W*.55); r0=min(W/2,L/2+.3 if L>.1 else 9)
    R=lambda z:r0*(1-.10*(z/(ns*ch))-.05*(z/(ns*ch))**3); K=26 if s.pc else 14 if s.full or s.t=='hit' else 10
    rings=[]
    for z in [-.3]+[ns*ch*i/3 for i in range(4)]:
        P,at=track(st,R(max(z,0))-(.055 if s.t!='far' else 0)); rings.append([o+at(P*i/K)[0]+V3((0,0,z-(.03 if z>0 and s.t!='far' else 0))) for i in range(K)])
    sweep(s,PT,rings,rnd=.30)
    if s.t=='far': s.p.random(3); return
    for j in range(ns):
        z=ch*(j+.5); r=R(z)-TW*.42; P,at=track(st,r); n=int(P/(TH/math.cos(ang)*1.05)); sg=1 if j%2 else -1; a0=s.p.random()
        for i in range(n):
            q=s.p.random(5)
            if q[0]<.015: continue
            c,T,N=at(P*(i+a0+(q[1]-.5)*.12)/n); a=sg*(ang+(q[2]-.5)*.16); X=T*math.sin(a)+V3((0,0,1))*math.cos(a); Z=T*math.cos(a)-V3((0,0,1))*math.sin(a); Y=Z.cross(X); turf(s,o+c+N*((q[3]-.5)*.022)+V3((0,0,z+(q[4]-.5)*.012)),X,Y,Z,l=TL*.93,damp=(.55 if j==0 else 0)+(.25 if fresh else 0),moss=s.mo*.55*(j==0)+s.mo*.25*(q[3]>.85))
def crown(s,cap,L,W,z):
    st=max(0,L-W*.55); r=W/2; z+=.045 if cap!='none' else .0
    if cap=='thatch' or cap=='sods':
        over=.13 if cap=='thatch' else .03; h=.40 if cap=='thatch' else .20; P,at=track(st,r+over); prof=[(0,1.,0),(.30,.80,0),(.60,.50,0),(.86,.20,0),(1.,.0,0),(1.01,-.0,-.075),(.86,.0,-.055)] if cap=='thatch' else [(0,1.,0),(.4,.86,0),(.75,.52,0),(.97,.0,.03),(1.,.0,-.07),(.9,.0,-.08)]; nu=56 if s.pc else 20 if s.full or s.t=='hit' else 12; off=V3((s.off,7,0)); nv=len(prof)-1; sub=3 if s.pc else 1
        def fn(a,b):
            t=b*nv; i=min(int(t),nv-1); f=t-i; k,hh,d=[prof[i][m]+(prof[i+1][m]-prof[i][m])*f for m in range(3)]; p,_,N=at(P*a); rd=V3((min(max(p.x,-st/2-.02),st/2+.02),0,0)); q=rd.lerp(p,k); n=noise.noise(V3((q.x*2.5,q.y*2.5,0))+off); m=noise.noise(V3((q.x*9,q.y*9,d*9))+off); rag=1 if k>.95 else 0; return V3((q.x,q.y,z-.03+h*hh+d+n*.045*(.3+k)+m*.016))+N*(.030*m*rag+.02*n*rag)
        m='roof/thatch' if cap=='thatch' else 'ground/forest'; dn=lambda a,b:.35*b
        s.sheet(m,lambda a,b:fn(a,1-b),nu,nv*sub,SIZE[m],(lambda a,b:min(1,s.mo*1.0*max(0,.55+noise.noise(V3((a*9,b*4,2))+off)))) if cap=='thatch' and s.mo else (lambda a,b:.62+.3*noise.noise(V3((a*8,b*3,2))+off)) if cap=='sods' else None,None,rnd=None if cap=='thatch' else .4,span=(P,.9*(r+over)+.3))
        if cap=='thatch' and s.t!='far':                                                                 # ropes over the top with a stone on each end, or the first gale has it
            q=s.p.random((6,3)); nr=max(2,int((L+.3)/.8)) if L>.1 else 2
            for i in range(nr):
                x=-st/2+st*(i+.5)/nr if L>.1 else 0.; T=[]; ax=i if L<=.1 else 0
                for e in(-1,1):
                    for g in([1.,.8,.6,.4,.2] if e<0 else [0,.2,.4,.6,.8,1.]): hh=np.interp(g,[p[0] for p in prof[:5]],[p[1] for p in prof[:5]]); v=e*g*(r+over+.035); T.append(V3((x+.02*math.sin(v*9),v,z+h*hh+.022-.03*(g==0))) if not ax else V3((v,x+.02*math.sin(v*9),z+h*hh+.022-.03*(g==0))))
                dr=.22+.16*q[i%6][0]; T=[T[0]-V3((0,0,dr))]+T+[T[-1]-V3((0,0,dr+.05))]; s.full and tube(s,'rope/hemp',T,circle(.010,5) if s.pc else box(.018,.018)); [rock(s,p-V3((0,0,.05)),.075+.02*q[i%6][1]) for p in(T[0],T[-1])]
        if cap=='sods' and s.full:
            for i in range(26 if s.pc else 8): a=s.r.random(4); p,_,N=at(P*a[0]); g=.3+.7*a[1]; q=V3((p.x*g if abs(p.x)<st/2 else p.x*(.7+.3*g),p.y*g,z+h*.8*(1-g**2)+.02)); s.spray('leaf/sedge',q-V3((0,0,.05)),V3((N.x*.35*g,N.y*.35*g,1)),V3((0,1,0)) if a[3]<.5 else V3((1,0,0)),.22+.20*a[2],int(a[3]*4),wide=.8,sag=.3,n=2 if s.pc else 1)
    elif cap=='boards':
        q=s.p.random((8,4)); n=max(3,round((W+.24)/.20)); sl=.16; LL=L+.16
        for i in range(n): y=-(W+.24)/2+(W+.24)*(i+.5)/n; b=(q[i%8][0]-.5)*.12; s.beam((-LL/2+b,y,z+.05+(y*sl)+.012*(i%2)),(LL/2+b,y,z+.05+(y*sl)+.012*(i%2)+.02*(q[i%8][1]-.5)),(W+.24)/n+.016,.026,'timber/silver' if q[i%8][2]<.6 else 'timber/brown',up=(0,-sl,1),segs=4,ch=.004,warp=.008,moss=s.mo*.5*(q[i%8][3]))
        for i in range(max(2,int(LL/.8))): rock(s,(-LL/2+.25+(LL-.5)*i/max(1,int(LL/.8)-1),(q[i%8][1]-.5)*W*.5,z+.13+(q[i%8][1]-.5)*W*.5*sl),.10+.04*q[i%8][2],moss=s.mo)
    else:
        n=int(st/.17)+3
        for k in range(3):
            for i in range(n):
                q=s.p.random(5); x=-L/2+.16+(L-.32)*(i+q[0]*.4)/max(1,n-1) if L>.1 else (q[0]-.5)*W*.5; y=(k-1)*W*.27+(q[1]-.5)*.05; a=(q[2]-.5)*1.; b=(q[3]-.5)*.5; X=V3((math.sin(a),math.cos(a),b)).normalized(); Z=V3((0,0,1))-X*X.z; Z.normalize(); s.t!='far' and turf(s,(x,y,z+.035+(.075 if k==1 else 0)),X,Z.cross(X),Z,moss=s.mo*.3)
def tip(s,c,R,H,n):
    """turves thrown down anyhow, on a heart of crumbled peat"""
    c=V3(c); off=V3((s.off,2,9)); g=lambda x,y:H*max(0,1-(math.hypot(x,y)/R)**1.35)*(1+.35*noise.noise(V3((x*2.4,y*2.4,0))+off)); m=16 if s.pc else 9
    def fn(a,b): x,y=a*2-1,b*2-1; X=x*math.sqrt(1-y*y/2)*R*1.06; Y=y*math.sqrt(1-x*x/2)*R*1.06; return c+V3((X,Y,g(X,Y)-.045-.09*max(0,math.hypot(X,Y)/R-.8)*3))
    s.sheet(PT,fn,m,m,1.,rnd=.25)
    if s.t=='far': return
    for i in range(n):
        q=s.p.random(7); r=R*.97*math.sqrt((i+.5)/n); a=2.39996*i+q[0]*.9; x,y=r*math.cos(a),r*math.sin(a); e=.05; N=V3((g(x-e,y)-g(x+e,y),g(x,y-e)-g(x,y+e),2*e)).normalized(); N=(N+V3((q[1]-.5,q[2]-.5,q[3]-.3))*.9).normalized(); t=q[4]*6.28; X=V3((math.cos(t),math.sin(t),0)); X=(X-N*X.dot(N)).normalized(); turf(s,c+V3((x,y,g(x,y)+.012+.05*q[5])),X,N.cross(X),N,l=TL*(.55+.5*q[6]) ,damp=.2*(q[5]<.3))
def feet(s,L,W):
    """the first drying: four or five turves propped against each other, and one across the top to shed the rain"""
    nx,ny=max(2,int(L/.52)),max(2,int(W/.56)); 
    for i in range(nx):
        for j in range(ny):
            q=s.p.random(9); c=V3((-L/2+L*(i+.5)/nx+(q[0]-.5)*.12+(.13 if j%2 else -.13),-W/2+W*(j+.5)/ny+(q[1]-.5)*.12,0)); t0=q[2]*6.28; n=4 if q[3]<.7 else 5
            if q[4]<.07: n=0
            if s.t=='far': n and s.block(c+V3((0,0,.12)),.26,.26,.30,m=PT,size=1.); continue
            for k in range(n):
                a=t0+2*math.pi*k/n+(q[5]-.5)*.2; D=V3((math.cos(a),math.sin(a),0)); X=(-D*.36+V3((0,0,1))).normalized(); Z=(D+V3((0,0,.36))).normalized(); Y=Z.cross(X); turf(s,c+D*.125+V3((0,0,.115)),X,Y,Z,damp=.45,l=TL*.98)
            b=q[6]*3.14; X=V3((math.cos(b),math.sin(b),(q[7]-.5)*.2)).normalized(); Z=(V3((0,0,1))-X*X.z).normalized()
            if n: turf(s,c+V3((0,0,.300)),X,Z.cross(X),Z,damp=.35)
            else: [turf(s,c+V3((.16*(k-1),.10*(q[6+k%3]-.5),.045)),V3((math.cos(k*2+b),math.sin(k*2+b),.05)).normalized(),V3((-math.sin(k*2+b),math.cos(k*2+b),0)),V3((0,0,1)),damp=.6) for k in range(3)]      # one that fell down
def scatter(s,L,W,n):
    if s.t=='far': return
    for i in range(n):
        q=s.p.random(6); e=1 if q[0]<.62 else -1; x=(q[1]-.5)*L*1.05; y=-e*(W/2+.12+.42*q[2]**2); a=q[3]*6.28; b=(q[4]-.5)*.3; X=V3((math.cos(a),math.sin(a),b)).normalized(); Z=(V3((0,0,1))-X*X.z).normalized(); turf(s,(x,y,.030),X,Z.cross(X),Z,l=TL*(.5+.55*q[5]),damp=.6)
def spade(s,x,y,H):
    """a peat spade: long and narrow with a wing on one side, so it cuts two faces at once"""
    a,b=V3((x,-y-.30,-.02)),V3((x+.07,-y-.02,1.22)); b.z=max(b.z,.9); d=(b-a).normalized(); tube(s,'timber/brown',[a+d*.26,a.lerp(b,.6)+V3((.008,0,0)),b],circle(.018,8 if s.pc else 4)); c=b; tube(s,'timber/brown',[c-V3((.075,0,0)),c+V3((.075,0,0))],circle(.017,8 if s.pc else 4)); X=V3((1,0,0)); Y=d.cross(X); s.beam(a,a+d*.32,.115,.014,'iron/forged',up=Y,segs=1,taper=.9); s.beam(a+X*.055+Y*.045,a+X*.055+Y*.045+d*.20,.012,.10,'iron/forged',up=Y,segs=1)
