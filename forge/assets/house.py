"""A timber house for the Cluster. Heavy frame, daub between, a steep shingle roof that has sat down over the years.
style=forest: stone foot, daub walls. style=fen: up on tarred piles, boarded against the wet."""
from forge.structure import *
def wall(s,o,dx,out,W,H,holes=(),brace=True,boards=False,step=1.25,mid=True):
    """one framed wall. o: bottom left seen from outside, dx: along it, out: which way it faces. holes: (x0,x1,z0,z1,kind)"""
    o,dx,out=V3(o),V3(dx).normalized(),V3(out).normalized(); up=V3((0,0,1)); P=lambda x,z,d=0:o+dx*x+up*z+out*d; T=.17; X=split(W,step); B=lambda a,b,w=T,h=.19,d=.035,**k:s.beam(P(*a,d),P(*b,d),w,h,up=out,**k)
    far=s.t=='far'
    B((-.05,T/2),(W+.05,T/2),segs=3,damp=.5); B((-.05,H-T/2),(W+.05,H-T/2),segs=3)
    for i,x in enumerate(X):
        if any(h[0]-.05<x<h[1]+.05 for h in holes): continue
        if far and 0<i<len(X)-1 and i%2: continue
        B((x,T),(x,H-T),w=T if 0<i<len(X)-1 else .21,damp=.25)
    m=H*.52
    if mid and not far and not boards:
        for a,b in zip(X,X[1:]):
            if not any(h[0]<(a+b)/2<h[1] and h[2]<m<h[3] for h in holes): B((a+T/2,m),(b-T/2,m),w=.13,d=.030)
    if brace:
        for a,b in zip(X,X[1:]):
            k,k2,k3=s.p.random(3)
            if far or any(h[0]<b and h[1]>a for h in holes): continue
            if k<.62: z0,z1=((T,m) if k2<.6 else (m,H-T)); q=(a+.12,b-.12); q=q if k3<.5 else q[::-1]; B((q[0],z0+.02),(q[1],z1-.02),w=.12,h=.12,d=.022)
    if boards:   # upright boards, uneven at the foot
        x=0
        while x<W-.02:
            w=min(W-x,.17+.11*s.r.random()) if not far else min(W-x,1.3); c=x+w/2
            for z0,z1 in ([(0.03,H-.05)] if not any(h[0]<c<h[1] for h in holes) else [(.03,h[2]) for h in holes if h[0]<c<h[1] and h[2]>.1]+[(h[3],H-.05) for h in holes if h[0]<c<h[1]]): s.beam(P(c,z0-s.r.random()*.05*s.full,.012+s.j(.006)*s.full),P(c+s.j(.006)*s.pc,z1,.012),w-.008,.035,'timber/brown',up=out,ch=.004,segs=1,damp=.55 if z0<.1 else 0,ends=s.full)
            x+=w
    n=lambda L:max(1,int(L/(.28 if s.pc else .9)))
    for a,b in zip(X,X[1:]):
        for z0,z1 in((0,H),):
            hs=[h for h in holes if h[0]<b-.02 and h[1]>a+.02]; cells=[(a,b,z0,z1)] if not hs else []
            for h in hs: cells+=[c for c in((a,max(a,h[0]),z0,z1),(min(b,h[1]),b,z0,z1),(max(a,h[0]),min(b,h[1]),z0,h[2]),(max(a,h[0]),min(b,h[1]),h[3],z1)) if c[1]-c[0]>.02 and c[3]-c[2]>.02]
            for a_,b_,c_,d_ in cells:
                sd=s.r.random()*50; bul=.022 if s.full and not boards else 0; f=lambda u,v:P(a_+(b_-a_)*u,c_+(d_-c_)*v,-.035+bul*math.sin(math.pi*u)*math.sin(math.pi*v)+(noise.noise(V3((u*3+sd,v*3,sd)))*.012 if s.pc and not boards else 0)); s.sheet('timber/brown' if boards else 'plaster/rough',f,1 if boards else n(b_-a_),1 if boards else n(d_-c_),2.0,None,(lambda u,v:max(0,.75-(c_+(d_-c_)*v)*.55)+.25*(v>.9)),uvs=(a_/2.,c_/2.))
    for x0,x1,z0,z1,k in holes: (window if k!='door' else door)(s,P,out,x0,x1,z0,z1,k)
