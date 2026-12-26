"""Stone: one stone, a dry wall, stones on the face of a wall, dressed corners and surrounds, a chimney.
Mortared walls of their own come from the form layer: s.masonry (form.py)."""
from forge.bench import *
ST=('stone/hewn','stone/face','stone/face-dark'); SZ={'stone/hewn':1.6,'stone/face':1.5,'stone/face-dark':1.5,'stone/slates':2.5}; RU,RD='stone/rubble','stone/rubble-dark'; QU='stone/hewn'
pick_=lambda q:ST[int(q*3)%3]
@part('stone','single stone','One stone','a single split or squared stone in one skin, corners knocked off, no two alike',['rock', 'block', 'boulder'],['stone', 'wall'])
def stone(s,c,X,Y,Z,l,w,h,m,skip=(),rnd=None,moss=0,damp=0,rough=1.):
    """one split stone in one skin: flat beds, broken faces, no two corners alike. skip: sides nobody will see, as (axis, sign)"""
    if s.t=='far': return
    R=s.own(); sd=V3((R.random()*80,R.random()*9,0)); c=V3(c); n=3 if s.pc else 2; g=[-1,-.62,.62,1] if s.pc else [-1,0,1]; cut=R.random((8,3)); D=(l,w,h); key={};V=[];F=[];U=[]; o=R.random(2); sz=SZ.get(m,1.5); skew=(R.random(3)-.5)
    def pt(p):
        k=int(p[0]>0)*4+int(p[1]>0)*2+int(p[2]>0); e=[abs(a)>.99 for a in p]; ne=sum(e); q=[p[i]*D[i]/2 for i in range(3)]; b=min(l,w,h)
        for i in range(3): q[i]-=math.copysign((min(b*(.10+.30*cut[k,i]),.067*b+.060*D[i]) if ne==3 else b*.10 if ne==2 else 0)*(1 if s.pc else .42)*(1 if e[i] else 0),p[i])*rough      # a corner never goes in past the edges round it: it did, and left a little folded ear
        q[0]+=skew[0]*.22*l*p[2]*.5; q[2]+=skew[1]*.16*h*p[0]; q[1]+=skew[2]*.14*w*p[0]
        v=V3(q); v+=noise.noise_vector(v*8+sd)*b*.13*rough+(noise.noise_vector(v*23+sd)*b*.05*rough if s.pc else V3()); return c+X*v.x+Y*v.y+Z*v.z
    for ax in range(3):
        for sg in(-1,1):
            if (ax,sg) in skip: continue
            a1,a2=(ax+1)%3,(ax+2)%3; W=[]
            for j in g:
                for i in g:
                    p=[0,0,0]; p[ax]=sg; p[a1]=i*sg; p[a2]=j; t=tuple(round(a,2) for a in p)
                    if t not in key: key[t]=len(V); V.append(pt(p))
                    W.append((key[t],(p[a1]*D[a1]/2,p[a2]*D[a2]/2) if a1==0 or a2!=0 else (p[a2]*D[a2]/2,p[a1]*D[a1]/2)))
            for j in range(n):
                for i in range(n): f=[W[j*(n+1)+i],W[j*(n+1)+i+1],W[(j+1)*(n+1)+i+1],W[(j+1)*(n+1)+i]]; F.append(tuple(q[0] for q in f)); U+=[(o[0]+q[1][0]/sz+ax*.31,o[1]+q[1][1]/sz) for q in f]
    s.add(m,V,F,U,rnd if rnd is not None else R.random(),moss,damp)
