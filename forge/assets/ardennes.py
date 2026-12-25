"""An Ardennes farm in December 1944: slate rubble, whitewash, slate roofs, and what shelling left of it. For Stand To, never for Aschehafen.
what=barn | house | pigsty | privy | waggon | plough | churn | pump | heap | gate | butt | ladder | pram | case | chair | kmstone. Snow is not in the model: a game lays it on whatever faces the sky."""
from forge.structure import *
from forge.assets.house import iron,ring
from forge.assets.facing import coursed,heads,slated
from forge.assets.drystone import stone
near=lambda s:s.full and getattr(s,'lod',1)<=1.01      # close enough to count the stones: PC, and what a headset shows when you walk up
ROUND=44      # degrees: gentler than this is a curve, sharper is an edge
fine=lambda s,k:max(5,round(k*(1.9 if s.pc else 1.3 if s.full and getattr(s,'lod',1)<1.3 else 1 if s.full else .5)))
ST,QU,LI,SL,TI,CH='stone/slates','stone/hewn','plaster/limewash','roof/slate','timber/weathered','timber/charred'
nz=lambda *p:noise.noise(V3(p))
def rag(s,o,dx,out,W,top,T=.55,holes=(),m=ST,inner=ST,step=.42,base=-.6,flake=None,burnt=0,ends=(True,True),tall=None,corner=(.0,.0)):
    """a rubble wall of real thickness: top(x) gives its height there, holes are (x0,x1,z0,z1). flake(x,z): how far the whitewash has come away, 0 to 1"""
    o,dx,out=V3(o),V3(dx).normalized(),V3(out).normalized(); far=s.t=='far'; step=step*(2.6 if far else s.lod); hol=[h for h in holes]
    X=sorted({0.,float(W)}|{float(e) for h in hol for e in h[:2]}); XX=[]
    for a,b in zip(X,X[1:]): n=max(1,round((b-a)/step)); XX+=[a+(b-a)*i/n for i in range(n)]
    XX.append(float(W)); sd=s.off
    def P(x,z,side):
        k=1 if s.pc else .8; b=(.05*nz(x*1.3+sd,z*1.3,side*4)+.028*nz(x*3.7,z*3.7+sd,side))*k; b+=.07*max(0,1-z/1.2); return o+dx*x+V3((0,0,z))+out*((b if side>0 else -T-b))
    U=lambda x,z:(x/2.5+sd%7,z/2.5)
    def quad(mat,a,b,c,d,ua,ub,uc,ud,fl=0,dp=0,bare=False): 
        if bare and mat==ST: mat='plaster/rough' if not getattr(s,'game',0) else 'stone/mortar'
        if not getattr(s,'game',0) and mat==LI: mat,fl=((ST if not bare else 'plaster/rough') if (sum(fl)/4 if fl else 0)>.52 else LI),0      # where the game's surface blends whitewash into stone, the shelf changes from one to the other
        s.add(mat,[a,b,c,d],[(0,1,2,3)],[ua,ub,uc,ud],rnd=.5,moss=fl,damp=dp)
    for x0,x1 in zip(XX,XX[1:]):
        xm=(x0+x1)/2; h=[q for q in hol if q[0]-.001<=x0 and x1<=q[1]+.001]; t0,t1=top(x0),top(x1); cuts=[(base,None)]
        spans=[]; z=base
        for q in sorted(h,key=lambda q:q[2]):
            if q[2]>=min(t0,t1): continue
            spans.append((z,q[2],q[2],0,1)); z=q[3]
        if z<max(t0,t1): spans.append((z,t0,t1,1,0) if z<min(t0,t1)-.02 else (z,max(z,t0),max(z,t1),1,0))
        for a,b0,b1,capt,_ in spans:
            n=max(1,round((max(b0,b1)-a)/(step*(1.15 if s.full else 1))))
            for i in range(n):
                za0,za1=a+(b0-a)*i/n,a+(b1-a)*i/n; zb0,zb1=a+(b0-a)*(i+1)/n,a+(b1-a)*(i+1)/n
                for side,mt in((1,m),(-1,inner)):
                    q=[P(x0,za0,side),P(x1,za1,side),P(x1,zb1,side),P(x0,zb0,side)]; u=[U(x0,za0),U(x1,za1),U(x1,zb1),U(x0,zb0)]
                    f=[flake(x,z_) if flake and side>0 else 0 for x,z_ in((x0,za0),(x1,za1),(x1,zb1),(x0,zb0))]; d=[max(0,.8-z_*.6)*.8+burnt*.7*max(0,min(1,z_/2.6-.3+.5*nz(x,z_,sd))) for x,z_ in((x0,za0),(x1,za1),(x1,zb1),(x0,zb0))]
                    if side<0: q=q[::-1];u=u[::-1];f=f[::-1];d=d[::-1]
                    quad(mt,*q,*u,f,d,bare=side>0 and near(s) and T>.3)
            zt0,zt1=b0,b1   # the top of this piece: a wall head, or a sill
            q=[P(x0,zt0,1),P(x1,zt1,1),P(x1,zt1,-1),P(x0,zt0,-1)]; quad(ST,*q,(x0/2.5,0),(x1/2.5,0),(x1/2.5,T/2.5),(x0/2.5,T/2.5))
            if a>base+.01: q=[P(x0,a,-1),P(x1,a,-1),P(x1,a,1),P(x0,a,1)]; quad(ST,*q,(x0/2.5,0),(x1/2.5,0),(x1/2.5,T/2.5),(x0/2.5,T/2.5),0,.5)
    def jamb(x,z0,z1,sg):
        if z1-z0<.03: return
        n=max(1,round((z1-z0)/(step*1.3)))
        for i in range(n):
            a,b=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; q=[P(x,a,1),P(x,a,-1),P(x,b,-1),P(x,b,1)]; u=[(0,a/2.5),(T/2.5,a/2.5),(T/2.5,b/2.5),(0,b/2.5)]
            if sg<0: q,u=q[::-1],u[::-1]
            quad(QU if near(s) else ST,*q,*u,0,.2)
    if ends[0]: jamb(0,base,top(0),-1)
    if ends[1]: jamb(W,base,top(W),1)
    for h in hol: jamb(h[0],h[2],min(h[3],top(h[0])),1); jamb(h[1],h[2],min(h[3],top(h[1])),-1)
    if s.full and T>.3:
        sd_=int(abs(o.x)*131+abs(o.y)*17+dx.x*5+dx.y*3+W*7)&65535; heads(s,P,dx,out,W,top,T,max(top(W*i/20) for i in range(21)) if tall is None else tall,sd_,step=.26 if near(s) else .5)
        if near(s): coursed(s,P,out,W,top,hol,(lambda x,z:(not flake or flake(x,z)>.52) and corner[0]<x<W-corner[1]),burnt=burnt,seed=sd_)
    return P
def squared(s,c,X,a,b,h,m,rough=.26):
    """a stone a mason has squared: flat faces, edges knocked, the same in every version"""
    if s.full and not near(s): return s.block(c,a,b,h,m=m,rough=0,k=1)      # seen from across a field
    X=V3(X); Z=V3((0,0,1)); stone(s,c,X,Z.cross(X),Z,a,b,h,m,rough=rough)
def quoins(s,x,y,z1,sx,sy,m=QU,z0=-.1):
    """long and short dressed stones up a corner. sx,sy: which way is out"""
    if s.t=='far': return
    z=z0; i=0; q=s.p.random((40,3))
    while z<z1-.12:
        h=.24+.10*q[i%40,0]; a,b=(.56,.30) if i%2 else (.30,.56); a*=.88+.25*q[i%40,1]; b*=.88+.25*q[i%40,2]; squared(s,(x-sx*(a/2-.045),y-sy*(b/2-.045),z+h/2),V3((1,.012*(q[i%40,1]-.5),0)).normalized(),a,b,h-.012,m); z+=h; i+=1
def dressed(s,c,X,Y,Z,w,h,d,m=QU,size=2.5):
    """a squared stone in any position: X along, Y out, Z up"""
    c,X,Y,Z=V3(c),V3(X)*w/2,V3(Y)*d/2,V3(Z)*h/2; o=s.r.random(2)*3
    for a,b,n,la,lb in((X,Z,Y,w,h),(-X,Z,-Y,w,h),(-Y,Z,X,d,h),(Y,Z,-X,d,h),(X,Y,-Z,w,d),(X,-Y,Z,w,d)):
        V=[c+n-a-b,c+n+a-b,c+n+a+b,c+n-a+b]; f=(0,1,2,3) if (V[1]-V[0]).cross(V[2]-V[0]).dot(n)>0 else (3,2,1,0); u=[(o[0],o[1]),(o[0]+la/size,o[1]),(o[0]+la/size,o[1]+lb/size),(o[0],o[1]+lb/size)]; s.add(m,V,[f],[u[i] for i in f])
