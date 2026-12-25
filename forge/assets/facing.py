"""Real faces for big walls and roofs. For recipes whose walls are planes with a picture on them: stones that stand out of the plane, loose stones along a broken top, slates laid one at a time.
coursed() needs P(x,z,side), a point on the wall face; heads() the same; slated() needs surf(u,v), metres along and up the slope."""
from forge.structure import *; from forge.assets.drystone import stone
nz=lambda *p:noise.noise(V3(p)); RU,RD='stone/rubble','stone/rubble-dark'
def coursed(s,P,out,W,top,holes=(),keep=None,z0=-.35,course=(.10,.23),long_=(.16,.52),proud=(.004,.026),gap=.007,burnt=0,seed=0):
    """keep(x,z): is the wall bare here. Laid in wandering courses, thin ones slipped in, corners knocked off"""
    R=np.random.default_rng(s.seed*911+seed); O=V3(out).normalized()
    if not s.pc: course=(course[0]*1.42,course[1]*1.33); long_=(long_[0]*1.4,long_[1]*1.25)      # a headset gets fewer, larger stones
    H=max(top(W*i/40) for i in range(41)); pc=s.pc; z=z0; sd=s.off
    while z<H:
        h=course[0]+(course[1]-course[0])*R.random()**1.3; x=-R.random()*.2
        while x<W:
            q=R.random(12); l=long_[0]+(long_[1]-long_[0])*q[0]**1.3; l*=1.25 if h>.17 else .9; parts=[(z,z+h)] if q[1]>.22 or h<.14 else [(z,z+h*(.4+.2*q[2])),(z+h*(.4+.2*q[2]),z+h)]
            for i,(a,b) in enumerate(parts):
                xa,xb=max(.004,x),min(W-.004,x+l); w=.022*nz(x*.9+sd,z*2,1)+.018*nz(x*2.3,z*3,sd); a_,b_=a+w,b+w; cut=False
                for c,d,e,f in holes:
                    if b_>e-.02 and a_<f+.02:
                        if xa>=c-.03 and xb<=d+.03: cut=True
                        elif xa<c<xb: xb=c-.01
                        elif xa<d<xb: xa=d+.01
                t=min(top(min(W,max(0,xa+.02))),top(min(W,max(0,xb-.02)))); xm,zm=(xa+xb)/2,(a_+b_)/2
                if cut or xb-xa<.06 or a_>t-.05: continue
                if keep and not keep(xm,zm): continue
                b_=min(b_,t+.02); g=gap*(.6+q[3]); p=proud[0]+(proud[1]-proud[0])*q[4+i]; m=RD if q[6]<.34+.5*burnt*max(0,min(1,zm/2.4)) else RU; J=(q[7:11]-.5)*.055*min(1,(b-a)/.15); xs=[xa+g,xb-g]; zs=[a_+g*.8,b_-g*.8]; o=(q[1]*3+xm,q[5]*3); n=3 if pc else 1; gr=[0,.13,.87,1] if pc else [0,1]; V=[];F=[];U=[]; ins=min(.022,.18*(zs[1]-zs[0]))
                C=lambda u,v:(xs[0]+(xs[1]-xs[0])*u+(J[0]*(1-u)+J[1]*u)*(v-.5),zs[0]+(zs[1]-zs[0])*v+(J[2]*(1-v)+J[3]*v)*(u-.5))
                for k,(dp,it) in enumerate(((-.014,0),(p,ins*.7))):      # where it leaves the mortar, then its face
                    for v in gr:
                        for u in gr:
                            X,Z=C(u,v); e=(u in(0,1))+(v in(0,1))
                            if k: X+=(1 if u<.5 else -1)*it*(u in(0,1))*(1.5 if e==2 else 1); Z+=(1 if v<.5 else -1)*it*(v in(0,1))*(1.5 if e==2 else 1)
                            y=dp+(k*(.014*nz(X*7+sd,Z*7,q[2]*9)+.006*nz(X*21+sd,Z*21,q[2]*9)-.007*(e>0) if pc else 0)+k*(q[7+(u>.5)+2*(v>.5)]-.5)*.016); V.append(P(X,Z,1)+O*y); U.append((o[0]+X/1.5,o[1]+Z/1.5))
                N=n+1; f0=N*N
                for j in range(n):
                    for i_ in range(n): F.append((f0+j*N+i_,f0+j*N+i_+1,f0+(j+1)*N+i_+1,f0+(j+1)*N+i_))
                ring=[i_ for i_ in range(n)]+[j*N+n for j in range(n)]+[n*N+n-i_ for i_ in range(n)]+[(n-j)*N for j in range(n)]
                for i_ in range(len(ring)): (F.append((ring[i_],ring[(i_+1)%len(ring)],f0+ring[(i_+1)%len(ring)],f0+ring[i_])) if pc or i_ or zm>1.7 else 0)      # below eye level nobody sees the underside of a stone
                nn=(V[f0+n]-V[f0]).cross(V[f0+n*N]-V[f0]).dot(O); F=F if nn>0 else [f[::-1] for f in F]; s.add(m,V,F,[U[i_] for f in F for i_ in f],.12+.76*q[11],0,max(0,.7-zm*.6)*.8)
            x+=l
        z+=h
