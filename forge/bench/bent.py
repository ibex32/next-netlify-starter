"""Bent, pressed, turned and stuffed things: wire, webbing, tube, tin, helmets, packs, tyres."""
from forge.bench import *
OL='iron/olive'
def spl(P,n):
    """a few points made into a curve"""
    if n<2: return P
    o=[]; L=len(P)
    for i in range(L-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(L-1,i+2)]
        for k in range(n): t=k/n; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in range(len(b))))
    return o+[P[-1]]
@part('cushion','stuffed or pressed box','Stuffed or pressed box','a box with rounded edges and sides that belly: a pack, a seat, pressed tin',['pad', 'pack', 'tin'],['cloth', 'metal'])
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
@part('cord','wire or cord along a curve','Wire or cord','wire, cord or a thin rod along a curve through a few points',['cable', 'rope', 'handle'],['wire', 'rope', 'metal'])
def pipe(s,P,R,m,k=6,n=4,size=.3,ends=True):
    """a wire, strap or cord along a curve through a few points"""
    P=[V3(p) for p in (spl([tuple(p) for p in P],n if s.pc else 2 if s.full else 1))]; k=max(5,round(k*1.15)) if s.pc and R_big(R) else (4 if not s.pc else 5) if s.full else 3; V=[];F=[];U=[]; up=None; run=0; rad=R if callable(R) else (lambda t:R)
    for i,p in enumerate(P):
        d=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); x=(up-d*up.dot(d)) if up else d.orthogonal(); x=x.normalized() if x.length>1e-6 else d.orthogonal().normalized(); up=x; y=d.cross(x); run+=(p-P[i-1]).length if i else 0; q=rad(i/(len(P)-1)); V+=[p+(x*math.cos(6.2832*j/k)+y*math.sin(6.2832*j/k))*q for j in range(k)]
        if i:
            for j in range(k): e=(j+1)%k; F.append(((i-1)*k+j,(i-1)*k+e,i*k+e,i*k+j)); a=run-(p-P[i-1]).length; U+=[(j*q*6.28/k/size,a/size),((j+1)*q*6.28/k/size,a/size),((j+1)*q*6.28/k/size,run/size),(j*q*6.28/k/size,run/size)]
    s.add(m,V,F,U,rnd=.45)
    if ends: s.add(m,V[:k]+V[-k:],[tuple(range(k))[::-1],tuple(range(k,2*k))],[(.05*math.cos(i),.05*math.sin(i)) for i in range(k)]*2,rnd=.45)
@part('webbing','webbing strap','Webbing strap','a flat strap following a curve',['belt', 'sling'],['cloth', 'leather'])
def strap(s,P,w,m='cloth/cord',t=.004,out=(0,0,1),n=6):
    """webbing: flat, following a curve"""
    P=[V3(p) for p in spl([tuple(p) for p in P],n if s.pc else 2)]; out=V3(out); run=0; V=[];F=[];U=[]
    for i,p in enumerate(P):
        d=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); x=d.cross(out); x=x.normalized() if x.length>1e-5 else d.orthogonal().normalized(); o=x.cross(d).normalized(); run+=(p-P[i-1]).length if i else 0; V+=[p-x*w/2-o*t/2,p+x*w/2-o*t/2,p+x*w/2+o*t/2,p-x*w/2+o*t/2]
        if i:
            for j in range(4): e=(j+1)%4; F.append((4*(i-1)+j,4*(i-1)+e,4*i+e,4*i+j)); a=run-(p-P[i-1]).length; U+=[(j*.05,a/.3),(j*.05+(.05),a/.3),(j*.05+.05,run/.3),(j*.05,run/.3)]
    s.add(m,V,F,U,rnd=.45)
