"""The ash-burners' pyre: a stone hearth with a raking hole, an iron grate over it, and split cordwood laid crosswise. Never any peat: their doctrine forbids it.
form = block (dressed stone), round (a drum of stone) or field (a village pyre on rough stones, no iron). state = laid (ready), part (still being stacked, wood beside it), spent (burnt out, still smoking) or swept (grate bare, ash raked out).
Nobody lies on it: what goes on top is the story's business. The flat boards on top of a laid one are 0.55 m wide."""
from forge.bench import *; from forge.bench.wright import *
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q); ST='stone/hewn'; SO='stone/sooted'; ASH='ground/ash'; CH='timber/charred'; FT=.36; SIZE.update({ST:1.6,SO:1.6,ASH:1.6,CH:1.})
def life(r,form=None):
    f=form or pick(r,['block','block','round','field']); return dict(form=f,state=pick(r,['laid','part','spent','swept']) if f!='field' else pick(r,['laid','spent']),W=u(r,2.1,3.3),D=u(r,1.15,1.6),H=u(r,.42,.95),high=u(r,.6,1.25),steps=pick(r,['end','back','none']),posts=int(r.random()*2),age=u(r,.2,1.),ash=u(r,.4,1.),tools=int(r.random()<.7),moss=u(r,0,.5))
def build(s,form='block',state='laid',W=2.5,D=1.3,H=.7,high=.9,steps='end',posts=1,age=.6,ash=.7,tools=1,moss=.2):
    s.mo=moss; s.wood='timber/weathered'; burnt=state in('spent','swept')
    if form=='field': W=min(W,2.6); H=.30; field(s,W,D,H,burnt)
    elif form=='round': W=max(W,2.3); drum(s,W*.56,H,burnt,steps)
    else: plinth(s,W,D,H,burnt,steps)
    w,d=(W*.84,D*.84) if form!='round' else (W*.80,min(D*.8,1.05)); zg=H+.24 if form!='field' else H+.02
    if form=='field' and state=='laid': [split(s,(-w/2-.12,y,.19),(w/2+.10,y,.20),.155,0,y*9,mo=.3) for y in(-d*.36,d*.36)]      # green logs to lift it off the ground and let the air in
    if form!='field': grate(s,w,d,H,zg,age if state!='laid' else age*.4,posts if form!='round' else 0,high)
    z=zg+.03
    if state=='laid': kindling(s,w,d,H if form!='field' else .05,zg,1.); top=stack(s,w,d,z,high); bier(s,w,d,top)
    elif state=='part': kindling(s,w,d,H,zg,.5); stack(s,w,d,z,.38,ragged=True); cord(s,W,D)
    elif state=='spent': spent(s,w,d,H,zg,ash,form)
    drifts(s,W if form!='round' else W*1.12,D if form!='round' else W*1.12,H,ash*(1. if burnt else .55),form,state)
    if tools and s.t!='far' and form!='field': rake(s,W,D if form!='round' else W*1.12,H)
def stone(s,c,dx,dy,dz,rot=0,m=ST,rough=.014,moss=0,damp=0,k=4):
    """a dressed block: flat faces, worn arrises, set a little out of true"""
    q=s.p.random(4); n=k if s.pc else 1; R=Matrix.Rotation(rot+(q[0]-.5)*.03,3,'Z')@Matrix.Rotation((q[1]-.5)*.02,3,'X'); c=V3(c)+V3(((q[2]-.5)*.014,(q[3]-.5)*.014,0)); sd=q[0]*80; h=V3((dx/2,dy/2,dz/2)); arr=.011
    def pt(p):
        e=[abs(a)>.99 for a in p]; x=V3([p[i]*(h[i]-(arr*.7 if sum(e)>1 and e[i] else 0)) for i in range(3)]) if s.pc else V3([p[i]*h[i]*.985 for i in range(3)]); return c+R@(x+(noise.noise_vector(x*4+V3((sd,0,0)))*rough if s.pc else V3()))
    g=[-1,-1+2*arr/.34,-.3,.3,1-2*arr/.34,1] if s.pc else [-1,1]; n=len(g)-1; rnd=s.r.random()
    for ax in range(3):
        for sg in(-1,1):
            def fn(a,b,ax=ax,sg=sg): p=[0,0,0]; p[ax]=sg; p[(ax+1)%3]=g[int(round(a*n))]*sg; p[(ax+2)%3]=g[int(round(b*n))]; return pt(p)
            s.sheet(m,fn,n,n,1.6,(lambda a,b:moss) if moss else None,(lambda a,b:damp) if damp else None,rnd=rnd)