def surround(s,P,x0,x1,z0,z1,out,sill=True,m=QU):
    if s.t=='far': return
    O=V3(out); X=(P(1,1,1)-P(0,1,1)); X-=O*X.dot(O); X.z=0; X.normalize(); Z=V3((0,0,1)); B=lambda x,z,w,h,d:dressed(s,P(x,z,1)+O*.012,X,O,Z,w,h,d,m)
    B((x0+x1)/2,z1+.11,x1-x0+.44,.22,.16); sill and B((x0+x1)/2,z0-.06,x1-x0+.24,.13,.24); z=z0; i=0
    while z<z1-.03: h=min(z1-z,.34 if i%2 else .26); w=.20 if i%2 else .12; [B(x+sg*w/2,z+h/2,w,h-.015,.15) for x,sg in((x0,-1),(x1,1))]; z+=h; i+=1
def planks(s,A,B,H,out,m=TI,w=.16,gone=0,bat=2,th=.03,dy=0):
    """a boarded leaf from A to B along the foot, H high"""
    A,B,out=V3(A),V3(B),V3(out).normalized(); L=(B-A).length; d=(B-A)/L; n=max(1,round(L/(w*s.lod if s.full else .5))); up=V3((0,0,1)); q=s.p.random((n,3)) if n else []
    for i in range(n):
        if q[i,0]<gone: continue
        c=A+d*L*(i+.5)/n; short=.35*q[i,2] if q[i,1]<gone*1.4 else 0; s.beam(c+up*.01,c+up*(H-short*H+.02*q[i,2]),L/n-.008,th,m,up=out,ch=.003,segs=1,damp=.4)
    if s.t!='far':
        for k in range(bat): z=H*(k+.5)/bat; s.beam(A+out*(th*.5+.014)+up*z,B+out*(th*.5+.014)+up*(z+.02*(k%2)),.12,.028,m,up=out,ch=.003,segs=1)
def slates(s,surf,U0,U1,V0,V1,cu,cv,keep,m=SL,under=True,size=5.6,lift=.05):
    """slates laid in cells, so that a hole has a ragged edge. surf(u,v): u metres along, v metres up the slope. keep(u,v): is it still there"""
    if near(s): 
        slated(s,surf,U0,U1,V0,V1,keep,seed=int(abs(surf(U0,V0).y)*100+U1*10+(surf(U0,V0).y>0)*7)); m=None
    k=s.lod**.8 if s.full else 2.2; nu,nv=max(2,round((U1-U0)/(cu*k))),max(2,round((V1-V0)/(cv*k))); n=(surf(U1,V0)-surf(U0,V0)).cross(surf(U0,V1)-surf(U0,V0)).normalized(); n=n if n.z>0 else -n; right=(surf(U1,V0)-surf(U0,V0)).cross(surf(U0,V1)-surf(U0,V0)).z>0
    for j in range(nv):
        for i in range(nu):
            a,b,c,d=U0+(U1-U0)*i/nu,U0+(U1-U0)*(i+1)/nu,V0+(V1-V0)*j/nv,V0+(V1-V0)*(j+1)/nv; um,vm=(a+b)/2,(c+d)/2
            if not keep(um,vm): continue
            r=s.r.random(4)*.014 if s.full else [0]*4; e=[(.0,0) if keep(um+(q if ax==0 else 0),vm+(q if ax else 0)) else (.12,0) for ax,q in((0,-(b-a)),(0,(b-a)))]
            a_,b_=a+(e[0][0]*s.r.random()*2 if s.full else 0),b-(e[1][0]*s.r.random()*2 if s.full else 0)
            Q=[surf(a_,c)+n*(lift+.02+r[0]),surf(b_,c)+n*(lift+.02+r[1]),surf(b_,d+.03)+n*(lift+r[2]*.4),surf(a_,d+.03)+n*(lift+r[3]*.4)]; u=[(a_/size+s.off,c/size),(b_/size+s.off,c/size),(b_/size+s.off,d/size),(a_/size+s.off,d/size)]
            m and s.add(m,Q if right else Q[::-1],[(0,1,2,3)],u if right else u[::-1],rnd=.42+.2*s.r.random())
            if under: Q=[surf(a_,c),surf(b_,c),surf(b_,d),surf(a_,d)]; w=[(a_/2,c/2),(b_/2,c/2),(b_/2,d/2),(a_/2,d/2)]; s.add(TI,Q[::-1] if right else Q,[(0,1,2,3)],w[::-1] if right else w,rnd=.3,damp=.5)
def rubble(s,spots,m=QU,lo=.14,hi=.42):
    for x,y,z in spots: a=lo+(hi-lo)*s.r.random()**1.6; s.block((x,y,z+a*.18),a*1.35,a*(.8+.4*s.r.random()),a*.62,m=m,rough=.05,rot=s.r.random()*3,k=2)
def heapy(s,cx,cy,R,H,m,n=10,seed=0,sq=1.,top=None,size=2.):
    """a mound that dies away into the ground"""
    n=n*2 if s.pc else n if s.full else max(5,n//2)
    f=lambda u,v:(lambda r,a:V3((cx+math.cos(a)*r*R*(1+.22*nz(math.cos(a)*1.3+seed,math.sin(a)*1.3,2)),cy+math.sin(a)*r*R*sq*(1+.22*nz(math.sin(a)+seed,3,math.cos(a))),-.15+(H+.15)*(1-r**1.7)*(1+.35*nz(math.cos(a)*r*2.4+seed,math.sin(a)*r*2.4,5))-.12*(r>.98))))(v,u*2*math.pi)
    s.sheet(m,f,int(n*1.6),n,size,None,lambda u,v:.5,flip=True,span=(R*6,R),rnd=.4)
def tube(s,a,b,R,m='iron/forged',k=8,R2=None,ends=True,size=.6):
    a,b=V3(a),V3(b); d=(b-a).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); k=fine(s,k); R2=R if R2 is None else R2; L=(b-a).length; V=[];F=[];U=[]
    c=lambda i:x*math.cos(2*math.pi*i/k)+y*math.sin(2*math.pi*i/k)
    V=[a+c(i)*R for i in range(k)]+[b+c(i)*R2 for i in range(k)]; N=[c(i) for i in range(k)]*2
    for i in range(k): j=(i+1)%k; F.append((i,j,k+j,k+i)); U+=[(i*6.28*R/k/size,0),((i+1)*6.28*R/k/size,0),((i+1)*6.28*R/k/size,L/size),(i*6.28*R/k/size,L/size)]
    s.add(m,V,F,U,rnd=.4)
    if ends:
        for P,fl in((V[:k],1),(V[k:],0)): f=tuple(range(k)); s.add(m,P,[f[::-1] if fl else f],[(.1*math.cos(i),.1*math.sin(i)) for i in range(k)],rnd=.4)
def turned(s,prof,c=(0,0,0),m='iron/forged',k=12,size=.8,sm=1):
    k=fine(s,k); c=V3(c)
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        V=[];F=[];U=[]
        for i in range(k): a=2*math.pi*i/k; V+=[c+V3((math.cos(a)*r0,math.sin(a)*r0,z0)),c+V3((math.cos(a)*r1,math.sin(a)*r1,z1))]
        for i in range(k): j=(i+1)%k; F.append((2*i,2*j,2*j+1,2*i+1)); U+=[(i*r0*6.28/k/size,z0/size),((i+1)*r0*6.28/k/size,z0/size),((i+1)*r1*6.28/k/size,(z1+abs(r1-r0))/size),(i*r1*6.28/k/size,(z1+abs(r1-r0))/size)]
        s.add(m,V,F,U,rnd=.4)
def wheel(s,c,R,yaw=0,lean=0,n=12,m=TI,sunk=0):
    """a farm wheel: hub, spokes, felloes, iron tyre"""
    C=V3(c); ax=Matrix.Rotation(math.radians(yaw),3,'Z')@(Matrix.Rotation(math.radians(lean),3,'Y')@V3((1,0,0))); u=ax.cross(V3((0,1,0)) if abs(ax.y)<.9 else V3((1,0,0))).normalized(); v=ax.cross(u); q=lambda a,r:C+(u*math.cos(a)+v*math.sin(a))*r; k=fine(s,16)
    for i in range(k): a,b=2*math.pi*i/k,2*math.pi*(i+1)/k; s.beam(q(a,R-.045),q(b,R-.045),.07,.09,m,up=ax,ch=0,segs=1,ends=False,damp=.4)
    if s.t!='far':
        for i in range(k): a,b=2*math.pi*i/k,2*math.pi*(i+1)/k; s.beam(q(a,R+.006),q(b,R+.006),.074,.012,'iron/forged',up=ax,ch=0,segs=1,ends=False)
        for i in range(n): a=2*math.pi*(i+.3)/n; s.beam(q(a,.07),q(a,R-.08),.035,.05,m,up=ax,ch=0,segs=1,ends=False)
        tube(s,C-ax*.14,C+ax*.14,.095,m,8,size=1.)