@part('carved-length','carved length','Carved length','a shape carved along its length from cross sections: a gunstock, a hull, a haft',['stock', 'hull'],['timber', 'metal'])
def loft(s,S_,m,k=10,size=.9,n=4):
    """a shape carved along y: sections of (y, middle height, width, height, squareness)"""
    S_=spl(S_,n if s.pc else 1); k=max(12,fine(s,k)) if s.pc else 7; V=[];F=[];U=[]; sg=lambda a,e:math.copysign(abs(a)**e,a)
    for i,(y,z,w,h,e) in enumerate(S_):
        V+=[(sg(math.cos(6.2832*j/k),e)*w/2,y,z+sg(math.sin(6.2832*j/k),e)*h/2) for j in range(k)]
        if i:
            for j in range(k): q=(j+1)%k; F.append(((i-1)*k+j,(i-1)*k+q,i*k+q,i*k+j) if S_[i][0]>S_[i-1][0] else ((i-1)*k+q,(i-1)*k+j,i*k+j,i*k+q)); a,b=S_[i-1][0]/size,y/size; u=[(a,j*.04),(a,(j+1)*.04),(b,(j+1)*.04),(b,j*.04)]; U+=u if S_[i][0]>S_[i-1][0] else [u[1],u[0],u[3],u[2]]
    f0,f1=tuple(range(k)),tuple(range((len(S_)-1)*k,len(S_)*k)); dn=S_[-1][0]>S_[0][0]; F+=[f0[::-1] if dn else f0,f1 if dn else f1[::-1]]; U+=[(.02*math.cos(i),.02*math.sin(i)) for i in range(2*k)]; s.add(m,V,F,U,rnd=.45)
@part('rod','straight rod or tube','Rod or tube','a straight round bar, tube or tapered barrel',['pipe', 'bar', 'barrel'],['metal'])
def rod(s,a,b,R,m='iron/forged',k=8,R2=None,ends=True,size=.6):
    a,b=V3(a),V3(b); d=(b-a).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); k=fine(s,k); R2=R if R2 is None else R2; L=(b-a).length; V=[];F=[];U=[]
    c=lambda i:x*math.cos(2*math.pi*i/k)+y*math.sin(2*math.pi*i/k)
    V=[a+c(i)*R for i in range(k)]+[b+c(i)*R2 for i in range(k)]; N=[c(i) for i in range(k)]*2
    for i in range(k): j=(i+1)%k; F.append((i,j,k+j,k+i)); U+=[(i*6.28*R/k/size,0),((i+1)*6.28*R/k/size,0),((i+1)*6.28*R/k/size,L/size),(i*6.28*R/k/size,L/size)]
    s.add(m,V,F,U,rnd=.4)
    if ends:
        for P,fl in((V[:k],1),(V[k:],0)): f=tuple(range(k)); s.add(m,P,[f[::-1] if fl else f],[(.1*math.cos(i),.1*math.sin(i)) for i in range(k)],rnd=.4)
@part('turned-metal','turned metal','Turned metal','a round metal thing from its outline: a churn, a drum, a cap',['spun'],['metal'])
def lathed(s,prof,c=(0,0,0),m='iron/forged',k=12,size=.8,sm=1):
    k=fine(s,k); c=V3(c)
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        V=[];F=[];U=[]
        for i in range(k): a=2*math.pi*i/k; V+=[c+V3((math.cos(a)*r0,math.sin(a)*r0,z0)),c+V3((math.cos(a)*r1,math.sin(a)*r1,z1))]
        for i in range(k): j=(i+1)%k; F.append((2*i,2*j,2*j+1,2*i+1)); U+=[(i*r0*6.28/k/size,z0/size),((i+1)*r0*6.28/k/size,z0/size),((i+1)*r1*6.28/k/size,(z1+abs(r1-r0))/size),(i*r1*6.28/k/size,(z1+abs(r1-r0))/size)]
        s.add(m,V,F,U,rnd=.4)
def eased(s):
    b0=type(s).beam
    if s.pc: s.beam=lambda a,b,w,h,m='timber/weathered',up=(0,0,1),ch=.014,**k:b0(s,a,b,w,h,m,up=up,ch=max(ch,min(.006,min(w,h)*.16)) if ends_ok(k) else ch,**k)