def row(s,L,q0):      # lengths of the stones in a course
    out=[]; x=0
    while x<L-.05: l=.42+.40*s.p.random(); l=L-x if L-x-l<.30 else l; out.append((x,l)); x+=l
    return out
def plinth(s,W,D,H,burnt,steps):
    n=max(2,round(H/.25)); h=H/n; t=.30; core=.985
    s.beam((-W/2+.2,0,H*.5-.12),(W/2-.2,0,H*.5-.12),D-.4,H+.10,SO,ch=0,segs=1,ends=False) if s.t!='hit' or 1 else None
    mouth=.36
    for j in range(n):
        z=h*(j+.5)-(FT/2 if j==0 else 0); hh=h-.008+(FT if j==0 else 0); out=.05 if j==n-1 else .03 if j==0 else 0       # a footing and a lipped top course
        for e in(-1,1):
            for x,l in row(s,W+2*out,0):
                a,b=-W/2-out+x,-W/2-out+x+l; soot=burnt or j==n-1
                if e<0 and j<n-1 and a<mouth and b>-mouth:                                                       # the raking hole, front
                    for p,q in((a,-mouth),(mouth,b)):
                        if q-p>.05: stone(s,((p+q)/2,e*(D/2-t/2+out),z),q-p-.008,t,hh,m=ST,moss=s.mo*(j==0),damp=.4*(j==0))
                    continue
                stone(s,((a+b)/2,e*(D/2-t/2+out),z),l-.008,t,hh,m=SO if j==n-1 or(e<0 and burnt and abs((a+b)/2)<mouth+.45) else ST,moss=s.mo*(j==0),damp=.5*(j==0))
            for y,l in row(s,D-2*t,0): stone(s,(e*(W/2-t/2+out),-D/2+t+y+l/2,z),t,l-.008,hh,m=SO if j==n-1 else ST,moss=s.mo*(j==0),damp=.5*(j==0))
    s.beam((-mouth-.02,-D/2+t+.06,H*.45),(mouth+.02,-D/2+t+.06,H*.45),.03,H*.9,SO,ch=0,segs=1,damp=1)
    nx=max(3,round((W-.55)/.55)); 
    for i in range(nx):
        for k in range(2): x=-(W-.56)/2+(W-.56)*(i+.5)/nx; stone(s,(x,(k-.5)*(D-.56)/2,H-.075),(W-.56)/nx-.012,(D-.56)/2-.012,.10,m=SO)
    if steps!='none':
        ns=max(1,round(H/.24)-1)
        for i in range(ns):
            z=H*(ns-i)/(ns+1); r=.32*(i+1)
            if steps=='end': [stone(s,(W/2+.05+r-.16,y,z/2-.17),.33,.46,z+.34,moss=s.mo*.6,damp=.3) for y in(-.235,.235)]
            else: [stone(s,(x,D/2+.05+r-.16,z/2-.17),.46,.33,z+.34,moss=s.mo*.6,damp=.3) for x in(-.47,0,.47)]