def _barn(s,W=11.2,D=8.6,eave=3.1,rise=3.5,**o):
    x0,y0=-W/2,-D/2; n=lambda x,a=1.:nz(x*a+s.off,s.off*.3,1); T=.55; ridge=eave+rise
    west=lambda y:eave+rise*(1-abs(y-D/2)/(D/2))+.10*n(y,3)           # the gable still stands
    east=lambda y:max(.75,2.9-1.5*(y/D)**.7*1.35+.5*n(y,1.3)+.16*n(y,4)) # y runs from the back to the front: it falls away towards the hill
    north=lambda x:(eave-.05 if x<7.4 else eave-.05-(x-7.4)*.22)+.09*n(x,2.6); south=lambda x:(eave-.05+.05*n(x,3) if x<3.0 else eave-.4-(x-3)*1.2 if x<3.7 else .95+.45*n(x,1.1)+.18*n(x,3.6)-(x-W)*.03)
    door=(3.7,7.9,-1.,9.)
    rag(s,(x0,y0,0),(1,0,0),(0,-1,0),W,south,T,[door,(1.35,1.62,1.05,2.0)],burnt=.8,corner=(.42,.42))
    P=rag(s,(-x0,-y0,0),(-1,0,0),(0,1,0),W,lambda x:north(W-x),T,[(6.9,7.15,1.3,2.1),(3.3,3.55,1.3,2.1)],burnt=.6,corner=(.42,.42))
    rag(s,(x0,-y0,0),(0,-1,0),(-1,0,0),D,west,T,[(3.9,4.75,3.3,4.45),(1.6,1.85,1.2,2.),(6.7,6.95,1.2,2.)],burnt=.5,tall=0,corner=(.42,.42))
    rag(s,(-x0,y0,0),(0,1,0),(1,0,0),D,lambda y:east(D-y),T,burnt=.9,corner=(.2,.42))
    quoins(s,x0,y0,eave-.2,-1,-1); quoins(s,x0,-y0,eave-.2,-1,1); quoins(s,-x0,-y0,2.3,1,1); quoins(s,-x0,y0,.8,1,-1); quoins(s,x0+3.7,y0,2.0,1,-1)
    # the loft door in the gable, and its hoist beam
    s.beam((x0-.75,0.,5.15),(x0+1.2,0.,5.15),.18,.22,TI,segs=2); planks(s,(x0+.12,.42,3.3),(x0+.12,-.42,3.3),1.1,(-1,0,0),gone=.25)
    # roof: slated over the west end, bare rafters in the middle, sky at the east
    hw=D/2; sl=math.hypot(hw,rise); e=.35; edge=lambda sd,v:(4.4 if sd<0 else 5.9)+1.1*nz(v*.55+s.off,sd*3,2)+.45*nz(v*1.9,sd,s.off)
    for sd in(-1,1):
        surf=lambda u,v,sd=sd:V3((x0-.30+u,sd*(hw+e)*(1-v/(sl+e)),eave-.18+(rise+.33)*v/(sl+e)-.10*math.sin(math.pi*min(1,u/7))))
        hole=lambda u,v,sd=sd:nz(u*.75+s.off*2,v*.75,sd*7)+.35*nz(u*2.4,v*2.4,sd)
        slates(s,surf,0,7.6,0,sl+e,.42,.40,lambda u,v,sd=sd,hole=hole:u<edge(sd,v) and hole(u,v)<.36)
        for i in range(13 if s.full else 7):      # rafters
            u=.35+i*(.82 if s.full else 1.6); br=s.p.random(4)
            if u>W+.2: break
            top_=1. if u<6.6 else (.62-.36*br[0] if br[1]<.8 else 0); 
            if u>8.6 and br[2]<.45 or top_<.2: continue
            a,b=surf(u,.05),surf(u,(sl+e)*top_); a.z-=.09;b.z-=.09; b+=V3((s.j(.05),0,-.25*(u>6.6)*br[3])); s.beam(a,b,.10,.14,CH if u>4.2 else TI,up=(1,0,0),segs=2,warp=.012)
        if s.full:
            for j in range(15):      # battens, sticking out raggedly past the last slates
                v=.25+j*.36; u1=edge(sd,v)+.25+1.1*s.r.random()
                if v<sl: a,b=surf(.05,v),surf(u1,v); s.beam(a+V3((0,0,.0)),b+V3((0,0,s.j(.05))),.05,.028,TI if j%3 else CH,up=surf(1,1)-surf(1,0),segs=1,ch=0)
    s.beam((x0-.25,0,ridge+.0),(x0+7.3,0,ridge-.12),.16,.20,CH,segs=3,warp=.02)      # ridge piece, burnt off short
    for i,(x,k) in enumerate(((x0+3.6,0),(x0+6.9,1))):      # trusses
        z=eave-.12; s.beam((x,-hw+.2,z),(x,hw-.2,z-.05*k),.22,.26,CH if k else TI,segs=3); s.beam((x,0,z),(x+.03,0,ridge-.15),.16,.16,CH if k else TI)
        for sg in(-1,1): s.beam((x,sg*(hw-.45),z+.1),(x,sg*.1,ridge-.25),.17,.20,CH if k else TI,segs=2); s.t!='far' and s.beam((x,sg*.08,z+.9),(x,sg*hw*.45,z+rise*.46),.11,.12,CH,segs=1)
    # what came down
    s.beam((2.1,-1.1,.15),(4.9,2.3,1.75),.20,.24,CH,segs=3,warp=.03); s.beam((1.0,-3.2,.12),(5.5,-2.1,.5),.18,.2,CH,segs=2); s.beam((3.3,3.2,.2),(4.7,-2.6,1.25),.13,.16,CH,segs=2); s.beam((-.8,1.6,.1),(2.6,3.4,2.3),.13,.15,CH); s.beam((5.9,-4.9,.1),(4.7,-3.2,1.35),.14,.16,CH)
    s.beam((x0+3.55,y0+.27,-.3),(x0+3.62,y0+.27,2.95),.24,.24,TI,segs=2); s.beam((x0+3.3,y0+.27,3.02),(x0+6.4,y0+.18,2.42),.30,.28,CH,segs=3,warp=.02)      # the door lintel, one end fallen
    if s.full: planks(s,(x0+3.45,y0-.1,.1),(x0+2.0,y0-.62,.1),2.75,(-.33,-1,0),w=.2,gone=.12,bat=3); [s.beam((3.6+s.j(2.),s.j(3.4),.1+.35*s.r.random()),(3.6+s.j(2.2),s.j(3.6),.1+.5*s.r.random()),.09,.05,CH,segs=1,ch=0) for _ in range(12)]
    if s.full or s.t=='hit':
        q=s.p.random((46,3)); rubble(s,[(W/2-1.6*a**1.5+2.1*b*(i%2)-.3,-hw+D*c*.9,.05+.25*(1-b)*(i%3==0)) for i,(a,b,c) in enumerate(q[:26])]); rubble(s,[(-.2+5*a,-hw-1.5*b+.2,.02) for a,b,c in q[26:]],hi=.36)
        heapy(s,4.3,-.6,2.6,.55,'ground/ash',8,3,1.25); heapy(s,-2.6,1.4,2.2,.75,'roof/thatch',8,9,1.1,size=1.4)      # ash and slates; old hay at the dry end
        for i in range(34): a,b,c=s.r.random(3); s.block((1.5+4.6*a,-3.4+6.6*b,.35*(1-abs(a-.6))+.12*c),.26,.19,.018,m=SL,size=5.6,rough=.004,rot=c*3,k=1)
def farmwin(s,P,x0,x1,z0,z1,out,dx,mode,rm=0):
    out,dx=V3(out),V3(dx); surround(s,P,x0,x1,z0,z1,out); g=lambda x,z,d:P(x,z,1)*0+BASE(P,x,z,out)+out*d; w=x1-x0
    s.add('glass/dark',[g(x0,z0,-.24),g(x1,z0,-.24),g(x1,z1,-.24),g(x0,z1,-.24)],[(0,1,2,3)],[(5,0),(5+w,0),(5+w,1),(5,1)],rnd=.5)
    if s.t=='far': return
    F=lambda a,b,W=.05:s.beam(g(*a,-.2),g(*b,-.2),W,.05,'timber/silver',up=out,ch=0,segs=1); broken=mode=='blown'
    F((x0+.03,z0),(x0+.03,z1),.07);F((x1-.03,z0),(x1-.03,z1),.07);F((x0,z0+.03),(x1,z0+.03),.07);F((x0,z1-.03),(x1,z1-.03),.07); broken or (F(((x0+x1)/2,z0),((x0+x1)/2,z1)),F((x0,z0+(z1-z0)*.62),(x1,z0+(z1-z0)*.62),.035))
    H=z1-z0+.04
    if mode=='shut':
        for sg,x in((1,x0),(-1,x1)): planks(s,g(x+sg*.01,z0-.02,.03),g(x+sg*(w/2-.01),z0-.02,.03),H,out,m='timber/shutter',w=.13)
    else:
        q=s.p.random(4)
        for sg,x,k in((-1,x0,q[0]),(1,x1,q[1])):
            if k<(.45 if broken else .06): continue
            sw=.03+.25*(q[2] if sg>0 else q[3])*(1 if broken else .5); dz=-.12*(k<.6 and broken); planks(s,g(x+sg*.05,z0-.02+dz,.06),g(x+sg*(.05+w/2),z0-.02+dz*2.2,.06+sw),H,out,m='timber/shutter',w=.13,gone=.12*broken)