@part('stone-wall-dry','dry stone wall','Dry-stone wall','a wall laid stone by stone without mortar, two faces, a dark core, cope stones on top, any height, any holes',['field wall', 'retaining wall'],['stone', 'wall', 'field'])
def lay(s,W,top,T=.50,T1=.38,coarse=1.,holes=(),cope=True,z0=-.25,moss=.4,ends=(0,0),flush=False,core='stone/sooted',faces=(-1,1)):
    """x from 0 to W, faces at y = -+T/2, thinning to T1 at the top. top(x) is its height. holes (x0,x1,z0,z1) go right through and get a lintel. ends 1: a built end, shown; 0: another wall carries on"""
    H=max(top(W*i/24) for i in range(25)); th=lambda z:T+(T1-T)*max(0,min(1,z/H)); sd=s.off; bul=lambda x,z,sg:.035*nz(x*1.1+sd,z*1.4,sg*3)*(0 if flush else 1); hol=list(holes); inh=lambda x,z:any(a-.01<x<b+.01 and c-.01<z<d+.01 for a,b,c,d in hol)
    ground=.8
    if s.t in('far','hit'):
        nx=max(2,int(W/(.26 if s.t=='far' else .13))); X=sorted({round(W*i/nx,3) for i in range(nx+1)}|{h[k] for h in hol for k in(0,1)}); tp=top; top=(lambda x:tp(x)+(.03 if s.t=='hit' and tp(x)<H*.9 else 0)); cz=.12 if cope and s.t=='hit' else .11 if cope else 0
        for a,b in zip(X,X[1:]):
            xm=(a+b)/2; hs=[h for h in hol if h[0]-.001<=a and b<=h[1]+.001]; sp=[]; z=z0
            for h in sorted(hs,key=lambda h:h[2]): (sp.append((z,h[2],h[2])) if h[2]>z+.02 else 0); z=h[3]
            cc=lambda x:(cz+(.07*nz(x*7.3+sd,3,3) if s.t=='far' else 0)) if top(x)>H*.86 else 0; ta,tb=top(a)+cc(a),top(b)+cc(b); (sp.append((z,max(z,ta),max(z,tb))) if max(ta,tb)>z else 0)
            for za,p,q in sp:
                k=max(1,round((max(p,q)-za)/(.6 if s.t=='far' else .3)))
                for sg in(-1,1):
                    f=lambda i,j:(lambda x,z:V3((x,sg*(th(z)/2+bul(x,z,sg)),z)))(a+(b-a)*i,za+((p+(q-p)*i)-za)*j); s.sheet('stone/slates' if s.t=='far' else ST[0],f,1,k,2.5,None,lambda i,j:.4*(1-j),flip=sg>0,rnd=.5,uvs=(a/2.5+sd,za/2.5))
                f=lambda i,j:(lambda x,z:V3((x,(j*2-1)*(th(z)/2+.0),z)))(a+(b-a)*i,p+(q-p)*i); s.sheet(ST[0],f,1,1,1.6,rnd=.6)
        for x,sg in((0,-1),(W,1)):
            t=top(x)+(cz if top(x)>H*.86 else 0); t>.05 and s.sheet(ST[0],lambda i,j:V3((x,(i*2-1)*th(j*t)/2,z0+(t-z0)*j)),1,1,2.5,rnd=.5,flip=sg<0)
        for a,b,c,d in hol:
            for x,fl in((a,False),(b,True)): s.sheet(ST[0],lambda i,j:V3((x,(i*2-1)*T/2,max(c,z0)+(d-max(c,z0))*j)),1,1,2.5,rnd=.5,flip=fl)
            s.sheet(ST[0],lambda i,j:V3((a+(b-a)*i,(j*2-1)*T/2,d)),1,1,2.5,rnd=.5,flip=True)
        return
    # the hearting: a dark mass inside, so no daylight comes through the joints
    X=sorted({round(W*i/max(2,int(W/.3)),3) for i in range(max(2,int(W/.3))+1)}|{h[k] for h in hol for k in(0,1)}); ins=.075
    for a,b in zip(X,X[1:]):
        hs=[h for h in hol if h[0]-.001<=a and b<=h[1]+.001]; z=z0
        for lo,hi in [(z0 if i==0 else sorted(hs,key=lambda h:h[2])[i-1][3],h[2]) for i,h in enumerate(sorted(hs,key=lambda h:h[2]))]+[(max([h[3] for h in hs],default=z0),None)]:
            p,q=(hi,hi) if hi is not None else (lambda d:(max(lo,top(a)-d),max(lo,top(b)-d)))(.13+min(.16,.30*abs(top(b)-top(a))/(b-a)))
            if max(p,q)<=lo+.01: continue
            for sg in(-1,1): s.sheet(core,lambda i,j:V3((a+(b-a)*i,sg*(th(0)/2-ins),lo+((p+(q-p)*i)-lo)*j)),1,1,1.6,flip=sg>0,rnd=.15,damp=lambda i,j:.6)
            s.sheet(core,lambda i,j:V3((a+(b-a)*i,(j*2-1)*(th(0)/2-ins),p+(q-p)*i)),1,1,1.6,rnd=.2)
    if s.t=='headset' and z0<-.3:      # the footing is one solid band, or sloping ground shows through the lowest joints
        t0=th(0)/2+.012; zt=.32; g=[(0.,W)]
        for h in sorted(hol):
            if h[2]<zt: a,b=g.pop(); g+=[(a,h[0]),(h[1],b)]
        for a,b in g:
            for sg in(-1,1): s.sheet(ST[2],lambda i,j:V3((a+(b-a)*i,sg*(t0+.02*nz((a+(b-a)*i)*2+sd,j,sg)),z0+(zt+.04*nz((a+(b-a)*i)*3+sd,5,sg)-z0)*j)),max(2,int((b-a)/.4)),1,1.6,flip=sg>0,rnd=.4,damp=lambda i,j:.8)
            s.sheet(ST[2],lambda i,j:V3((a+(b-a)*i,(j*2-1)*t0,zt+.01)),max(2,int((b-a)/.4)),1,1.6,rnd=.4,damp=lambda i,j:.6)
            for x,sg in((a,-1),(b,1)): s.sheet(ST[2],lambda i,j:V3((x,(i*2-1)*t0,z0+(zt-z0)*j)),1,1,1.6,rnd=.4,flip=sg<0,damp=lambda i,j:.8)
    for x,sg in((.12,-1),(W-.12,1)):      # and it is closed at each end
        t=top(x)-.14; t>z0+.05 and s.sheet(core,lambda i,j:V3((x,(i*2-1)*(th(0)/2-ins),z0+(t-z0)*j)),1,2,1.6,rnd=.15,flip=sg<0,damp=lambda i,j:.6)
    P=s.p; z=z0 if ends[0] or ends[1] else -.06; prev=[[],[]]; row=0
    while z<H-.02:
        h=(.20-.08*max(0,z)/H)*coarse*(.62+.62*P.random()); h=H-z if H-z-h<.06 else h
        for q_,sg in enumerate(faces):
            x=-.03*P.random() if not ends[0] else 0.; J=[]
            while x<W-.03:
                r=P.random(8); l=h*(1.15+2.1*r[0]**1.2); l=max(.10,min(.58,l)); near=[j for j in prev[q_] if abs(j-(x+l))<.045]; l+=.075 if near else 0; end=W+(.03*r[7] if not ends[1] else 0); l=end-x if end-x-l<.11 else l; xm=x+l/2; J.append(x+l); two=r[1]<.20 and h>.12; e0,e1=x<.02,x+l>W-.03
                for k in range(2 if two else 1):
                    hh=h/2 if two else h; zc=z+hh*(k+.5); lim=min(top(max(0,min(W,x+.04))),top(max(0,min(W,x+l-.04))))
                    # shorten a stone that would stand in a doorway
                    xa,xb=x,x+l
                    for a,b,c,d in hol:
                        if zc+hh*.3>c and zc-hh*.3<d:
                            if xa>=a-.02 and xb<=b+.02: xa=xb=0
                            elif xa<a<xb<=b+.3: xb=a
                            elif a-.3<=xa<b<xb: xa=b
                            elif xa<a and xb>b: xb=a
                    if xb-xa<.05 or zc+hh*.45>lim+.05*r[6]: continue
                    dp=th(zc)*(.50+.06*r[2]); a_=(r[3]-.5)*.07; tl=(r[4]-.5)*.07; lx=(xb-xa)-.007; XV=V3((math.cos(a_)*math.cos(tl),math.sin(a_),math.sin(tl))); YV=(V3((0,1,0))-XV*XV.y).normalized(); ZV=XV.cross(YV); yy=sg*(th(zc)/2-dp/2+bul(xm,zc,sg)+.028*(r[5]-.45)); jam=any(abs(xa-b)<.02 or abs(xb-a)<.02 for a,b,c,d in hol)
                    topmost=zc+hh*1.6>min(lim,H); sk=[] if zc+hh*2.6>min(lim,H) else [(1,-sg)]; (0 if topmost else sk.append((2,1) if s.t!='pc' else (2,9))); sk.append((2,-1) if not s.pc or zc<.1 else (2,9)); 
                    if not s.pc and not(e0 or e1 or jam or topmost): sk+=[(0,1),(0,-1)] if hh<.10 else []
                    stone(s,((xa+xb)/2,yy,zc),XV,YV,ZV,lx,dp,hh-.006,ST[0] if r[2]<.5 else ST[1] if r[2]<.8 else ST[2],skip=sk,rnd=.15+.75*r[7],moss=moss*max(0,(zc/H)*.6+.5*r[6]-.35),damp=max(0,.75-zc*1.2))
                x+=l
            prev[q_]=J
        z+=h
    for a,b,c,d in hol:      # a long stone over each opening
        for sg in(-1,1): r=P.random(3); hh=.13+.05*r[0]; stone(s,((a+b)/2+(r[1]-.5)*.06,sg*(th(d)/2-.10),d+hh/2-.004),V3((1,0,0)),V3((0,1,0)),V3((0,0,1)),b-a+.34,.235,hh,ST[1],rnd=.5+.3*r[2])
    # where it has come down the inside shows: small packing stones, any way up
    K_=np.random.default_rng(s.seed*31+int(W*100)); x=.03; full_=max(top(W*i/24) for i in range(25))
    while x<W-.03:
        t=top(x)
        if t<full_*.93 and not inh(x,t-.05) and t>.08:
            for k in range(3 if s.pc else 2): q=K_.random(9); l=.10+.13*q[0]; a=q[1]*6.28; X_=V3((math.cos(a),math.sin(a),(q[2]-.5)*.7)).normalized(); Z_=(V3(((q[3]-.5)*.6,(q[4]-.5)*.6,1))); Z_=(Z_-X_*X_.dot(Z_)).normalized(); stone(s,(x+(q[5]-.5)*.07,(q[6]-.5)*(th(t)-.20),t-.10+.05*q[7]),X_,Z_.cross(X_),Z_,l,l*.75,l*(.45+.3*q[8]),pick_(q[8]),skip=(),rnd=.1+.6*q[2],damp=.3)
        x+=.085 if s.pc else .12
    if cope:
        x=.02
        while x<W-.05:
            r=P.random(6); t=.06+.075*r[0]; hh=.13+.09*r[1]+.05*(r[4]>.85); z=top(min(W,x+t/2))-.02; sl=abs(top(min(W,x+.12))-top(max(0,x-.12)))
            if z>H*.86 and sl<.09 and r[2]>.06: a=.20+.55*(r[3]-.4)*(1 if r[5]>.7 else .5); XV=V3((math.cos(a),0,-math.sin(a))); stone(s,(x+t/2,(r[4]-.5)*.05,z+hh*.46),XV,V3((0,1,0)),V3((math.sin(a),0,math.cos(a))),t,T1*(.88+.24*r[5]),hh,ST[1] if r[5]<.6 else ST[0],skip=[],rnd=.2+.7*r[4],moss=moss*.8*r[3])
            x+=t+.012