def drum(s,R,H,burnt,steps):
    n=max(2,round(H/.25)); h=H/n; t=.32; k=max(11,round(2*math.pi*R/.58)); turned(s,SO,(0,0,-.1),(0,0,1),[(0,R-.16),(H+.02,R-.16)],20 if s.full else 12); mw=1
    for j in range(n):
        for i in range(k):
            a=2*math.pi*(i+.5*(j%2))/k-math.pi/2; q=s.p.random(); out=.05 if j==n-1 else 0
            if j<n-1 and abs(math.atan2(math.sin(a+math.pi/2),math.cos(a+math.pi/2)))<math.pi/k*1.02: continue
            stone(s,(math.cos(a)*(R-t/2+out),math.sin(a)*(R-t/2+out),h*(j+.5)-(FT/2 if j==0 else 0)),t,2*math.pi*(R-t*.35+out)/k-.006,h-.008+(FT if j==0 else 0),rot=a,m=SO if j==n-1 or(burnt and q<.25) else ST,moss=s.mo*(j==0),damp=.5*(j==0))
    n=max(5,round(R/.24)) 
    for i in range(k//2+1): a=2*math.pi*(i+.25)/(k//2+1); stone(s,(math.cos(a)*(R-t)*.62,math.sin(a)*(R-t)*.62,H-.05),(R-t)*.74,2*math.pi*(R-t)*.62/(k//2+1)-.01,.12,rot=a,m=SO)
    if steps!='none':
        ns=max(1,round(H/.24)-1)
        for i in range(ns): z=H*(ns-i)/(ns+1); [stone(s,(R+.02+.32*(i+1)-.16,y,z/2-.17),.36,.44,z+.34,moss=s.mo*.6,damp=.3) for y in(-.225,.225)]
def field(s,W,D,H,burnt):
    n=int(2*(W+D)/.47); q=s.p.random((60,4))
    for i in range(n):
        t=(i+.5)/n*2*math.pi; x,y=(W/2+.12)*math.copysign(abs(math.cos(t))**.7,math.cos(t)),(D/2+.12)*math.copysign(abs(math.sin(t))**.7,math.sin(t)); a=q[i%60]; r=.17+.13*a[0]*a[3]+.03*a[1]; sd=V3((s.off+i*3.3,a[1]*9,0)); nu,nv=(22,13) if s.pc else (12,7); N_=[(V3((g[0]-.5,g[1]-.5,g[2]-.45)).normalized(),.62+.34*g[3]) for g in s.p.random((11,4))]      # split faces: a rock is a ball with flats knocked off it
        def fn(u_,v): f=2*math.pi*u_; g=(v-.5)*math.pi; p=V3((math.cos(f)*math.cos(g),math.sin(f)*math.cos(g),math.sin(g))); k=min([1.12]+[d/max(p.dot(w_),.05) for w_,d in N_])+.10*noise.noise(p*2.4+sd); return V3((x,y,r*.22))+V3((p.x*r*1.25*k,p.y*r*k,p.z*r*.9*k*(1 if p.z>0 else 2.4)))
        s.sheet(SO if burnt and a[2]<.5 else ST,fn,nu,nv,1.6,(lambda u_,v:s.mo*1.4*max(0,v-.4)) if s.mo else None,lambda u_,v:.6*(1-v),span=(5.6*r,3*r))
def grate(s,w,d,H,zg,sag,posts,high):
    I='iron/forged'; q=s.p.random((40,3)); sg=lambda x,y:-.10*sag*math.cos(min(1,abs(2*x/w))*math.pi/2)**2*(1-.4*(2*y/d)**2)        # years of fire have let it down in the middle
    for y in(-d*.40,d*.40):
        for x in(-w*.42,0,w*.42): stone(s,(x,y,(H+zg-.04)/2),.22,.16,zg-H-.04,m=SO,k=3)
        K=6 if s.full else 3; tube(s,I,[(-w/2-.06+(w+.12)*i/K,y,zg-.03+sg(-w/2+w*i/K,y)) for i in range(K+1)],box(.05,.05,.008) if s.pc else box(.05,.05))
    n=int(w/.125)
    for i in range(n+1):
        x=-w/2+w*i/n; K=5 if s.pc else 2; b=(q[i%40][0]-.5)*.05*sag; 
        if q[i%40][1]<.07*sag: continue
        tube(s,I,[(x+b*math.sin(math.pi*j/K),-d/2-.03+(d+.06)*j/K,zg+sg(x,-d/2+d*j/K)) for j in range(K+1)],box(.028,.028,.005) if s.pc else box(.028,.028),up=(1,0,0) if 0 else (0,0,1))
    if posts:
        for a in(-1,1):
            for b in(-1,1): e=(q[a+b+5][2]-.5)*.10; top=zg+high+.22; X,Y=a*(w/2+.09),b*(d/2+.02); tube(s,I,[(X,Y,H-.02),(X+e*.4,Y,(H+top)/2),(X+e,Y+e*.6,top)],box(.045,.045,.008) if s.pc else box(.045,.045),up=(0,1,0)); s.pc and tube(s,I,[(X+e+.055*math.cos(t),Y+e*.6,top+.045+.055*math.sin(t)) for t in [2*math.pi*i/12 for i in range(13)]],circle(.010,5),up=(0,1,0),loop=True)
def split(s,a,b,R,kind,turn,burnt=False,mo=0):
    """a length of cordwood: 0 round, 1 cleft in half, 2 a quarter. Bark on the outside, clean wood where the wedge went through"""
    a,b=V3(a),V3(b); d=(b-a).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); span=(2*math.pi,math.pi,math.pi*.62)[kind]; m=((9,5,4) if s.pc else (5,3,2))[kind]; q=[noise.noise(V3((s.off+turn*3+i*1.7,R*40,0))) for i in range(m+1)]; q[-1]=q[0] if kind==0 else q[-1]; c=V3() if kind==0 else -(x*math.cos(turn+span/2)+y*math.sin(turn+span/2))*R*(.45 if kind==2 else .22)
    ring=lambda k:[c+(x*math.cos(turn+span*i/m)+y*math.sin(turn+span*i/m))*R*k*(1+.22*q[i]) for i in range(m+1)]; N_=2 if s.pc else 1; T=[(0,1.04),(.5,.97),(1,1.0)] if N_==2 else [(0,1.),(1,1.)]
    if burnt: T=[(0,.55),(.35,1.),(1,.72)] if N_==2 else [(0,.7),(1,.8)]
    P=[[a.lerp(b,t)+p for p in ring(k)] for t,k in T]; L=(b-a).length; bk=CH if burnt else 'bark/oak'; wd=CH if burnt else 'timber/brown'; o=s.r.random(2); W=m+1; z=1.
    V=[p for r in P for p in r]; F=[(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i) for j in range(len(P)-1) for i in range(m)]; g=span*R/m; uv=(lambda i,j:(o[0]+T[j][0]*L,o[1]+i*g)) if burnt else (lambda i,j:(o[0]+i*g,o[1]+T[j][0]*L/2)); s.add(bk,V,F,[uv(k%W,k//W) for f in F for k in f],damp=.15,moss=mo)
    ctr=[a.lerp(b,t)+c for t,k in T]; rnd=s.r.random()
    if kind:
        for i,fl in((m,0),(0,1)):
            v0,v1,sz,o_=s.strip(wd); v0,v1=(v0,v1) if not burnt else (o[0],o[0]+R); V=[];F=[]; 
            for j in range(len(P)): V+=[P[j][i],ctr[j]]
            for j in range(len(P)-1): f=(2*j,2*j+1,2*j+3,2*j+2); F.append(f[::-1] if fl else f)
            s.add(wd,V,F,[(o_+T[k//2][0]*L/sz,v1 if k%2 else v0) for f in F for k in f],rnd)
    for j,fl in((0,1),(-1,0)):
        v0,v1,sz,o_=s.strip(wd); v0,v1=(v0,v1) if not burnt else (o[0],o[0]+R); V=[ctr[j]]+P[j]; F=[(0,i+1,i+2)[::-1] if fl else (0,i+1,i+2) for i in range(m)]; U=[]
        for f in F: U+=[(o_+.03*math.cos(k*1.3),v0+(v1-v0)*(.5+.42*math.sin(k*1.9))) for k in f]
        s.add(wd,V,F,U,rnd)
def stack(s,w,d,z,high,ragged=False):
    """layers laid crosswise with air between, as you would build a fire you meant to finish"""
    lay=max(2,int(high/.135)); top=z
    if s.t=='far': s.beam((-w/2,0,z+lay*.0675),(w/2,0,z+lay*.0675),d,lay*.135,'bark/oak',ch=0,segs=1); s.p.random(5); return z+lay*.135
    for j in range(lay):
        zz=z+.066+.135*j; 
        if j%2==0:
            n=int(w/.155)
            for i in range(n):
                q=s.p.random(7)
                if q[0]<(.06 if not ragged else .3*(j/lay)+.05): continue
                x=-w/2+w*(i+.5)/n+(q[1]-.5)*.03; e=(q[2]-.5)*.10; split(s,(x+(q[3]-.5)*.03,-d/2+e,zz+(q[4]-.5)*.016),(x-(q[3]-.5)*.03,d/2+e,zz-(q[4]-.5)*.016),.060+.016*q[5],int(q[6]*3),q[5]*40,mo=.25*max(0,q[1]-.7))
        else:
            m=2 if w<2.3 else 3; n=int(d/.165)
            for i in range(n):
                for k in range(m):
                    q=s.p.random(7)
                    if q[0]<(.06 if not ragged else .4*(j/lay)): continue
                    y=-d/2+d*(i+.5)/n+(q[1]-.5)*.03; x0=-w/2+w*k/m+.015+(q[2]-.5)*.05; x1=-w/2+w*(k+1)/m-.015+(q[2]-.5)*.05; split(s,(x0,y+(q[3]-.5)*.03,zz+(q[4]-.5)*.016),(x1,y-(q[3]-.5)*.03,zz-(q[4]-.5)*.016),.060+.018*q[5],int(q[6]*3),q[5]*40,mo=.25*max(0,q[1]-.7))
    return z+lay*.135
def kindling(s,w,d,z0,z1,full):
    n=int(70*full*w/2.2) if s.pc else int(16*full) if s.full else 0; h=max(.08,z1-z0-.05)
    for i in range(n):
        r=s.r.random(8); x=-w*.44+w*.88*r[0]; l=.45+.5*r[1]; a=(r[2]-.5)*1.1; z=z0+.02+h*r[3]*.8; y=-d*.12+(r[4]-.5)*d*.5-(.25*(r[7]<.3)); p=V3((x,y-l/2,z)); q=V3((x+l*math.sin(a),y+l/2,z+(r[5]-.5)*.05)); m=p.lerp(q,.5)+V3(((r[6]-.5)*.06,0,.02)); tube(s,'bark/oak' if r[7]>.3 else 'timber/brown',[p,m,q],circle(.007+.008*r[5],4),scale=lambda t:1-.45*t,ends=s.pc)
def bier(s,w,d,z):
    L=min(w*.95,2.05); [s.beam((x,-.33,z+.03),(x,.33,z+.03),.09,.05,s.wood,segs=1) for x in(-L*.36,L*.36)]
    for i in range(3): s.beam((-L/2-.04*s.r.random(),-.185+.185*i,z+.075),(L/2+.04*s.r.random(),-.185+.185*i,z+.075),.178,.03,'timber/brown',segs=3,ch=.004)
def heap(s,c,rx,ry,h,m=ASH,p=1.5,seed=0.,turn=0,sink=.10,lump=1.):
    """a soft heap that runs out into the ground"""
    c=V3(c); n=34 if s.pc else 12 if s.full else 14 if s.t=='hit' else 6; off=V3((s.off+seed*7,seed*3,0)); ca,sa=math.cos(turn),math.sin(turn)
    def fn(a,b):
        x,y=a*2-1,b*2-1; X=x*math.sqrt(1-y*y/2); Y=y*math.sqrt(1-x*x/2); r=min(1,math.hypot(X,Y)); w=1+.34*noise.noise(V3((X*1.6,Y*1.6,3))+off)+.16*noise.noise(V3((X*5,Y*5,9))+off); X*=w*rx; Y*=w*ry; z=(h+sink)*(1-r**1.25)**p-sink*1.0*r**3-(sink*(1-r**3))*0; z=(h)*(max(0,1-r)**p*(1+.5*(1-r)))/1.5+0; z+=(noise.noise(V3((X*2.2,Y*2.2,1))+off)*.20+noise.noise(V3((X*7,Y*7,1))+off)*.06*lump)*h*(1-r)**.5*min(1,3*(1-r)); z-=sink*(3.2 if sink>.03 else 1)*max(0,(r-.72)/.28)**1.6
        return c+V3((X*ca-Y*sa,X*sa+Y*ca,z))
    s.sheet(m,fn,n,n,1.6)
def drifts(s,W,D,H,k,form,state):
    q=s.p.random((14,4)); r=.55+.5*k
    if form!='field': heap(s,((q[0][0]-.5)*.2,-D/2-.32,.02),.62+.35*k,.55+.35*k,.12+.20*k,seed=1)
    for i in range(int(3+5*k)): a=q[i+1]; t=2*math.pi*a[0]; R=.25+.35*a[3]; heap(s,(math.cos(t)*(W/2+R*.8),math.sin(t)*(D/2+R*.8),.01),R*1.5,R,.03+.06*a[1],seed=i+2.,turn=t+1.57,sink=.05)
    if state=='swept': heap(s,(-W/2-.95,(q[10][0]-.5)*.6,.0),.95,.75,.42+.25*q[10][1],seed=11,p=1.2)
    if form=='field': heap(s,(0,0,.03),W*.52,D*.52,.10 if state=='laid' else .30,seed=9,sink=.02)
    if s.t!='far':      # clinker and charcoal raked out with it
        T=s.p.random((26,5))
        for i in range(26 if s.pc or s.t=='hit' else 8): t=T[i]; a=2*math.pi*t[0]; rr=.15+.6*t[1]; x,y=math.cos(a)*(W/2+rr),math.sin(a)*(D/2+rr); L=.04+.10*t[2]; tube(s,CH,[(x,y,.02+.03*t[3]),(x+L*math.cos(t[4]*7),y+L*math.sin(t[4]*7),.025+.03*t[4])],box(.02+.03*t[3],.018+.02*t[2],.004) if s.pc else box(.04,.03))
def spent(s,w,d,H,zg,ash,form):
    base=zg-.05 if form!='field' else .10; heap(s,(.0,0,base),w*.50,d*.52,.20+.16*ash,seed=21,sink=.06); form!='field' and heap(s,(.05,0,H-.01),w*.52,d*.54,.16,seed=22,sink=.02); q=s.p.random((26,8))
    for i in range(10 + int(10*(1-ash))):
        a=q[i]; e=1 if a[0]<.5 else -1; x=(a[1]-.5)*w*.9; y=(a[2]-.5)*d*.7; l=.22+.42*a[3]; t=(a[4]-.5)*2.2+(0 if i%2 else 1.57); z=base+.10+.10*a[5]*(1-abs(2*x/w)); split(s,(x-l/2*math.cos(t),y-l/2*math.sin(t),z),(x+l/2*math.cos(t),y+l/2*math.sin(t),z+(a[6]-.35)*.16),.040+.022*a[7],int(a[5]*3),a[6]*30,burnt=True)
    for i in range(3): a=q[20+i]; t=(a[0]-.5)*.7+(-1.57 if i%2 else 1.57); x=(a[1]-.5)*w*.8; y=(d/2+.05)*(1 if i%2 else -1); split(s,(x,y*.55,base+.12),(x+.25*math.cos(t),y+math.copysign(.28,y),base+.0),.058,int(a[2]*3),a[3]*9,burnt=True)      # ends that stuck out and never burned through
    s.smokes((0,0,base+.35))
def cord(s,W,D):
    """the rest of the wood, stacked between two stakes"""
    q0=s.p.random(2); L=1.7; y0=D/2+1.05
    for e in(-1,1): s.beam((e*(L/2+.05),y0,-.35),(e*(L/2+.09),y0,.95),.06,.06,s.wood,up=(0,1,0),segs=2)
    if s.t=='far': s.beam((-L/2,y0,.38),(L/2,y0,.38),.9,.76,'bark/oak',ch=0,segs=1); return
    j=0; z=.07
    while z<.80:
        n=int(L/.142)
        for i in range(n):
            q=s.p.random(6); x=-L/2+L*(i+.5)/n+(.06 if j%2 else 0)-.03
            if z>.6 and q[0]<.35+.4*(i/n): continue
            split(s,(x,y0-.46+.1*(q[1]-.5),z),(x+(q[2]-.5)*.03,y0+.46+.1*(q[1]-.5),z+(q[3]-.5)*.02),.066+.014*q[4],int(q[5]*3),q[4]*40)
        z+=.125; j+=1
def rake(s,W,D,H):
    x=-W/2+.35; a,b=V3((x,-D/2-.40,.0)),V3((x-.10,-D/2+.02,H+.62)); d=(b-a).normalized(); tube(s,'timber/brown',[a,a.lerp(b,.5)+V3((.012,0,.0)),b+d*.35],circle(.017,7 if s.pc else 4)); s.beam(a+V3((-.19,.0,.05)),a+V3((.19,.0,.05)),.012,.13,'iron/forged',up=(0,.25,1),segs=1); tube(s,'iron/forged',[a-d*.02,a+d*.22],circle(.023,7 if s.pc else 4))