def window(s,P,out,x0,x1,z0,z1,k):
    F=lambda a,b,w=.075,h=.12,d=.05:s.beam(P(*a,d),P(*b,d),w,h,up=out,ch=.008,segs=1)
    F((x0-.03,z0),(x1+.03,z0),.09,.20,.07); F((x0-.03,z1),(x1+.03,z1)); F((x0,z0),(x0,z1)); F((x1,z0),(x1,z1)); w=x1-x0
    sh,two,hang,dq=s.p.random(4); drp=(dq-.5)*.06 if hang<.35 else 0
    if k=='lit': c_=P((x0+x1)/2,(z0+z1)/2,.12); s.lit.append([round(c_.x,2),round(c_.z,2),round(-c_.y,2)])
    s.sheet('glass/lit' if k=='lit' else 'glass/dark',lambda u,v:P(x0+w*u,z0+(z1-z0)*v,.005),1,1,1.)
    if s.full:
        F(((x0+x1)/2,z0),((x0+x1)/2,z1),.045,.06,.03)
        if s.pc:   # leaded panes, on the slant
            for half in(0,1):
                a=x0+half*w/2; b=a+w/2; H=z1-z0
                for i in range(-6,12):
                    for sg in(1,-1):
                        L=[]; c=i*.115
                        for t in np.linspace(0,1,2): pass
                        p,q=[],[]
                        for xx in(a,b): zz=z0+((xx-a)*sg*1.35+c if sg>0 else (b-xx)*1.35+c); p.append((xx,zz))
                        (xa,za),(xb,zb)=p
                        def clip(x1_,z1_,x2_,z2_):
                            t0,t1=0,1; dz=z2_-z1_
                            for lo,s_ in((z0,1),(z1,-1)):
                                f1,f2=(z1_-lo)*s_,(z2_-lo)*s_
                                if f1<0 and f2<0: return None
                                if f1<0: t0=max(t0,f1/(f1-f2))
                                if f2<0: t1=min(t1,f1/(f1-f2))
                            return None if t1-t0<.03 else (x1_+(x2_-x1_)*t0,z1_+dz*t0,x1_+(x2_-x1_)*t1,z1_+dz*t1)
                        g=clip(xa,za,xb,zb)
                        if g: lead(s,P(g[0],g[1],.012),P(g[2],g[3],.012),out)
    if s.t!='far' and sh<.75:      # a shutter, sometimes hanging
            for sd in ((0,1) if two<.5 else (0,)):
                x=x0-.05 if sd==0 else x1+.05; sg=-1 if sd==0 else 1; dr=drp
                for i in range(3): xx=x+sg*(.08+i*w*.17); s.beam(P(xx,z0-.02+dr*i,.075),P(xx+dr,z1+.02+dr*i,.075),w*.165,.022,'timber/brown',up=out,ch=.003,segs=1)
                for z in(z0+.14,z1-.14): s.beam(P(x+sg*.02,z,.095),P(x+sg*(.06+w*.5),z+dr*2,.095),.06,.018,'timber/brown',up=out,ch=.003,segs=1)
def lead(s,a,b,out,w=.010):
    d=(b-a).normalized(); x=out.cross(d).normalized()*w/2; o=out*.006; V=[a-x,a+o,a+x,b-x,b+o,b+x]; s.add('iron/forged',V,[(0,1,4,3),(1,2,5,4)],[(0,0),(.02,0),(.02,.3),(0,.3)]*2)
def door(s,P,out,x0,x1,z0,z1,k):
    F=lambda a,b,w=.13,h=.20,d=.05,**q:s.beam(P(*a,d),P(*b,d),w,h,up=out,segs=2,**q); F((x0,z0),(x0,z1+.05),damp=.6); F((x1,z0),(x1,z1+.05),damp=.6); F((x0-.14,z1+.08),(x1+.14,z1+.08),.17,.24)
    n=5 if s.full else 1; w=(x1-x0-.12)/n
    for i in range(n): c=x0+.06+w*(i+.5); s.beam(P(c,z0+.02,.0+s.j(.003)*s.pc),P(c,z1,.0),w-.007*s.full,.05,'timber/weathered',up=out,ch=.004,segs=1,damp=.7)
    if s.full:
        for z in(z0+.35,z1-.35): iron(s,P(x0+.07,z,.034),P(x1-.18,z,.034),out,.055,.010)
        ring(s,P(x1-.20,z0+(z1-z0)*.5,.045),out,.055)