@part('stones-fallen','fallen stones','Fallen stones','stones that have come down and lie where they rolled',['rubble', 'debris'],['stone', 'ruin'])
def loose(s,n,cx,cy,rx,ry,big=.30):
    """stones that have come down: flat side to the ground, thick near the wall, a few that rolled"""
    P=np.random.default_rng(int(s.seed*7919+abs(cx)*1000+abs(cy)*77+n)); put=[]      # its own dice, so every version drops the same stones
    for i in range(n):
        for _ in range(12):
            q=P.random(9); d=q[0]**.8; a=q[1]*6.283; l=.11+(big-.11)*q[2]**1.5; w=l*(.6+.3*q[3]); h=l*(.28+.3*q[4]); x,y=cx+math.cos(a)*rx*d,cy+math.sin(a)*ry*d
            if all((x-X)**2+(y-Y)**2>((l+L)*.44)**2 for X,Y,L in put): break
        else: continue
        put.append((x,y,l)); t=q[5]*6.283; tx,ty=(q[6]-.5)*.5,(q[7]-.5)*.5; X=V3((math.cos(t),math.sin(t),tx)).normalized(); Z=(V3((-ty*math.sin(t),ty*math.cos(t),1))-X*X.dot(V3((-ty*math.sin(t),ty*math.cos(t),1)))).normalized()
        stone(s,(x,y,h*.36),X,Z.cross(X),Z,l,w,h,pick_(q[8]),skip=[(2,-1)] if not s.pc else (),rnd=.2+.7*q[3],moss=.25*q[4],damp=.4)
