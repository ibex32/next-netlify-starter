"""A dry-stone field wall, laid stone by stone: two faces leaning together, a dark core, through-stones, and cope stones on edge along the top. Runs along x, both faces show.
what = run (joins the next at both ends), fall (the +x end has tumbled), gap (fallen in the middle), stub (both ends down), spill (loose stones only). lay() is for other recipes: any wall, any top, any holes."""
from forge.structure import *
ROUND=50; ST=('stone/hewn','stone/face','stone/face-dark'); SZ={'stone/hewn':1.6,'stone/face':1.5,'stone/face-dark':1.5,'stone/slates':2.5}
u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q); pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; nz=lambda *p:noise.noise(V3(p))
def life(r,what=None): return dict(what=what or pick(r,['run','run','fall','gap','stub']),L=u(r,2.2,3.2),H=u(r,.75,1.15),coarse=u(r,.8,1.35),moss=u(r,.05,.9),sag=u(r,0,.14))
def stone(s,c,X,Y,Z,l,w,h,m,skip=(),rnd=None,moss=0,damp=0,rough=1.):
    """one split stone in one skin: flat beds, broken faces, no two corners alike. skip: sides nobody will see, as (axis, sign)"""
    if s.t=='far': return
    R=s.own(); sd=V3((R.random()*80,R.random()*9,0)); c=V3(c); n=3 if s.pc else 2; g=[-1,-.62,.62,1] if s.pc else [-1,0,1]; cut=R.random((8,3)); D=(l,w,h); key={};V=[];F=[];U=[]; o=R.random(2); sz=SZ.get(m,1.5); skew=(R.random(3)-.5)
    def pt(p):
        k=int(p[0]>0)*4+int(p[1]>0)*2+int(p[2]>0); e=[abs(a)>.99 for a in p]; ne=sum(e); q=[p[i]*D[i]/2 for i in range(3)]; b=min(l,w,h)
        for i in range(3): q[i]-=math.copysign(b*((.10+.30*cut[k,i]) if ne==3 else .10 if ne==2 else 0)*(1 if s.pc else .42)*(1 if e[i] else 0),p[i])*rough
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
pick_=lambda q:ST[int(q*3)%3]
def build(s,what='run',L=2.6,H=.95,coarse=1.,moss=.4,sag=.05,cope=1):
    s.mo=moss; o=s.off; wav=lambda x:H-sag*math.sin(math.pi*x/L)**2+.03*nz(x*1.6+o,2,2); ease=lambda t:max(0.,min(1.,t))
    ragged=lambda x:.10*nz(x*5+o,7,1)
    if what=='spill': return loose(s,16,0,0,1.1,.7,.36)
    T={'run':wav,'fall':lambda x:wav(x)*(1 if x<L-1.25 else max(.06,1-ease((x-L+1.25)/1.2)**.8+ragged(x)*.9)),'gap':lambda x:wav(x)*(1 if abs(x-L/2)>.85 else max(.16,.20+.80*ease((abs(x-L/2)-.12)/.73)+ragged(x))),'stub':lambda x:wav(x)*max(.05,min(ease((x+.05)/.75),ease((L+.05-x)/.95))**.8+ragged(x)*.8*(min(x,L-x)<.8))}[what]
    with s.at((-L/2,0,0)): lay(s,L,T,coarse=coarse,moss=moss,cope=bool(cope))
    if s.t!='far' or 0:
        if what in('fall','stub'): loose(s,17,L/2-.15,.0,.75,.72)
        if what=='stub': loose(s,10,-L/2+.1,0,.6,.6)
        if what=='gap': loose(s,11,0,.55,.8,.42); loose(s,9,.1,-.55,.75,.4)