BASE=lambda P,x,z,out:P.o+P.dx*x+V3((0,0,z))
def _house(s,W=11.6,D=7.0,eave=4.35,rise=3.1,**o):
    x0,y0=-W/2,-D/2; T=.55; n=lambda x,a=1.:nz(x*a+s.off,s.off*.7,4)
    class PP:      # rag's point function, with its frame, for the windows
        def __init__(p,f,oo,dx): p.f,p.o,p.dx=f,V3(oo),V3(dx)
        def __call__(p,*a): return p.f(*a)
    lo,hi=(1.0,2.12),(2.95,3.85); fw=[(1.0,1.95,*lo),(3.05,4.0,*lo),(5.35,6.4,-.05,2.12),(7.7,8.65,*lo),(9.7,10.6,*lo),(1.1,1.85,*hi),(3.15,3.9,*hi),(5.5,6.25,*hi),(7.8,8.55,*hi),(9.75,10.5,*hi)]
    hit=lambda x,z:max(0,1-math.hypot((x-9.6)/2.3,(z-3.9)/1.9))      # a shell came in high on the right
    fl=lambda x,z:min(1,max(0,.50-.32*z+.35*(z<.8)+.55*nz(x*.7+s.off,z*.7,3)+.3*nz(x*2.1,z*2.1,5)+1.3*hit(x,z)+.25*max(0,1-(W-x)/.6)+.25*max(0,1-x/.6)))
    front=lambda x:eave+.03*n(x,2) if x<8.9 else eave-.15-.55*min(1,(x-8.9)/.8)+.32*n(x,1.9)*(x<11)
    P=PP(rag(s,(x0,y0,0),(1,0,0),(0,-1,0),W,front,T,fw,m=LI,flake=fl,corner=(.45,.45)),(x0,y0,0),(1,0,0)); [farmwin(s,P,*w,(0,-1,0),(1,0,0),k) for w,k in zip([w for i,w in enumerate(fw) if i!=2],('open','shut','blown','blown','open','shut','open','blown','blown'))]
    d=fw[2]; surround(s,P,d[0],d[1],-.05,d[3],V3((0,-1,0)),False); s.block((x0+(d[0]+d[1])/2,y0-.45,-.03),1.7,.7,.26,m=QU,rough=.012); s.block((x0+(d[0]+d[1])/2,y0-.95,-.16),1.9,.6,.24,m=QU,rough=.012)
    s.add('glass/dark',[V3((x0+d[0],y0+.5,-.05)),V3((x0+d[1],y0+.5,-.05)),V3((x0+d[1],y0+.5,d[3])),V3((x0+d[0],y0+.5,d[3]))],[(0,1,2,3)],[(5,0),(6,0),(6,2),(5,2)],rnd=.5); planks(s,(x0+d[0]+.04,y0+.22,.04),(x0+d[0]+.62,y0+.80,.04),2.0,(1,-1,0),m='timber/shutter',w=.15,bat=2)      # the door stands open
    gab=lambda y:eave+rise*(1-abs(y-D/2)/(D/2))+.04*n(y,3); fg=lambda y,z:min(1,max(0,.45-.12*z+.6*nz(y*.6+s.off,z*.6,9)+.3*nz(y*2,z*2,8))); egab=lambda y:min(gab(y),3.7+.5*n(y,1.4)+max(0,(y-2.6))*.95)
    for a,dx,ou,tp,h,mode in(((x0,-y0,0),(0,-1,0),(-1,0,0),gab,[(1.1,1.95,*lo),(4.9,5.75,*lo),(3.1,3.75,4.75,5.55)],('shut','open','open')),((-x0,y0,0),(0,1,0),(1,0,0),egab,[(4.6,5.5,*lo)],('blown',))):
        Q=PP(rag(s,a,dx,ou,D,tp,T,h,m=LI,flake=fg,tall=0 if a[0]<0 else 5.2,corner=(.45,.45)),a,dx); [farmwin(s,Q,*w,ou,dx,k) for w,k in zip(h,mode)]
    bk=[(2.,2.8,*lo),(6.,6.8,*lo),(9.,9.8,*lo)]; Q=PP(rag(s,(-x0,-y0,0),(-1,0,0),(0,1,0),W,lambda x:eave+.03*n(x,2),T,bk,m=LI,flake=fg,corner=(.45,.45)),(-x0,-y0,0),(-1,0,0)); [farmwin(s,Q,*w,(0,1,0),(-1,0,0),'shut') for w in bk]
    for a,b,h in((x0,y0,eave),(-x0,y0,2.7),(x0,-y0,eave),(-x0,-y0,eave)): quoins(s,a,b,h-.1,1 if a>0 else -1,1 if b>0 else -1)
    hw=D/2; sl=math.hypot(hw,rise); e=.32; ridge=eave+rise
    for sd in(-1,1):
        surf=lambda u,v,sd=sd:V3((x0-.22+u,sd*(hw+e)*(1-v/(sl+e)),eave-.10+(rise+.26)*v/(sl+e)-.07*math.sin(math.pi*min(1,max(0,u/W)))-.05*nz(u*.5+s.off,v*.4,sd)))
        c=(9.7,1.6,2.5,1.9) if sd<0 else (10.4,3.2,1.7,1.5); keep=lambda u,v,c=c,sd=sd:math.hypot((u-c[0])/c[2],(v-c[1])/c[3])+.45*nz(u*.9+s.off,v*.9,sd)+.22*nz(u*3,v*3,sd)>1 and nz(u*2.3+9,v*2.3,s.off)<.52
        slates(s,surf,0,W+.44,0,sl+e,.42,.40,keep)
        for i in range(15 if s.full else 6):
            u=.4+i*(.79 if s.full else 2.); q=s.p.random(3); near=abs(u-c[0])<c[2]*.95
            if near and q[0]<.4: 
                a,b=surf(u,(sl+e)*.98),surf(u,c[1]+c[3]*(.2+.6*q[1])); a.z-=.09; b.z-=.12+.2*q[2]; s.beam(a,b,.10,.13,CH,up=(1,0,0)); continue
            a,b=surf(u,.05),surf(u,sl+e); a.z-=.09;b.z-=.09; s.beam(a,b,.10,.13,CH if near else TI,up=(1,0,0),segs=2)
        if s.full:
            for j in range(12):
                v=.3+j*.38
                if abs(v-c[1])<c[3]*1.05: s.beam(surf(c[0]-c[2]*(.6+.5*s.r.random()),v),surf(min(W+.4,c[0]+c[2]*(.2+.9*s.r.random())),v)+V3((0,0,-.12*s.r.random())),.05,.028,TI,up=surf(1,1)-surf(1,0),segs=1,ch=0)
    for i in range(12 if s.full else 3):      # ridge tiles
        a=x0-.22+(W+.44)*i/(12 if s.full else 3); b=a+(W+.44)/(12 if s.full else 3)
        if b<x0+9.4 or i==11: z=lambda x:ridge+.20-.07*math.sin(math.pi*min(1,max(0,(x-x0)/W))); [s.beam((a,sg*.09,z(a)),(b+.03,sg*.09,z(b)),.22,.03,SL,up=(0,sg*.7,.7),segs=1,ch=0) for sg in(-1,1)]
    for x,h,w in((x0+.55,1.25,.95),(x0+7.6,.9,.8)):      # chimneys, one short of its pots
        s.block((x,.05,ridge-.1+h/2-.35),w,.72,h+.7,m=QU,rough=.012,k=3); s.block((x,.05,ridge-.1+h+.05),w*1.14,.84,.14,m=QU,rough=.015); 
        for k in((-.2,.2) if h>1 else (-.18,)): turned(s,[(.10,0),(.12,.05),(.10,.10),(.09,.36),(.11,.40),(.08,.40),(.07,.1)],(x+k,.05,ridge+h+.02),'timber/shutter' if 0 else 'stone/field',10)
    if s.full: 
        for i in range(4): s.beam((x0+.2,-.1,eave+.02),(x0+.2,-.1,eave+.02+.01),.01,.01,TI,ch=0,segs=1) if 0 else None
        s.beam((x0+.4,0,eave-.05),(-x0-.4,0,eave-.05),.2,.24,TI,segs=2); [s.beam((x0+1.2+i*1.15,y0+.4,eave-.12),(x0+1.2+i*1.15,-y0-.4,eave-.12),.13,.17,TI if i<7 else CH,up=(1,0,0),segs=1) for i in range(9)]
        q=s.p.random((26,3)); rubble(s,[(3.4+2.9*a,y0-.3-1.9*b**1.4,.02+.16*(1-b)) for a,b,c in q],hi=.40)
        for i in range(30): a,b,c=s.r.random(3); s.block((1.8+4.6*a,y0-.4-2.1*b,.03+.02*c),.27,.19,.016,m=SL,size=5.6,rough=.004,rot=c*3,k=1)
        s.beam((4.0,y0-1.9,-.30),(5.3,y0-.35,.95),.10,.14,CH); s.beam((2.6,y0-1.3,-.22),(5.2,y0-1.7,-.14),.10,.13,CH); planks(s,(3.2,y0-.62,-.30),(3.65,y0-.56,-.30),1.05,(.1,-1,.35),m='timber/shutter',w=.13)      # it came off its hinge and leans where it fell; the ground is lower here than the floor
    # a lean-to against the west gable, for wood and tools
    with s.at((x0-1.25,.7,0)):
        lw,ld=2.5,3.6; rag(s,(-lw/2,-ld/2,0),(1,0,0),(0,-1,0),lw,lambda x:1.75+.36*x,.35,[(.9,1.75,-.1,1.75)]); rag(s,(-lw/2,ld/2,0),(0,-1,0),(-1,0,0),ld,lambda y:1.75,.35); rag(s,(lw/2,ld/2,0),(-1,0,0),(0,1,0),lw,lambda x:1.75+.36*(lw-x),.35)
        sf=lambda u,v:V3((-lw/2-.25+v*.94,-ld/2-.2+u,1.72+.36*v)); slates(s,sf,0,ld+.4,0,2.9,.4,.4,lambda u,v:nz(u*1.3+4,v*1.3,s.off)<.42); [s.beam(sf(.3+i*.8,0)-V3((0,0,.08)),sf(.3+i*.8,2.9)-V3((0,0,.08)),.08,.11,TI,up=(0,1,0),segs=1) for i in range(5)]
        planks(s,(-lw/2+.92,-ld/2+.1,.05),(-lw/2+1.72,-ld/2+.1,.05),1.65,(0,-1,0),w=.14)