def heads(s,P,dx,out,W,top,T,full,seed=0,step=.26):
    """where a wall is broken its top is loose stones, not a cut edge. full: the height it once had"""
    if s.t=='far': return
    R=np.random.default_rng(s.seed*577+seed); D,O,Z=V3(dx).normalized(),V3(out).normalized(),V3((0,0,1)); x=.08
    while x<W-.05:
        t=top(x)
        if t<full-.16:
            for k in range(2):
                q=R.random(8); l=.20+.24*q[0]; h=.09+.13*q[1]; a=(q[2]-.5)*.9; X=(D*math.cos(a)+O*math.sin(a)+Z*(q[3]-.5)*.3).normalized(); Zz=(Z-X*X.z+O*(q[4]-.5)*.2).normalized(); c=P(x,t,1)-O*(T*(.24+.5*k)+.05*q[5]); stone(s,V3((c.x,c.y,t+h*.30-.03+.05*(q[6]>.8))),X,Zz.cross(X),Zz,l,.24+.08*q[7],h,RD if q[5]<.3 else RU,rnd=.15+.7*q[6],damp=.15)
        x+=step*(.8+.5*R.random())
def slated(s,surf,U0,U1,V0,V1,keep,exp=.21,w=.27,L=.40,m='roof/slate-one',seed=0):
    """each slate its own, half over the one below, a few slipped. keep(u,v): has it stayed on"""
    w,exp=(w,exp) if s.pc else (w*1.5,exp*1.27)
    R=np.random.default_rng(s.seed*733+seed); v=V0; k=0; e=.05
    while v<V1-.04:
        u=U0-(w*.5 if k%2 else 0)
        while u<U1:
            q=R.random(9); ww=w*(.78+.44*q[0]); a,b=max(U0,u),min(U1,u+ww-.007); u+=ww; um=(a+b)/2
            if b-a<.07 or not keep(um,min(V1,v+exp*.5)): continue
            c=surf(um,v); ax=(surf(um+e,v)-c).normalized(); up=(surf(um,v+e)-c).normalized(); n=ax.cross(up).normalized(); n=n if n.z>0 else -n; loose=q[4]>.965; sl=(q[2]-.5)*.035+(.30*(q[3]-.5) if loose else 0); dv=-.12*q[5] if loose else (q[5]-.5)*.02; t=.008+.007*q[1]; ln=min(L,V1-v+.02); up2=(up*math.cos(sl)+ax*math.sin(sl)); ax2=(ax*math.cos(sl)-up*math.sin(sl)); ch=.022*q[7]*(q[8]>.5)
            A=lambda x,y,h:c+ax2*(x-um)+up2*(y+dv)+n*(.052+h+.030*(1-y/L)+.004*q[6]+.02*loose); p=[A(a+ch,0,0),A(b-ch*.4,.006*q[0],0),A(b,ln,0),A(a,ln,0)]; p+=[A(a+ch,0,t),A(b-ch*.4,.006*q[0],t),A(b,ln,t),A(a,ln,t)]; F=[(4,5,6,7),(0,1,5,4)]+([(1,2,6,5),(3,0,4,7),(3,2,1,0)] if s.pc else []); rt=(p[1]-p[0]).cross(p[3]-p[0]).dot(n)>0; F=F if rt else [f[::-1] for f in F]; o=(q[1]*3,q[2]*3); s.add(m,p,F,[(o[0]+(p[i]-p[0]).dot(ax2)/1.1,o[1]+(p[i]-p[0]).dot(up2)/1.1-(.02 if i>3 else 0)) for f in F for i in f],.10+.80*q[3],.35*max(0,nz(um*1.2,v*1.2,s.off)),.1+.3*q[6])
        v+=exp; k+=1