def iron(s,a,b,out,w,t):
    d=(b-a).normalized(); x=out.cross(d).normalized()*w/2; o=out*t; L=(b-a).length; V=[a-x,a+x,a+x+o,a-x+o,b-x,b+x,b+x+o,b-x+o]; F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]; s.add('iron/forged',V,F,[(0,0),(w/.5,0),(w/.5,L/.5),(0,L/.5)]*6)
def ring(s,c,out,R,t=.007):
    x=V3((0,0,1)).cross(out).normalized(); y=V3((0,0,1)); k=14 if s.pc else 6; V=[];F=[];U=[]
    for i in range(k):
        a=2*math.pi*i/k; e=x*math.cos(a)+y*math.sin(a)
        for j in range(4): b=2*math.pi*j/4+.78; V.append(c-y*R+e*(R+t*math.cos(b))+out*t*math.sin(b))
    for i in range(k):
        for j in range(4): F.append((i*4+j,i*4+(j+1)%4,((i+1)%k)*4+(j+1)%4,((i+1)%k)*4+j)); U+=[(0,0),(.02,0),(.02,.05),(0,.05)]
    s.add('iron/forged',V,F,U)
def roof(s,cx,y0,y1,half,z,rise,sag=.14,over=.45,flare=.30,moss=.45,spike=True):
    """two slopes, a ridge that has sunk, eaves that kick out. Every shingle is laid by hand on the PC version"""
    e=half+over; L=y1-y0; r=s.r
    def surf(sd,t,y,lift=0):   # t 0 at the eave, 1 at the ridge
        f=(y-y0)/L; x=e*(1-t); zz=z-over*rise/half*.75+(rise+over*rise/half*.75)*(t-flare*.16*math.sin(math.pi*min(1,t*1.15))*(1-t)); zz-=sag*math.sin(math.pi*f)*(.35+.65*t)+.05*noise.noise(V3((y*.7,t*2+sd*5,cx))); return V3((cx+sd*x,y,zz+lift))
    slope=math.hypot(e,rise+over*rise/half*.75); rows=int(slope/.215)
    for sd in(-1,1):
        nrm=lambda t,y:((surf(sd,min(1,t+.02),y)-surf(sd,max(0,t-.02),y)).cross(V3((0,1,0)))*(-sd)).normalized()*(1 if ((surf(sd,min(1,t+.02),y)-surf(sd,max(0,t-.02),y)).cross(V3((0,1,0)))*(-sd)).z>0 else -1)
        if s.pc:
            s.sheet('timber/weathered',lambda u,v:surf(sd,v,y0+L*u,-.045),6,5,2.,flip=sd<0,damp=lambda u,v:.6); s.sheet('timber/weathered',lambda u,v:surf(sd,v,y0+L*u,-.075),6,5,2.,flip=sd>0)
            for i in range(rows+1):
                t0=i/rows; y=y0-.03-r.random()*.12
                while y<y1:
                    w=.13+.17*r.random()
                    if r.random()>.018:
                        y_=min(y1+.03,y+w); c=(max(y0-.03,y)+y_)/2; w_=y_-max(y0-.03,y)
                        if w_>.05:
                            ta=max(0,t0-.012+r.normal()*.006); tb=min(1.0,ta+.40/slope); n=nrm((ta+tb)/2,c); A=surf(sd,ta,c)+n*(.030+.016*r.random()**2); B=surf(sd,tb,c)+n*.004; d=(B-A).normalized(); ax=V3((0,1,0)); tw=r.normal()*.03; ax=(ax+d*tw).normalized(); th=n*.018; q=ax*(w_/2-.004); v0,v1,sz,o=s.strip('timber/brown' if r.random()<.35 else 'timber/weathered'); m='timber/brown' if False else 'timber/weathered'; v0,v1,sz,o=s.strip(m)
                            V=[A-q,A+q,B+q,B-q,A-q-th,A+q-th,B+q-th,B-q-th]; F=[(0,1,2,3),(4,5,1,0),(5,6,2,1),(7,4,0,3)]; F=F if sd>0 else [f[::-1] for f in F]; ln=(B-A).length/sz; k=v0+(v1-v0)*min(1,w_/.21); U0=[(o,v0),(o,k),(o+ln,k),(o+ln,v0)]; U1=[(o,v0),(o,k),(o+.012,k),(o+.012,v0)]; U2=[(o,v0),(o+ln,v0),(o+ln,v0+.008),(o,v0+.008)]; U=[x for a in(U0,U1,U2,U2) for x in(a if sd>0 else a[::-1])]
                            g=noise.noise(V3((c*.55,t0*2.3+sd*9,cx+3)))*.9+.35*(1-t0)-.05; s.add('roof/shingle' if False else m,V,F,U,moss=max(0,min(1,(g+.25)*moss*1.5)),damp=.25*r.random())
                    y+=w
        else:
            k=dict(headset=(8,rows),far=(2,3),hit=(8,8))[s.t]
            if s.t=='headset':     # each course a step, with the shingles in the picture
                for i in range(rows): t0,t1=i/rows,(i+1.0)/rows; s.sheet('roof/shingle',lambda u,v:surf(sd,t0+(t1-t0)*v,y0+L*u,.045-.035*v),k[0],1,2.,(lambda u,v:max(0,min(1,(noise.noise(V3(((y0+L*u)*.55,t0*2.3+sd*9,cx+3)))*.9+.35*(1-t0)+.2)*moss*1.5))),None,flip=sd<0,uvs=(0,i*slope/rows/2.))
            else: s.sheet('roof/shingle' if s.t=='far' else 'timber/weathered',lambda u,v:surf(sd,v,y0+L*u,.040),k[0],k[1],2.,lambda u,v:moss*.6,None,flip=sd<0)
            s.sheet('timber/weathered',lambda u,v:surf(sd,v,y0+L*u,-.07),*(k if s.t!='headset' else (4,3)),2.,flip=sd>0)
        for y in(y0-.02,y1+.02):   # barge boards
            q=[surf(sd,t,y,.012) for t in(0,.33,.66,1)]
            for a,b in zip(q,q[1:]): s.beam(a-V3((0,0,.05)),b-V3((0,0,.05)),.05,.24,'timber/weathered',up=(b-a).cross(V3((0,1,0))),segs=1,ch=.008,moss=.25)
    n=8 if s.full else 2
    for i in range(n):
        a,b=y0+L*i/n-.05,y0+L*(i+1)/n+.05
        for sd in(-1,1): p,q=surf(sd,1,a,.045),surf(sd,1,b,.045); s.beam(p+V3((sd*.075,0,-.055)),q+V3((sd*.075,0,-.055)),.20,.028,'timber/weathered',up=V3((sd*.75,0,.65)),segs=1,ch=.005,moss=.6)
    if spike and s.t!='far':
        for y in(y0,y1): p=surf(1,1,y,0); s.beam(p-V3((0,0,.5)),p+V3((0,0,.55)),.09,.09,segs=1,taper=.6); [iron(s,p+V3((0,0,.5+.42*i)),p+V3((0,0,.92+.42*i)),V3((1,0,0)),.030-.011*i,.022-.008*i) for i in range(2)]
    return surf