def _pigsty(s,W=4.4,D=2.5,**o):
    x0,y0=-W/2,-D/2; H=1.35; n=lambda x:.05*nz(x*2+s.off,1,1); rag(s,(x0,y0,0),(1,0,0),(0,-1,0),W,lambda x:H+n(x),.35,[(.6,1.2,-.1,1.),(2.9,3.5,-.1,1.)]); rag(s,(-x0,-y0,0),(-1,0,0),(0,1,0),W,lambda x:H+.75+n(x),.35)
    for x,d,ou in((x0,(0,-1,0),(-1,0,0)),(-x0,(0,1,0),(1,0,0))): f=x<0; rag(s,(x,-y0 if f else y0,0),d,ou,D,(lambda y:H+.75-.30*y) if f else (lambda y:H+.30*y),.35)
    sf=lambda u,v:V3((x0-.2+u,y0-.3+v*.957,H-.06+.29*v-.05*math.sin(u*.8))); slates(s,sf,0,W+.4,0,3.25,.4,.4,lambda u,v:nz(u*1.1+7,v*1.1,s.off)<.40); [s.beam(sf(.3+i*.75,0)-V3((0,0,.07)),sf(.3+i*.75,3.2)-V3((0,0,.07)),.09,.11,TI,up=(1,0,0),segs=1) for i in range(6)]
    planks(s,(x0+.62,y0+.05,.02),(x0+1.18,y0+.05,.02),.95,(0,-1,0),w=.14); planks(s,(x0+3.5,y0-.03,.0),(x0+3.65,y0-.58,.0),.95,(1,0,0),w=.14)
    for a,b,L in(((x0,y0-1.9),(0,1,0),1.7),((-x0,y0-1.9),(0,1,0),1.7),((0,y0-1.9),(0,1,0),1.7)): rag(s,(a[0],a[1],0),b,(1,0,0),L,lambda x:.85+n(x*3),.28)
    rag(s,(x0,y0-1.9,0),(1,0,0),(0,-1,0),W,lambda x:.82+n(x),.28,[(1.1,1.8,-.1,2),(3.2,3.8,-.1,2)])
def _privy(s,**o):
    W,D,H=1.15,1.2,2.0
    for x in(-W/2,W/2):
        for y in(-D/2,D/2): s.beam((x,y,-.3),(x,y,H+(.25 if y>0 else 0)),.09,.09,TI)
    planks(s,(-W/2,D/2,0),(W/2,D/2,0),H+.25,(0,1,0)); planks(s,(-W/2,-D/2,0),(-W/2,D/2,0),H+.08,(-1,0,0),gone=.06); planks(s,(W/2,D/2,0),(W/2,-D/2,0),H+.08,(1,0,0)); planks(s,(-W/2,-D/2,.05),(-W/2+.45,-D/2-.72,.05),H-.12,(-1,-.6,0),bat=3)
    sf=lambda u,v:V3((-W/2-.15+u,-D/2-.2+v,H+.05+.2*v)); slates(s,sf,0,W+.3,0,D+.45,.36,.4,lambda u,v:True); s.warp(lambda v:v+V3((v.z*.07,v.z*-.03,0)))
def _waggon(s,W=1.55,L=3.7,**o):
    """a four-wheeled hay waggon with ladder sides, one wheel gone and down on that corner"""
    R1,R2=.52,.66; z=.86; tilt=lambda v:v+V3((0,0,-.30*max(0,min(1,(v.x+W/2+.3)/(W+.6)))*max(0,min(1,(v.y+L/2)/L))))
    for sg,y,R in((-1,-L*.33,R1),(1,-L*.33,R1),(-1,L*.33,R2)): wheel(s,(sg*(W/2+.02),y,R),R)
    for y,R in((-L*.33,R1),(L*.33,R2)): s.beam((-W/2-.1,y,R),(W/2+.1,y,R),.12,.13,TI)
    a=len(s.g)
    for x in(-.42,.42): s.beam((x,-L/2,z-.10),(x,L/2,z-.10),.11,.14,TI,segs=3)
    for i in range(9): s.beam((-W/2+.09+i*(W-.18)/8,-L/2,z),(-W/2+.09+i*(W-.18)/8,L/2,z),(W-.2)/8-.012,.035,TI,segs=2)
    for sg in(-1,1):
        for h in(.12,.52,.92): s.beam((sg*(W/2+h*.35),-L/2-.12,z+h),(sg*(W/2+h*.35),L/2+.12,z+h),.06,.07,TI,up=(sg,0,0),segs=2)
        for i in range(10 if s.full else 4): y=-L/2+.1+i*(L-.2)/(9 if s.full else 3); s.beam((sg*(W/2+.02),y,z),(sg*(W/2+.34),y,z+.98),.035,.04,TI,up=(0,1,0),segs=1,ch=0)
    for y in(-L/2,L/2): s.beam((-W/2-.2,y,z+.45),(W/2+.2,y,z+.45),.06,.06,TI)
    s.beam((0,-L*.40,.55),(.35,-L/2-2.3,.10),.09,.10,TI,segs=3); s.warp(tilt); wheel(s,(W/2+.75,L*.16,.10),R2,yaw=70,lean=82)
def _plough(s,**o):
    s.beam((0,-1.1,.42),(0,.85,.50),.08,.11,TI,segs=2); [s.beam((sg*.05,.5,.42),(sg*.30,1.75,.98),.045,.05,TI) for sg in(-1,1)]; s.beam((-.24,1.45,.84),(.24,1.45,.84),.035,.035,TI); s.beam((0,.15,.45),(0,.05,.0),.06,.09,'iron/rust')
    q=[(0,-.55,.02),(.10,-.2,.10),(.26,.15,.27),(.38,.45,.30)]; f=lambda u,v:V3((.02+.36*u**1.3*(.3+.7*v),-.5+u*1.0,-.02+.05*u+v*(.30+.05*u))); s.sheet('iron/rust',f,6,3,.6); s.sheet('iron/rust',f,6,3,.6,flip=True); s.beam((0,-.55,.0),(0,.3,.02),.05,.06,'iron/rust')
    for sg,R in((-1,.22),(1,.28)): C=(sg*.24,-1.05,R); [s.beam((C[0],C[1]+math.cos(a)*R,C[2]+math.sin(a)*R),(C[0],C[1]+math.cos(a+.524)*R,C[2]+math.sin(a+.524)*R),.05,.02,'iron/rust',up=(1,0,0),ch=0,segs=1,ends=False) for a in[i*.5236 for i in range(12)]]; [s.beam((C[0],C[1]-math.cos(a)*R,C[2]-math.sin(a)*R),(C[0],C[1]+math.cos(a)*R,C[2]+math.sin(a)*R),.018,.03,'iron/rust',up=(1,0,0),ch=0,segs=1,ends=False) for a in(.2,1.25,2.3)]
    s.beam((-.24,-1.05,.24),(.24,-1.05,.28),.04,.04,'iron/rust')
def _churn(s,open=0,**o):
    turned(s,[(0,.0),(.165,0),(.172,.02),(.17,.40),(.15,.47),(.105,.54),(.10,.62),(.125,.64),(.125,.66)],(0,0,0),'iron/tin',14); turned(s,[(.125,.66),(.128,.70),(.06,.72),(.055,.74),(0,.75)] if not open else [(.115,.66),(.09,.55),(0,.5)],(0,0,0),'iron/tin',14)
    [s.beam((sg*.10,0,.60),(sg*.19,0,.56),.03,.014,'iron/tin',ch=0,segs=1) for sg in(-1,1)]; [s.beam((sg*.19,0,.56),(sg*.17,0,.42),.03,.014,'iron/tin',ch=0,segs=1,up=(1,0,0)) for sg in(-1,1)]
