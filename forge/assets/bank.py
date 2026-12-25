"""What holds a bank up beside a lane, two metres at a time. Its top line is at height H; everything below the ground in front is simply buried, so one piece suits any rise up to H.
kind = wall (dry stone, leaning back, turf over the top), lip (cut earth with a turf edge hanging over and roots showing) or steps (slabs set into the bank).
It faces +z, towards the lane. land.cut() shapes the ground to it."""
from forge.bench import *; from forge.bench.wright import *; from forge.bench.growth import turf
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q); ST='stone/hewn'; EA='ground/forest'; SIZE.update({ST:1.6,EA:2.35}); X_,Y_,Z_=V3((1,0,0)),V3((0,1,0)),V3((0,0,1))
def life(r,kind=None): return dict(kind=kind or pick(r,['wall','wall','lip','steps']),coarse=u(r,.75,1.35),moss=u(r,.25,1.),bulge=u(r,0,.09),roots=u(r,.3,1.))
def build(s,kind='wall',L=2.,H=1.5,coarse=1.,moss=.6,bulge=.04,roots=.6):
    s.mo=moss
    if kind=='steps': return steps(s,2.,H,coarse)
    off=V3((s.off,0,0)); face=(lambda x,z:.15*(z/H)-bulge*math.sin(math.pi*min(1,max(0,(z-H*.25)/(H*.75))))*math.cos(x*1.6)) if kind=='wall' else (lambda x,z:.02+.16*math.sin(math.pi*min(1,max(0,(H-z)/.75)))-.30*max(0,(H-.55-z))+.05*noise.noise(V3((x*2.2,z*2.2,0))+off))
    if kind=='wall': rubble(s,L,H,coarse,face)
    else: earth(s,L,H,face)
    turfs(s,L,H,face,.10 if kind=='wall' else .15); hang(s,L,H,face,int((4 if kind=='wall' else 15)*roots)); 
def rubble(s,L,H,coarse,face):
    """courses that wander, big ones low down, thin ones wedged in, every joint over a stone"""
    s.sheet('stone/sooted',lambda a,b:(L*(a-.5),face(L*(a-.5),H*b)+(.10 if s.t!='far' else .0),H*b),6 if s.full else 2,4,1.6,rnd=.2) if s.t!='far' else s.sheet('stone/mossy',lambda a,b:(L*(a-.5),face(0,H*b),H*b),1,2,2.)
    if s.t=='far': return
    z=.0
    while z<H-.05:
        h=(.21-.08*z/H)*coarse*(.75+.5*s.p.random()); h=min(h,H-.02-z) if H-z-h>.07 else H-.02-z; x=-L/2-.05*s.p.random()
        while x<L/2-.04:
            q=s.p.random(7); l=h*(1.2+1.9*q[0]); l=L/2+.03-x if L/2-x-l<.10 else l; two=q[1]<.16 and h>.13
            for k in range(2 if two else 1):
                hh=h/2 if two else h; zc=z+hh*(k+.5); a=(q[2]-.5)*.10; b=(q[3]-.5)*.09; X=V3((math.cos(a)*math.cos(b),math.sin(a),math.sin(b))); Z=(Z_-X*X.z+Y_*(.10+(q[4]-.5)*.16)).normalized(); Y=Z.cross(X).normalized(); turf(s,(x+l/2,face(x+l/2,zc)+.12+(q[5]-.5)*.05,zc),X,Y,Z,l=l-.006,w=.26,h=hh-.004,m=ST,rough=.030,damp=.25+.35*(1-z/H),moss=s.mo*(.08+.52*q[6]**1.6))
            x+=l
        z+=h
def earth(s,L,H,face):
    n,m=(16,14) if s.pc else (8,7) if s.t!='far' else (1,3); s.sheet(EA,lambda a,b:(L*1.02*(a-.5),face(L*(a-.5),H*b),H*b),n,m,SIZE[EA],(lambda a,b:.5*s.mo*max(0,.3+noise.noise(V3((a*5,b*5,s.off))))) ,lambda a,b:.55*(1-b)+.25)
    if s.t!='far':
        for i in range(6): q=s.p.random(6); x,z=(q[0]-.5)*L*.92,H-.18-.75*q[1]; r=.05+.07*q[2]; rock(s,(x,face(x,z)+r*.35,z),r,moss=s.mo*.5)