@part('stone-facing','stone facing on a wall','Stone facing','stones that stand out of a wall that is already there, in wandering courses set in mortar',['rubble wall', 'masonry'],['stone', 'wall'])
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
@part('wall-broken-top','broken wall top','Broken wall top','loose stones along the top of a wall that has come down',['ruin'],['stone', 'ruin'])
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
@part('stone-squared','squared upright stone','Squared stone','a stone a mason has squared, flat faces and knocked edges',['ashlar'],['stone'])
def squared(s,c,X,a,b,h,m,rough=.26):
    """a stone a mason has squared: flat faces, edges knocked, the same in every version"""
    if s.full and not near(s): return s.block(c,a,b,h,m=m,rough=0,k=1)      # seen from across a field
    X=V3(X); Z=V3((0,0,1)); stone(s,c,X,Z.cross(X),Z,a,b,h,m,rough=rough)
@part('quoins','corner stones','Corner stones','long and short dressed stones up the corner of a wall',['quoin'],['stone', 'wall'])
def quoins(s,x,y,z1,sx,sy,m=QU,z0=-.1):
    """long and short dressed stones up a corner. sx,sy: which way is out"""
    if s.t=='far': return
    z=z0; i=0; q=s.p.random((40,3))
    while z<z1-.12:
        h=.24+.10*q[i%40,0]; a,b=(.56,.30) if i%2 else (.30,.56); a*=.88+.25*q[i%40,1]; b*=.88+.25*q[i%40,2]; squared(s,(x-sx*(a/2-.045),y-sy*(b/2-.045),z+h/2),V3((1,.012*(q[i%40,1]-.5),0)).normalized(),a,b,h-.012,m); z+=h; i+=1