def _pump(s,**o):
    s.beam((0,0,-.3),(0,0,1.35),.20,.20,TI,segs=2); s.block((0,0,1.40),.28,.28,.10,m=TI,rough=.004,k=1); tube(s,(0,-.08,.88),(0,-.40,.80),.035); tube(s,(0,-.40,.80),(0,-.43,.70),.035); s.beam((0,.02,1.18),(.0,.62,.92),.035,.05,'iron/forged'); s.beam((0,.62,.92),(0,.72,.62),.03,.04,'iron/forged')
    with s.at((0,-.85,0)): 
        W,D,H=1.7,.72,.52
        for x,y,w,d in((0,-D/2+.06,W,.12),(0,D/2-.06,W,.12),(-W/2+.07,0,.14,D),(W/2-.07,0,.14,D)): s.block((x,y,H/2-.05),w,d,H+.1,m='stone/granite',rough=.012,k=2)
        s.sheet('glass/ice',lambda u,v:V3((-W/2+.1+(W-.2)*u,-D/2+.1+(D-.2)*v,H-.10+.012*nz(u*3,v*3,2))),3,2,1.)
def _heap(s,**o): heapy(s,0,0,2.1,.95,'mud/peat',12,1,.8,size=1.5); heapy(s,.5,.2,1.5,1.12,'roof/thatch',10,4,.8,size=1.2); s.beam((-.9,-.5,.5),(-.35,-.1,1.75),.035,.035,TI,ch=0); [s.beam((-.9+q,-.5,.52),(-1.02+q,-.62,.18),.012,.012,'iron/rust',ch=0,segs=1) for q in(-.08,0,.08)]
def _gate(s,W=3.0,H=1.15,hang=0,**o):
    s.beam((0,0,-.4),(0,0,1.45),.20,.20,TI,damp=.4); hang or s.beam((W+.35,0,-.4),(W+.30,.05,1.4),.18,.18,TI,damp=.4)
    def g(x,z): return V3((.14+x,0,.12+z)) if not hang else V3((.14+x*.86,-x*.42,.30+z-x*.115))
    [s.beam(g(0,H*k),g(W,H*k),.028,.09,TI,up=(0,1,0),segs=2) for k in(0.02,.22,.42,.66,.95)]; [s.beam(g(x,-.03),g(x,H+.04),.05,.08,TI,up=(0,1,0)) for x in(.04,W-.04)]; s.beam(g(.05,.02),g(W-.05,H*.93),.03,.08,TI,up=(0,1,0))
def _butt(s,**o):
    turned(s,[(0,0),(.27,0),(.32,.22),(.335,.44),(.32,.66),(.28,.88),(.25,.88),(.25,.78),(0,.78)],(0,0,0),TI,14,1.); [turned(s,[(r+.004,z),(r+.006,z+.045)],(0,0,0),'iron/rust',14) for r,z in((.30,.10),(.332,.32),(.332,.55),(.30,.75))]
def _ladder(s,L=4.2,**o): [s.beam((sg*.22,0,0),(sg*.18,.0,L),.05,.07,TI,up=(0,1,0),segs=3) for sg in(-1,1)]; [s.beam((-.21,0,.3+i*.31),(.21,0,.3+i*.31),.035,.035,TI,ch=0,segs=1) for i in range(int((L-.3)/.31)) if i not in(6,9)]
def _pram(s,**o):
    W,L=.42,.82
    def f(u,v): a=u*2*math.pi; r=.55+.45*math.sin(v*1.45); c=lambda q:math.copysign(abs(q)**.6,q); return V3((c(math.cos(a))*W/2*r,c(math.sin(a))*L/2*r*(1.05),.42+.34*v))
    n_=(32,9) if s.pc else (16,4); s.sheet('cloth/oil',f,*n_,.7,flip=False); s.sheet('cloth/oil',f,*n_,.7,flip=True); h=lambda u,v:V3((math.cos(math.pi*u)*W/2*1.03,.12+math.sin(v*1.35)*.34,.76+math.sin(math.pi*u)*(.06+.34*math.cos(v*1.1)))) ; n_=(20,10) if s.pc else (8,4); s.sheet('cloth/oil',h,*n_,.7); s.sheet('cloth/oil',h,*n_,.7,flip=True)
    for sg in(-1,1):
        for y,R in((-.27,.13),(.29,.17)): C=V3((sg*.24,y,R)); [s.beam(C+V3((0,math.cos(a)*R,math.sin(a)*R)),C+V3((0,math.cos(a+.6283)*R,math.sin(a+.6283)*R)),.022,.022,'iron/forged',up=(1,0,0),ch=0,segs=1,ends=False) for a in[i*.6283 for i in range(10)]]; [s.beam(C-V3((0,math.cos(a)*R,math.sin(a)*R)),C+V3((0,math.cos(a)*R,math.sin(a)*R)),.006,.006,'iron/tin',ch=0,segs=1,ends=False) for a in(0,1.05,2.1)]
        s.beam((sg*.2,-.35,.30),(sg*.2,.38,.34),.02,.03,'iron/tin',ch=0); s.beam((sg*.19,-.36,.72),(sg*.17,-.72,.98),.016,.016,'iron/tin',ch=0)
    s.beam((-.19,-.72,.98),(.19,-.72,.98),.03,.03,TI,ch=0); [s.beam((-.24,y,R),(.24,y,R),.015,.015,'iron/tin',ch=0) for y,R in((-.27,.13),(.29,.17))]
    s.warp(lambda v:Matrix.Rotation(math.radians(84),3,'Y')@v+V3((-.1,0,.22)))
def _case(s,**o):
    s.block((0,0,.075),.62,.42,.15,m='cloth/oil',size=.8,rough=.004,k=1); R=Matrix.Rotation(math.radians(-112),3,'X'); B=lambda a,b,w,h:s.beam(V3((0,.21,.15))+R@V3(a),V3((0,.21,.15))+R@V3(b),w,h,'cloth/oil',up=R@V3((0,0,1)),ch=0); B((0,0,.02),(0,-.42,.02),.62,.06); s.beam((-.31,0,.155),(.31,0,.155),.36,.01,'cloth/wool',ch=0)
    for i in range(3): x,y=(-.3+.35*i),-.42-.12*i; s.sheet('cloth/sail' if i%2 else 'cloth/wool',lambda u,v,x=x,y=y,i=i:V3((x+.42*u,y-.32*v+.06*math.sin(u*5),.035+.045*nz(u*3+i,v*3,1))),5,4,.6)
def _chair(s,**o):
    [s.beam((sx*.18,sy*.18,0),(sx*.17,sy*.17+(.04 if sy>0 else 0),.45 if sy<0 else .92),.035,.035,TI,ch=0) for sx in(-1,1) for sy in(-1,1)]; s.block((0,0,.45),.42,.42,.03,m=TI,size=1.,rough=.002,k=1); [s.beam((-.17,.2+q*.02,z),(.17,.2+q*.02,z),.06,.018,TI,up=(0,1,0),ch=0) for q,z in((0,.62),(.5,.75),(1,.88))]; [s.beam((sx*.18,-.18,.2),(sx*.18,.18,.2),.02,.02,TI,ch=0) for sx in(-1,1)]; s.warp(lambda v:Matrix.Rotation(math.radians(78),3,'X')@v+V3((0,.2,.17)))
def _kmstone(s,**o):
    f=lambda u,v:V3(((-.17+.34*u),-.09-.012*math.sin(v*3),-.3+1.05*v if v<.8 else -.3+.84+.21*math.sin((v-.8)/.2*1.57)*(1-abs(u*2-1)**2.4)**.5))
    s.sheet('stone/granite',f,8,10,2.5); s.sheet('stone/granite',lambda u,v:f(u,v)*1+V3((0,.18,0)),8,10,2.5,flip=True); [s.sheet('stone/granite',lambda u,v,e=e:f(e,v).lerp(f(e,v)+V3((0,.18,0)),u),1,10,2.5,flip=e<.5) for e in(0,1)]; s.sheet('stone/granite',lambda u,v:f(u,1).lerp(f(u,1)+V3((0,.18,0)),v),8,1,2.5); s.warp(lambda v:v+V3((v.z*.09,v.z*.05,0)))
ALIAS={'stone/rubble':'stone/hewn','stone/rubble-dark':'stone/face','iron/tin':'iron/steel','iron/burnt':'iron/rust','iron/wire':'iron/rust','iron/feld':'iron/forged','stone/granite':'stone/hewn','iron/gun':'iron/forged','iron/hat':'iron/olive','cloth/oil':'cloth/waxed','cloth/chute':'cloth/sail','cloth/cord':'cloth/sack','cloth/belt':'cloth/sack','cloth/blood':'cloth/wool','paper/card':'cloth/sack','paper/white':'cloth/sail','rubber/tyre':'mud/trench','leather/boot':'timber/walnut','glow/ember':'glass/lit','glass/plasma':'glass/lit','glass/ice':'snow/fresh'}
def spl(P,n):
    """a few points made into a curve"""
    if n<2: return P
    o=[]; L=len(P)
    for i in range(L-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(L-1,i+2)]
        for k in range(n): t=k/n; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in range(len(b))))
    return o+[P[-1]]