def turfs(s,L,H,face,over):
    P=[(-over-.02,-.13),(-over-.045,-.05),(-over*.5,.035),(.22,.055),(.70,.03),(1.10,-.10)]; off=V3((s.off,5,0)); f0=face(0,H); nu=22 if s.pc else 9 if s.t!='far' else 1; sub=3 if s.pc else 1; nv=len(P)-1
    def fn(a,b):
        x=(a-.5)*L*1.04; t=b*nv; i=min(int(t),nv-1); f=t-i; y,z=P[i][0]+(P[i+1][0]-P[i][0])*f,P[i][1]+(P[i+1][1]-P[i][1])*f; e=max(0,1-t/1.6); n=noise.noise(V3((x*3.1,1,0))+off); m=noise.noise(V3((x*9,y*9,2))+off); return (x,f0+y+.035*n*e+.012*m,H+z+(.07*n+.05*noise.noise(V3((x*11,3,0))+off))*e+.018*m)
    s.sheet(EA,fn,nu,nv*sub,SIZE[EA],lambda a,b:min(1,.24+.45*s.mo+.5*noise.noise(V3((a*6,b*4,1))+off)),lambda a,b:.15,span=(L,1.5))
    if s.full:
        for i in range(24 if s.pc else 8): q=s.r.random(5); x=(q[0]-.5)*L; y=-over+.75*q[1]**1.6; s.spray('leaf/sedge' if q[4]<.6 else 'leaf/sedge-dry',(x,f0+y,H+.0),V3(((q[2]-.5)*.7,-.55*(q[1]<.35),1)),X_ if q[3]<.5 else Y_,.16+.20*q[2],int(q[3]*4),wide=.8,sag=.55,n=2 if s.pc else 1)
def hang(s,L,H,face,n):
    """roots let out of the earth, thick ones that dive back in, and hair"""
    if not s.full: s.p.random((n,6)) if n else 0; return
    Q=s.p.random((n,6)) if n else []
    for q in Q:
        x=(q[0]-.5)*L*.95; l=.16+.42*q[1]; r=.006+.013*q[2]**2; P=[]; k=6 if s.pc else 3
        for i in range(k+1): t=i/k; z=H-.05-l*t; X=x+(q[3]-.5)*.30*t+.03*math.sin(t*7+q[4]*6); P.append((X,face(X,z)-.030-.035*math.sin(math.pi*t)*(1+q[5])+.05*t*t,z))
        tube(s,'bark/oak',P,circle(r,5 if s.pc else 3),up=X_,scale=lambda t:1.15-.95*t)
def steps(s,W,H,coarse):
    n=int(round(H/.20)); r=H/n; run=.30
    if s.t=='far': [s.block((0,run*(i+.5)+.3,r*(i+.5)),W*.8,run+.2,r,m=ST,size=1.6) for i in range(0,n,2)]; return
    for i in range(n):
        q=s.p.random(8); k=1 if q[0]<.45 else 2; c=(q[1]-.5)*.3; y=run*i+.16+(q[2]-.5)*.03; w=W-.46
        for j in range(k): a,b=(-w/2,w/2) if k==1 else ((-w/2,c) if j==0 else (c,w/2)); tl=(q[3+j]-.5)*.05; X=V3((1,(q[5+j]-.5)*.05,tl)).normalized(); Z=(Z_-X*X.z-Y_*.03).normalized(); turf(s,((a+b)/2,y+.05,r*(i+1)-r*.55-.012*q[7]),X,Z.cross(X),Z,l=b-a-.012,w=run+.18,h=r*1.1,m=ST,rough=.026,damp=.45,moss=s.mo*.35)
        for e in(-1,1): q=s.p.random(5); X=V3(((q[0]-.5)*.2,1,(q[1]-.5)*.12)).normalized(); Z=(Z_-X*X.z).normalized(); turf(s,(e*(W/2-.13+.02*q[2]),y+.04,r*(i+1)+.0),X,Z.cross(X),Z,l=run+.05+.10*q[3],w=.24,h=.30+.06*q[4],m=ST,rough=.034,damp=.3,moss=s.mo*.6*q[3])
    s.sheet(EA,lambda a,b:(W*(a-.5),run*n*b+.12,H*b-.10+.0),6,6,SIZE[EA],lambda a,b:.5*s.mo,lambda a,b:.4)
    if s.full:
        for i in range(18 if s.pc else 6): q=s.r.random(5); e=1 if q[0]<.5 else -1; t=q[1]; s.spray('leaf/sedge',(e*(W*.5+.10*q[2]),run*n*t+.1,H*t+.02),V3((e*.3,-.2,1)),X_ if q[3]<.5 else Y_,.16+.18*q[2],int(q[3]*4),wide=.8,sag=.5,n=2 if s.pc else 1)