def gable(s,cx,y,out,half,z,rise,sag,win='dark',boards=True):
    """the end wall under the roof, boarded"""
    w=.21 if s.pc else .42 if s.full else half; x=-half; o=V3((0,out,0)); hole=(-.34,.34,z+.75,z+1.55)
    while x<half-.01:
        ww=min(half-x,w*(.8+.4*s.r.random()) if s.full else w); c=x+ww/2; top=z+rise*(1-abs(c)/half)-.12; b=z-.06-.05*s.r.random()*s.full
        for a,t in ([(b,top)] if not(hole[0]<c<hole[1]) or not s.full else [(b,hole[2]),(hole[3],top)]):
            if t-a>.05:
                if s.t in('far','hit'): X0,X1=x,x+ww; h=lambda q:z+rise*(1-abs(q)/half)-.06; V=[V3((cx+X0,y,b)),V3((cx+X1,y,b)),V3((cx+X1,y,h(X1))),V3((cx+X0,y,h(X0)))]; s.add('timber/brown',V,[(0,1,2,3) if out<0 else (3,2,1,0)],[(b/2,X0/2),(b/2,X1/2),(h(X1)/2,X1/2),(h(X0)/2,X0/2)] if out<0 else [(h(X0)/2,X0/2),(h(X1)/2,X1/2),(b/2,X1/2),(b/2,X0/2)])
                else: s.beam((cx+c,y,a),(cx+c+s.j(.004),y,t),ww-.008,.034,'timber/brown',up=o,ch=.004,segs=1,damp=.15)
        x+=ww
    if s.full:
        window(s,lambda a,b,d=0:V3((cx+a,y+out*(d+.015),b)),o,*hole,win)
    else: s.p.random(4)      # the plain versions skip this window but must still draw its four numbers
    s.beam((cx-half,y+out*.05,z),(cx+half,y+out*.05,z),.20,.22,up=o,segs=3); s.t!='far' and s.beam((cx-half*.42,y+out*.05,z+rise*.585),(cx+half*.42,y+out*.05,z+rise*.585),.15,.12,up=o)