def soft(s,c,w,d,h,m,r=.03,puff=.0,lump=.0,size=.8,n=None,turn=0,tip=0,lean=0,rnd=.45):
    """a stuffed or pressed thing: a box with rounded edges, sides that belly out by puff, and creases by lump"""
    c=V3(c); n=n or (9 if s.pc else 4 if s.full else 2); H=(w/2,d/2,h/2); r=min(r,*[q*.98 for q in H]); R=Euler((math.radians(tip),math.radians(lean),math.radians(turn))).to_matrix(); sd=s.r.random()*50
    def st(u,H_): a=abs(u); k=(a/.55*(H_-r)) if a<.55 else H_-r+ (r*(a-.55)/.45); return math.copysign(k,u)
    def pt(p):
        q=V3([st(p[i],H[i]) for i in range(3)]); k=V3([max(-(H[i]-r),min(H[i]-r,q[i])) for i in range(3)]); e=q-k; l=max(abs(x) for x in e)
        ln=e.length; q=k+(e/ln*l if ln>1e-9 else V3()); b=[puff*math.prod(math.cos(p[j]*1.45) for j in range(3) if j!=i) for i in range(3)]; q+=V3([math.copysign(b[i],p[i])*(abs(p[i])>.999) for i in range(3)])
        if lump: q+=noise.noise_vector(q*(5/max(.12,min(w,d,h)*1.6))+V3((sd,0,0)))*lump+noise.noise_vector(q*(14/max(.12,min(w,d,h)*1.6))+V3((0,sd,0)))*lump*.35
        return c+R@q
    for ax in range(3):
        for sg in(-1,1):
            def fn(u,v,ax=ax,sg=sg): p=[0,0,0]; p[ax]=sg; p[(ax+1)%3]=(u*2-1)*sg; p[(ax+2)%3]=v*2-1; return pt(p)
            D_=(w,d,h); s.sheet(m,fn,n,n,size,rnd=rnd,span=(D_[(ax+1)%3],D_[(ax+2)%3]))
R_big=lambda R:(R if not callable(R) else R(0))>.008
def pipe(s,P,R,m,k=6,n=4,size=.3,ends=True):
    """a wire, strap or cord along a curve through a few points"""
    P=[V3(p) for p in (spl([tuple(p) for p in P],n if s.pc else 2 if s.full else 1))]; k=max(5,round(k*1.15)) if s.pc and R_big(R) else (4 if not s.pc else 5) if s.full else 3; V=[];F=[];U=[]; up=None; run=0; rad=R if callable(R) else (lambda t:R)
    for i,p in enumerate(P):
        d=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); x=(up-d*up.dot(d)) if up else d.orthogonal(); x=x.normalized() if x.length>1e-6 else d.orthogonal().normalized(); up=x; y=d.cross(x); run+=(p-P[i-1]).length if i else 0; q=rad(i/(len(P)-1)); V+=[p+(x*math.cos(6.2832*j/k)+y*math.sin(6.2832*j/k))*q for j in range(k)]
        if i:
            for j in range(k): e=(j+1)%k; F.append(((i-1)*k+j,(i-1)*k+e,i*k+e,i*k+j)); a=run-(p-P[i-1]).length; U+=[(j*q*6.28/k/size,a/size),((j+1)*q*6.28/k/size,a/size),((j+1)*q*6.28/k/size,run/size),(j*q*6.28/k/size,run/size)]
    s.add(m,V,F,U,rnd=.45)
    if ends: s.add(m,V[:k]+V[-k:],[tuple(range(k))[::-1],tuple(range(k,2*k))],[(.05*math.cos(i),.05*math.sin(i)) for i in range(k)]*2,rnd=.45)
def strap(s,P,w,m='cloth/cord',t=.004,out=(0,0,1),n=6):
    """webbing: flat, following a curve"""
    P=[V3(p) for p in spl([tuple(p) for p in P],n if s.pc else 2)]; out=V3(out); run=0; V=[];F=[];U=[]
    for i,p in enumerate(P):
        d=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); x=d.cross(out); x=x.normalized() if x.length>1e-5 else d.orthogonal().normalized(); o=x.cross(d).normalized(); run+=(p-P[i-1]).length if i else 0; V+=[p-x*w/2-o*t/2,p+x*w/2-o*t/2,p+x*w/2+o*t/2,p-x*w/2+o*t/2]
        if i:
            for j in range(4): e=(j+1)%4; F.append((4*(i-1)+j,4*(i-1)+e,4*i+e,4*i+j)); a=run-(p-P[i-1]).length; U+=[(j*.05,a/.3),(j*.05+(.05),a/.3),(j*.05+.05,run/.3),(j*.05,run/.3)]
    s.add(m,V,F,U,rnd=.45)
def loft(s,S_,m,k=10,size=.9,n=4):
    """a shape carved along y: sections of (y, middle height, width, height, squareness)"""
    S_=spl(S_,n if s.pc else 1); k=max(12,fine(s,k)) if s.pc else 7; V=[];F=[];U=[]; sg=lambda a,e:math.copysign(abs(a)**e,a)
    for i,(y,z,w,h,e) in enumerate(S_):
        V+=[(sg(math.cos(6.2832*j/k),e)*w/2,y,z+sg(math.sin(6.2832*j/k),e)*h/2) for j in range(k)]
        if i:
            for j in range(k): q=(j+1)%k; F.append(((i-1)*k+j,(i-1)*k+q,i*k+q,i*k+j) if S_[i][0]>S_[i-1][0] else ((i-1)*k+q,(i-1)*k+j,i*k+j,i*k+q)); a,b=S_[i-1][0]/size,y/size; u=[(a,j*.04),(a,(j+1)*.04),(b,(j+1)*.04),(b,j*.04)]; U+=u if S_[i][0]>S_[i-1][0] else [u[1],u[0],u[3],u[2]]
    f0,f1=tuple(range(k)),tuple(range((len(S_)-1)*k,len(S_)*k)); dn=S_[-1][0]>S_[0][0]; F+=[f0[::-1] if dn else f0,f1 if dn else f1[::-1]]; U+=[(.02*math.cos(i),.02*math.sin(i)) for i in range(2*k)]; s.add(m,V,F,U,rnd=.45)
def eased(s):
    b0=type(s).beam
    if s.pc: s.beam=lambda a,b,w,h,m='timber/weathered',up=(0,0,1),ch=.014,**k:b0(s,a,b,w,h,m,up=up,ch=max(ch,min(.006,min(w,h)*.16)) if ends_ok(k) else ch,**k)
ends_ok=lambda k:k.get('ends',True)
def shelve(s):
    """a game that tints one sheet can tell tin from steel. The shelf gives each its nearest surface"""
    if getattr(s,'game',0): return
    for a in [m for m in s.g if m in ALIAS]:
        G=s.g.pop(a); H=s.g.setdefault(ALIAS[a],dict(V=[],F=[],U=[],R=[],M=[],D=[],A=[],N=[])); b=len(H['V']); H['F']+=[tuple(b+i for i in f) for f in G['F']]; [H[k].extend(G[k]) for k in 'VURMDAN']