@part('stone-dressed','dressed stone in any position','Dressed stone','a squared stone laid at any angle',['ashlar'],['stone'])
def dressed(s,c,X,Y,Z,w,h,d,m=QU,size=2.5):
    """a squared stone in any position: X along, Y out, Z up"""
    c,X,Y,Z=V3(c),V3(X)*w/2,V3(Y)*d/2,V3(Z)*h/2; o=s.r.random(2)*3
    for a,b,n,la,lb in((X,Z,Y,w,h),(-X,Z,-Y,w,h),(-Y,Z,X,d,h),(Y,Z,-X,d,h),(X,Y,-Z,w,d),(X,-Y,Z,w,d)):
        V=[c+n-a-b,c+n+a-b,c+n+a+b,c+n-a+b]; f=(0,1,2,3) if (V[1]-V[0]).cross(V[2]-V[0]).dot(n)>0 else (3,2,1,0); u=[(o[0],o[1]),(o[0]+la/size,o[1]),(o[0]+la/size,o[1]+lb/size),(o[0],o[1]+lb/size)]; s.add(m,V,[f],[u[i] for i in f])
@part('opening-surround','stone surround','Stone surround','dressed stones round a window or door, with a lintel and sill',['lintel', 'sill'],['stone', 'window', 'door'])
def surround(s,P,x0,x1,z0,z1,out,sill=True,m=QU):
    if s.t=='far': return
    O=V3(out); X=(P(1,1,1)-P(0,1,1)); X-=O*X.dot(O); X.z=0; X.normalize(); Z=V3((0,0,1)); B=lambda x,z,w,h,d:dressed(s,P(x,z,1)+O*.012,X,O,Z,w,h,d,m)
    B((x0+x1)/2,z1+.11,x1-x0+.44,.22,.16); sill and B((x0+x1)/2,z0-.06,x1-x0+.24,.13,.24); z=z0; i=0
    while z<z1-.03: h=min(z1-z,.34 if i%2 else .26); w=.20 if i%2 else .12; [B(x+sg*w/2,z+h/2,w,h-.015,.15) for x,sg in((x0,-1),(x1,1))]; z+=h; i+=1
@part('chimney','chimney','Chimney','a stone chimney stack with a shoulder, a cap and soot, that can smoke',['stack'],['stone', 'roof', 'house'])
def chimney(s,x,y,z0,z1,w=.85,d=.70,m='stone/slates',lit=True):
    n=lambda L:max(1,int(L/.22)) if s.pc else max(1,int(L/2.2)); sd=s.p.random()*30; c=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]; nk=.55
    Q,L,T=s.path(c,True); h=z1-z0
    def P(l,g,e=0): k=1-.16*min(1,max(0,(g/h-nk)/.1)); p=Q(l,0,e); return V3((x+p.x*k,y+p.y*k,z0+g))
    s.masonry(P,L,h,m,turns=T,closed=True,course=(.12,.24),long_=(.18,.46),moss=lambda l,g:s.mo*(.5*(1-g/h)+.35*(g>h*.93)),damp=lambda l,g:.5*(1-g/h),dark=lambda l,g:max(0,g/h-.86)*5)
    s.block((x,y,z1+.05),w*.98,d*1.02,.12,m=m,rough=.012,moss=.5*s.mo); [s.block((x+q*w*.27,y,z1+.19),w*.22,d*.7,.18,m=m,rough=.015) for q in(-1,1)]; s.block((x,y,z1+.31),w*.92,d*.96,.07,m=m,rough=.012,moss=.6*s.mo); lit and s.smokes((x,y,z1+.42))
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