def chimney(s,x,y,z0,z1,w=.85,d=.70):
    n=lambda L:max(1,int(L/.22)) if s.pc else max(1,int(L/2.2)); sd=s.p.random()*30; c=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    for i in range(4):
        a,b=c[i],c[(i+1)%4]; o=((a[0]+b[0])/2/(w/2) if abs(a[0]-b[0])<.01 else 0,(a[1]+b[1])/2/(d/2) if abs(a[1]-b[1])<.01 else 0)
        def f(u,v,a=a,b=b,o=o): k=1-.16*v*(v>.55)*(1 if 0 else min(1,(v-.55)/.1)) if v>.55 else 1; p=V3((x+(a[0]+(b[0]-a[0])*u)*k,y+(a[1]+(b[1]-a[1])*u)*k,z0+(z1-z0)*v)); q=noise.noise(p*4.3+V3((sd,0,0)))*.028 if s.pc and 0<u<1 else 0; return p+V3((o[0]*q,o[1]*q,0))
        s.sheet('stone/slates',f,n(math.dist(a,b)),n(z1-z0),2.5,lambda u,v:.35*(1-v)+.25*(v>.93),lambda u,v:.5*(1-v),uvs=(i*.31,0))
    s.block((x,y,z1+.05),w*.98,d*1.02,.12,rough=.012,moss=.5); [s.block((x+q*w*.27,y,z1+.19),w*.22,d*.7,.18,rough=.015) for q in(-1,1)]; s.block((x,y,z1+.31),w*.92,d*.96,.07,rough=.012,moss=.6)