ends_ok=lambda k:k.get('ends',True)
@part('turned-smooth','smooth pressed shell','Smooth pressed shell','a smooth thin shell from its outline, lined inside, round or oval: a helmet, a basin, a cup',['helmet', 'bowl'],['metal'])
def spun(s,prof,m,k,ov=(1,1),c=(0,0,0),n=3,size=.5,inner=None,thick=.004,crease=()):
    """turned from a smooth outline. inner: line it with this. crease: heights at which the outline has a real corner"""
    c=V3(c); P=[]; run=[]
    for i,p in enumerate(prof):
        run.append(p)
        if i in crease or i==len(prof)-1:
            P+=spl(run,n if s.pc else 1)[(1 if P else 0):]; run=[p]
    k=fine(s,k); 
    for sg,mt in((1,m),(-1,inner)):
        if not mt: continue
        V=[];F=[];U=[]; run_=0; L=len(P)
        for i,(r,z) in enumerate(P):
            q=max(0,r-(thick if sg<0 else 0)); run_+=math.dist(P[i],P[i-1]) if i else 0; V+=[c+V3((math.cos(6.2832*j/k)*q*ov[0],math.sin(6.2832*j/k)*q*ov[1],z-(thick if sg<0 and r<.8*max(a for a,_ in P) else 0))) for j in range(k)]
            if i:
                a=run_-math.dist(P[i],P[i-1]); Rm=max(x for x,_ in P)
                for j in range(k): e=(j+1)%k; f=((i-1)*k+j,(i-1)*k+e,i*k+e,i*k+j); u=[(j*6.28*Rm/k/size,a/size),((j+1)*6.28*Rm/k/size,a/size),((j+1)*6.28*Rm/k/size,run_/size),(j*6.28*Rm/k/size,run_/size)]; F.append(f if sg>0 else f[::-1]); U+=u if sg>0 else u[::-1]
        s.add(mt,V,F,U,rnd=.45)
@part('wheel-tyred','wheel with a rubber tyre','Tyred wheel','a road wheel with a rubber tyre, 1940s',['tire'],['wheel', '1940s'])
def tyre(s,c,R,w,ax=(1,0,0),m='rubber/tyre',hub=OL,k=16):
    c,ax=V3(c),V3(ax).normalized(); M_=ax.to_track_quat('Z','Y').to_matrix(); k=36 if s.pc else (20 if s.lod<1.3 else 12) if s.full else 6; pr=[(R*.60,-w*.34),(R*.66,-w*.46),(R*.86,-w*.5),(R*.97,-w*.36),(R,0),(R*.97,w*.36),(R*.86,w*.5),(R*.66,w*.46),(R*.60,w*.34)]; hb=[(R*.61,-w*.30),(R*.5,-w*.12),(R*.22,-w*.10),(R*.20,-w*.26),(0,-w*.28)]
    if not s.pc: pr=[pr[0],pr[2],pr[4],pr[6],pr[8]]
    for P,mt,fl in((pr,m,0),(hb,hub,1),([(a,-z) for a,z in hb],hub,0)):
        for (r0,z0),(r1,z1) in zip(P,P[1:]):
            V=[];F=[];U=[]
            for i in range(k): a=2*math.pi*i/k; V+=[c+M_@V3((math.cos(a)*r0,math.sin(a)*r0,z0)),c+M_@V3((math.cos(a)*r1,math.sin(a)*r1,z1))]
            for i in range(k): j=(i+1)%k; f=(2*i,2*j,2*j+1,2*i+1); F.append(f[::-1] if fl else f); u=[(i*R*.4,z0),((i+1)*R*.4,z0),((i+1)*R*.4,z1+abs(r1-r0)),(i*R*.4,z1+abs(r1-r0))]; U+=u[::-1] if fl else u
            s.add(mt,V,F,U,rnd=.4)
@part('lashing','lashing','Lashing','a few turns of rope binding two poles where they cross, with a loose end hanging',['binding','rope tie'],['rope','timber'])
def lash(s,c,A,B,R,r=.009,turns=4,m='rope/hemp',tail=.16):
    """c: where the poles cross. A and B: the way each runs. R: how far out the rope stands from c"""
    if s.t in('far','hit'): return
    c,A,B=V3(c),V3(A).normalized(),V3(B).normalized(); N=A.cross(B); N=N.normalized() if N.length>1e-3 else A.orthogonal().normalized(); q=s.own()
    for e in(-1,1):      # one lot goes over each diagonal, so together they make the cross you see on a real one
        D=(A+B*e).normalized(); K=D.cross(N).normalized(); w=r*1.9; n=int(turns*(10 if s.pc else 4)); P=[c+(N*math.cos(t)+K*math.sin(t))*R*(1.0+.06*nz(t*.5,s.off,e))+D*(w*(t/6.2832-turns/2)) for t in[6.2832*turns*i/n for i in range(n+1)]]
        if e==1 and tail: a=P[-1]; P+=[a+N*.02+V3((0,0,-tail*.4)),a+N*.03+V3((q.normal()*.02,q.normal()*.02,-tail))]
        pipe(s,P,r,m,k=5 if s.pc else 3,n=1)
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