def _hamlet(s,**o):
    """a village a hundred yards and more off, to be seen across a valley and never walked in: a church with a slate spire, and houses round it. Tall z up; the church stands at the middle, its tower to the south-west"""
    R_=s.p.random; A=lambda m,P,F,U:s.add(m,P,F,[U[i] for f in F for i in f])
    def wall(cx,cy,w,d,h,a,m,rise=0,win=(),ww=.9,wh=1.25):      # four walls and two gables, windows as dark panes set in pale frames
        with s.at((cx,cy,0),a):
            X,Y=w/2,d/2; t=lambda p,q,z0,z1:[V3((p[0],p[1],z0)),V3((q[0],q[1],z0)),V3((q[0],q[1],z1)),V3((p[0],p[1],z1))]
            for p,q in(((-X,-Y),(X,-Y)),((X,-Y),(X,Y)),((X,Y),(-X,Y)),((-X,Y),(-X,-Y))):
                L=math.hypot(q[0]-p[0],q[1]-p[1]); n=max(2,int(L/2.4)); A(m,[V3((p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,z)) for z in(-2.5,h*.5,h) for i in range(n+1)],[(i+j*(n+1),i+1+j*(n+1),i+1+(j+1)*(n+1),i+(j+1)*(n+1)) for j in range(2) for i in range(n)],[(L*i/n/2.5,z/2.5) for z in(0,h*.5,h) for i in range(n+1)])
            if rise:
                for sg in(-1,1): P=[V3((sg*X,-Y,h)),V3((sg*X,Y,h)),V3((sg*X,0,h+rise))]; A(m,P if sg>0 else [P[1],P[0],P[2]],[(0,1,2)],[(0,0),(d/2.5,0),(d/5,rise/2.5)])
            for sd,u,z in win:
                y=sd*(Y+.02); s.block((u,y,z),ww+.28,.10,wh+.28,m=QU,rough=0,k=1); s.block((u,y+sd*.05,z),ww,.06,wh,m='glass/dark',rough=0,k=1)
                if wh<1.6 and R_()<.7: [s.block((u+g*(ww*.5+.30),y+sd*.05,z),.46,.05,wh,m='timber/shutter',rough=0,k=1) for g in(-1,1)]
    def roof(cx,cy,w,d,h,rise,a,m=SL,over=.45,hip=0,sag=.12):
        with s.at((cx,cy,0),a):
            X,Y=w/2+over,d/2+over; e=h-over*rise/(d/2)*.9; sl=math.hypot(Y,rise+.2); nx=max(4,int(w/1.5)); nv=4
            for sg in(-1,1):
                for th,fl in((0,0),(.16,1)):
                    P=[];U=[]
                    for j in range(nv+1):
                        for i in range(nx+1): u=i/nx*2-1; v=j/nv; k=1-hip*v; P.append(V3((u*X*k,sg*Y*(1-v),e+(h+rise-e)*v-sag*math.sin(math.pi*i/nx)*(.3+.7*v)-.05*nz(i*.7+cx,j*.8,sg)-th))); U.append((i/nx*2*X/3,v*sl/3))
                    F=[(i+j*(nx+1),i+1+j*(nx+1),i+1+(j+1)*(nx+1),i+(j+1)*(nx+1)) for j in range(nv) for i in range(nx)]; F=F if (sg<0)!=bool(fl) else [f[::-1] for f in F]; A(m if not fl else TI,P,F,U)
                s.beam((-X,sg*Y,e-.08),(X,sg*Y,e-.08),.10,.20,TI,segs=3)
            s.beam((-X*(1-hip),0,h+rise+.04),(X*(1-hip),0,h+rise+.04),.26,.12,m,segs=4)
            if hip:
                for sg in(-1,1): P=[V3((sg*X,-Y,e)),V3((sg*X,Y,e)),V3((sg*X*(1-hip),0,h+rise))]; A(m,P if sg>0 else [P[1],P[0],P[2]],[(0,1,2)],[(0,0),(2*Y/3,0),(Y/3,sl/3)])
            for sg in(-1,1): [s.beam((sg*X,q*Y,e-.05),(sg*X*(1-hip),0,h+rise-.05),.08,.22,TI,segs=2) for q in(-1,1)] if not hip else None
    def stack(x,y,z,w=.8,h=1.3): s.block((x,y,z+h/2),w,w*.8,h,m=ST,rough=.02,k=1); s.block((x,y,z+h),w*1.2,w,.14,m=QU,rough=.01,k=1); [turned(s,[(.12,0),(.10,.4),(.13,.45),(.08,.45)],(x+q*w*.22,y,z+h+.05),'stone/field',7) for q in(-1,1)]
    # the church
    nh,nr=6.6,5.2; wall(4.6,0,17,8.6,nh,0,ST,nr,[(sd,-6.2+i*3.7,3.7) for sd in(-1,1) for i in range(4)],1.05,3.0); roof(4.6,0,17,8.6,nh,nr,0); wall(15.0,0,4.4,5.8,5.4,0,ST); roof(15.2,0,4.6,5.8,5.4,3.0,0,hip=.45)
    for i in range(5):
        for sd in(-1,1): s.block((-3.6+i*3.75+.4,sd*4.75,2.0),.7,1.0,4.4,m=QU,rough=.02,k=2)
    T_=2.75; th=15.5; wall(-6.4,0,T_*2,T_*2,th,0,ST)
    for sx in(-1,1):
        for sy in(-1,1): s.block((-6.4+sx*T_,sy*T_,th/2-.6),.62,.62,th+.6,m=QU,rough=.02,k=3)
    for z in(5.4,10.4,th): s.block((-6.4,0,z),T_*2+.55,T_*2+.55,.30,m=QU,rough=.01,k=2)
    for a in range(4):
        with s.at((-6.4,0,0),a*math.pi/2):
            for u in(-.95,.95): s.block((u,-T_-.03,12.7),1.12,.14,2.9,m=QU,rough=0,k=1); s.block((u,-T_-.09,12.7),.80,.08,2.5,m='glass/dark',rough=0,k=1); [s.block((u,-T_-.13,11.7+k*.42),.80,.10,.07,m=SL,rough=0,k=1) for k in range(6)]
            s.block((0,-T_-.05,7.6),1.0,.10,1.7,m='glass/dark',rough=0,k=1)
    s.block((-6.4,-T_-.12,1.5),2.3,.3,3.6,m=QU,rough=0,k=1); s.block((-6.4,-T_-.24,1.35),1.7,.14,3.0,m='timber/brown',rough=0,k=1)
    # the spire: square at its foot, eight-sided above, slated, a little crooked with age
    R0=T_*1.10; rings=[(0,1.30,4),(.9,1.02,4),(2.2,.80,8),(5.5,.585,8),(9.0,.36,8),(12.2,.155,8),(14.2,.03,8)]; n=32; P=[];U=[]
    for z,r,k in rings:
        for i in range(n+1):
            a=i/n*2*math.pi+math.pi/8; rr=R0*r/max(abs(math.cos(a)),abs(math.sin(a))) if k==4 else R0*r/math.cos((a+math.pi/8)%(math.pi/4)-math.pi/8)
            P.append(V3((-6.4+math.cos(a)*rr+.012*z*1.2,math.sin(a)*rr+.01*z,th+.15+z))); U.append((i/n*6,z/3))
    A(SL,P,[(i+j*(n+1),i+1+j*(n+1),i+1+(j+1)*(n+1),i+(j+1)*(n+1)) for j in range(len(rings)-1) for i in range(n)],U)
    top=V3((-6.4+.21,.14,th+14.2)); s.beam(top,top+V3((0,0,2.3)),.10,.10,'iron/forged',segs=1); s.beam(top+V3((-.55,0,1.45)),top+V3((.55,0,1.45)),.09,.09,'iron/forged',segs=1); turned(s,[(.02,0),(.22,.12),(.24,.26),(.02,.42)],top+V3((0,0,-.05)),'iron/forged',8); s.block(top+V3((.12,0,2.45)),.62,.05,.34,m='iron/forged',rough=.02,k=1)
    # houses, no two alike: where, how big, which way, what of, and whether the war has been in
    for i,(x,y,w,d,h,r,a,m,hip,hurt) in enumerate(((-23,-9,11,7,4.6,3.3,.12,LI,0,0),(-38,-4,9.5,6.6,4.2,3.1,-.35,ST,.28,0),(-19.5,8,12.5,7.4,4.4,3.6,.05,ST,0,1),(-36,8.5,10,7,4.9,3.0,1.35,LI,0,0),(25.5,-11,10.5,7,4.7,3.2,-.10,LI,.3,0),(42.5,-7,13,8,4.0,3.9,.32,ST,0,0),(28,8,9,6.6,4.4,3.1,1.25,LI,0,0),(43,11,10.5,7,4.6,3.3,-.2,LI,.25,1),(7,-15,11.5,7,4.8,3.2,.06,LI,0,0),(24,20,8.5,6,3.9,2.9,.6,ST,0,0),(9,15.5,10,6.8,4.5,3.2,.2,ST,0,0))):
        if o.get('only') is not None and i not in o['only']: continue
        nw=int(w/2.3); win=[(sd,-w/2+1.35+k*(w-2.7)/(nw-1),z) for sd in(-1,1) for z in(1.55,3.55) for k in range(nw) if not(z<2 and k==nw//2)]; wall(x,y,w,d,h,a,m,0 if hip else r,win)
        with s.at((x,y,0),a): s.block((-w/2+1.35+(nw//2)*(w-2.7)/(nw-1),-d/2-.03,1.0),1.1,.12,2.2,m='timber/shutter',rough=0,k=1)
        if not hurt: roof(x,y,w,d,h,r,a,hip=hip)
        else:
            roof(x-math.cos(a)*w*.20,y-math.sin(a)*w*.20,w*.60,d,h,r,a,over=.3)
            with s.at((x,y,0),a): [s.beam((w*(.16+k*.085),sg*(d/2+.2),h-.1),(w*(.16+k*.085)+.2*R_(),0 if R_()<.7 else sg*d*.2,h+r-.1 if R_()<.6 else h+r*.6),.13,.17,CH,segs=1) for k in range(5) for sg in(-1,1)]
        c,q=math.cos(a),math.sin(a); u=(w/2-1.0)*(1-hip*1.3); stack(x-c*u,y-q*u,h+r-.55); u=u if i%2 else -.8; (stack(x+c*u,y+q*u,h+r-.5,.65,1.0) if not hurt else 0)
        if i%3==0: wx=w/2+1.9; wall(x+c*wx,y+q*wx,3.6,d*.72,2.5,a,ST); roof(x+c*wx,y+q*wx,3.6,d*.72,2.5,1.7,a)
    # the churchyard wall
    for a,b in(((-11,-6.5),(17,-7.5)),((17,-7.5),(19,6.5)),((-11,-6.5),(-12,6.5))): s.block(((a[0]+b[0])/2,(a[1]+b[1])/2,.5),math.hypot(b[0]-a[0],b[1]-a[1]),.4,2.6,m=ST,rough=.03,k=3,rot=math.atan2(b[1]-a[1],b[0]-a[0]))
def build(s,what='barn',lod=1.,**o): s.lod=lod if s.t=='headset' else 1.; s.mo=0; s.bald=0; s.full=s.full or s.t=='hit'; eased(s); globals()['_'+what](s,**o); shelve(s)      # what you touch is as ragged as what you see