def build(s,W=5.0,D=7.2,style='forest',H1=2.35,H2=2.05,jet=.30,rise=4.1,sag=.16,lit=1,storeys=2):
    fen=style=='fen'; z=1.05 if fen else .55; r=s.r; x0,y0=-W/2,-D/2
    if fen:      # tarred piles, cross-braced, a landing and steps
        X=split(W,1.7); Y=split(D,1.8)
        for x in X:
            for y in Y: s.beam((x0+x,y0+y,-.6),(x0+x+s.j(.03),y0+y,z+.05),.24,.24,'timber/tarred' if 0 else 'timber/weathered',segs=2,damp=1,up=(0,1,0))
        for y in Y: s.beam((x0-.15,y0+y,z-.05),(-x0+.15,y0+y,z-.05),.20,.24,segs=3,damp=.8)
        if s.full: [s.beam((x0+a,y0+D*q,.1),(x0+b,y0+D*q,z-.15),.10,.12,segs=1,damp=.9) for q in(0,1) for a,b in((0,1.6),(W,W-1.6))]
        n=int((W+.1)/.24) if s.full else 1
        for i in range(n): w=(W+.4)/n; s.beam((x0-.2+w*(i+.5),y0-1.35,z+.10),(x0-.2+w*(i+.5),y0+.06,z+.10),w-.012,.045,'timber/brown',up=(0,0,1),segs=1,ch=.004,damp=.6,moss=.2)
        for x in(x0-.1,-x0+.1): s.beam((x,y0-1.28,-.5),(x,y0-1.28,z+1.0),.16,.16,damp=.7,up=(0,1,0)); 
        s.beam((x0-.1,y0-1.28,z+.02),(-x0+.1,y0-1.28,z+.02),.16,.18,segs=3,damp=.6); s.full and s.beam((x0+1.7,y0-1.28,z+.95),(-x0+.1,y0-1.28,z+.95),.09,.10,segs=3)
        for i in range(5): s.beam((x0+.15,y0-1.42-.24*i,z-.12-.20*i),(x0+1.45,y0-1.42-.24*i,z-.12-.20*i),.27,.055,'timber/brown',up=(0,0,1),segs=1,damp=.7,moss=.2)
    else:
        n=lambda L:max(1,int(L/.25)) if s.pc else max(1,int(L/2.5)); sd=r.random()*40; c=[(x0-.06,y0-.06),(-x0+.06,y0-.06),(-x0+.06,-y0+.06),(x0-.06,-y0+.06)]
        for i in range(4):
            a,b=V3((*c[i],0)),V3((*c[(i+1)%4],0)); o=(b-a).cross(V3((0,0,1))).normalized(); s.sheet('stone/slates',lambda u,v,a=a,b=b,o=o:a.lerp(b,u)+V3((0,0,-.25+(z+.27)*v))+o*(.05*(1-v)+(noise.noise(V3((u*(b-a).length*3,v*2,sd+i)))*.03 if s.pc and 0<u<1 else 0)),n((b-a).length),max(1,n(.8)),2.5,lambda u,v:.55*(1-v)+.15,lambda u,v:1-v*.6)
        s.sheet('stone/slates',lambda u,v:V3((c[0][0]+(c[1][0]-c[0][0])*u,c[0][1]+(c[2][1]-c[0][1])*v,z+.018)),1,1,2.5); s.block((x0+1.38,y0-.36,.12),1.35,.60,.30,rough=.02,moss=.3,damp=.7); s.block((x0+1.38,y0-.16,.32),1.2,.36,.26,rough=.02,moss=.2,damp=.6)
    b=fen; hole_f=[(.85,1.92,.0,1.95,'door'),(W-1.75,W-.75,.95,1.85,'lit' if lit>=1 else 'dark')]
    F=((x0,y0,z),(1,0,0),(0,-1,0)); Bk=((-x0,-y0,z),(-1,0,0),(0,1,0)); Lf=((x0,-y0,z),(0,-1,0),(-1,0,0)); Rt=((-x0,y0,z),(0,1,0),(1,0,0))
    wall(s,*F,W,H1,hole_f,boards=b); wall(s,*Bk,W,H1,[(W-2.0,W-1.1,.95,1.8,'dark')],boards=b); wall(s,*Lf,D,H1,[(1.6,2.5,.95,1.8,'dark')],boards=b); wall(s,*Rt,D,H1,[(3.0,3.9,.95,1.8,'lit' if lit>=3 else 'dark')],boards=b)
    z2=z+H1; hw,hd=W/2,D/2
    if storeys>=2:
        hd=D/2+jet; hw=W/2+jet*.6; k=split(2*hw,.72 if s.full else 5)
        for y,o in((-hd,-1),(hd,1)):
            for x in k: s.t!='far' and s.beam((-hw+x,y-o*.75,z2+.09),(-hw+x,y+o*.10,z2+.09),.15,.18,segs=1,up=(0,0,1))
            if s.full:
                for x in(-hw+.12,0,hw-.12): s.beam((x,y-o*(jet+.03),z2-.62),(x,y-o*.05,z2+.02),.12,.14,segs=2,up=(1,0,0))
        s.sheet('timber/brown',lambda u,v:V3((-hw+2*hw*u,-hd+2*hd*v,z2+.03)),1,1,2.,flip=True); z2+=.18; w2,d2=2*hw,2*hd
        wall(s,(-hw,-hd,z2),(1,0,0),(0,-1,0),w2,H2,[(w2/2-1.45,w2/2-.55,.75,1.62,'lit' if lit>=2 else 'dark'),(w2/2+.55,w2/2+1.45,.75,1.62,'dark')]); wall(s,(hw,hd,z2),(-1,0,0),(0,1,0),w2,H2,[(w2/2-.5,w2/2+.5,.75,1.6,'dark')]); wall(s,(-hw,hd,z2),(0,-1,0),(-1,0,0),d2,H2,[(1.5,2.3,.75,1.55,'dark'),(5.2,6.0,.75,1.55,'dark')]); wall(s,(hw,-hd,z2),(0,1,0),(1,0,0),d2,H2,[(2.4,3.2,.75,1.55,'dark')]); z2+=H2
    roof(s,0,-hd-.42,hd+.42,hw,z2,rise,sag); 
    for y,o in((-hd,-1),(hd,1)): gable(s,0,y,o,hw,z2,rise,sag,'dark')
    a,b_=s.p.random(2); chimney(s,hw+.30 if a<.5 else -hw-.30,(b_-.5)*D*.44,0 if not fen else -.3,z2+rise*.98+.25)
