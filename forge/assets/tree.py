"""Trees that grew somewhere hard. The limbs are grown first, then fused into one skin, so a branch leaves the trunk as a branch does.
kind=oak: old, leaning, roots like hands. kind=fen: thin drowned alder, several stems, standing on its roots. kind=mast: straight dead conifer for the deep wood.
kind=fir: living dark fir, boughs drooping in tiers; bare=.3 is how far up the living boughs start. leaf=oak or oak-brown puts leaves on an oak; full=.6 thins them. beard=1 hangs curtains of moss under the limbs"""
from forge.structure import *; from forge.bench.growth import *
KIND=dict(oak=dict(h=7.5,r=.62,stems=1,lean=.30,roots=10,rl=3.4,forks=4,limb=5.2,twigs=3,curl=.55,flute=.17,moss=.95),
 fen=dict(h=6.5,r=.17,stems=3,lean=.38,roots=9,rl=1.3,forks=5,limb=2.5,twigs=3,curl=.35,flute=.06,moss=.35),
 mast=dict(h=19.,r=.34,stems=1,lean=.06,roots=6,rl=1.2,forks=16,limb=2.3,twigs=1,curl=.10,flute=.07,moss=.45),
 fir=dict(h=17.,r=.30,stems=1,lean=.03,roots=7,rl=1.1,forks=0,limb=3.3,twigs=0,curl=.06,flute=.05,moss=.40))
def grow(p,k,seed):
    """a skeleton: limbs as lists of (point, radius)"""
    r=np.random.default_rng(seed); L=[]; T=[]
    def limb(a,d,l,r0,r1,curl,up,n,depth,wob=1.):
        P=[(V3(a),r0)]; d=V3(d).normalized(); st=l/n; ph=r.random()*9
        for i in range(1,n+1):
            t=i/n; w=noise.noise_vector(V3((ph+t*2.2*wob,depth*3.7+ph,seed*1.3)))*curl; d=(d+w*.62+V3((0,0,up*.13))).normalized(); q=P[-1][0]+d*st
            if q.z<.05 and depth>0: q.z=.05
            P.append((q,(r0+(r1-r0)*t**.85)*(1+.10*noise.noise(V3((t*7+ph,1,2)))))) 
        return P
    def branch(P,depth,l):   # smaller limbs off a bigger one
        n=dict(oak=(0,5,4),fen=(0,4,3),mast=(0,2,2))[p][depth] if depth<3 else 0
        for i in range(n):
            t=.28+.70*(i+r.random()*.8)/n; j=min(len(P)-2,int(t*(len(P)-1))); a,ra=P[j]; d=(P[j+1][0]-a).normalized(); s_=d.orthogonal().normalized(); s_=Matrix.Rotation(r.random()*6.28,3,d)@s_; ll=l*(.35+.5*r.random())*(1-.45*t); rr=ra*(.42+.22*r.random()); Q=limb(a,d*.55+s_*.95+V3((0,0,.15)),ll,rr,max(.006,rr*.22),k['curl']*1.25,.5 if p!='mast' else -.4,7,depth+1,1.5); (L if rr>.028 else T).append(Q); branch(Q,depth+1,ll)
    for s_ in range(k['stems']):
        a=s_*2.4+r.random(); o=V3((math.cos(a),math.sin(a),0))*(.0 if k['stems']==1 else .16+.12*r.random()); ld=V3((math.cos(a),math.sin(a),0))*k['lean']*(.6+.8*r.random()); h=k['h']*(.85+.3*r.random()); n=18; tr=limb(o+V3((0,0,-.35)),ld*.25+V3((0,0,1)),h,k['r']*(1 if s_==0 else .8),k['r']*(.40 if p not in('mast','fir') else .16 if p=='mast' else .05),k['curl']*.42,.55,n,0,.8)
        tr=[(q+ld*(i/n)**2*h*.55,rr*(1+(1.15 if p=='oak' else .8)*math.exp(-max(0,q.z)/(.45 if p=='oak' else .22)))) for i,(q,rr) in enumerate(tr)]; L.append(tr)
        for i in range(k['forks']):
            t=(.42+.56*(i+.5*r.random())/k['forks']) if p!='mast' else .16+.82*(i+r.random()*.6)/k['forks']; j=min(n-1,int(t*n)); b,rb=tr[j]; an=i*2.4+r.random()*1.1; d=V3((math.cos(an),math.sin(an),(.55 if p!='mast' else -.12)+.5*r.random()*(p!='mast'))); ll=k['limb']*(.7+.6*r.random())*(1-.35*t if p!='mast' else 1.15-.85*t); rr=rb*(.62 if p=='oak' else .5 if p=='fen' else .17)*(.8+.35*r.random()); Q=limb(b,d,ll,rr,max(.010,rr*.25),k['curl'],.75 if p!='mast' else -.25,11,1); L.append(Q); branch(Q,1,ll)
    for i in range(k['roots']):      # roots: over the ground, in and out of it
        a=(i+.7*r.random())/k['roots']*6.283; d=V3((math.cos(a),math.sin(a),0)); l=k['rl']*(.55+.75*r.random()); r0=k['r']*(.40 if p=='oak' else .5)*(.75+.5*r.random()); z0=(.62 if p=='oak' else .75 if p=='fen' else .28)*(.7+.6*r.random()); n=14; P=[]; ph=r.random()*20
        for q in range(n+1):
            t=q/n; o=d*(k['r']*.55+l*t); sd=V3((-d.y,d.x,0))*(noise.noise(V3((ph,t*2.3,1)))*l*.42*t); z=z0*(1-t)**(3.2 if p!='fen' else 2.2)+.055*math.sin(t*9+ph)*(t>.25)-.16*t+.02; P.append((o+sd+V3((0,0,z)),r0*(1-.86*t**.8)))
        L.append(P)
        if p=='oak' and r.random()<.75: b,rb=P[6]; a2=a+(.6 if r.random()<.5 else -.6); L.append([(b+V3((math.cos(a2),math.sin(a2),0))*l*.42*t+V3((0,0,-.14*t+.03*math.sin(t*8+ph))),rb*.8*(1-.85*t)) for t in np.linspace(0,1,8)])
    return L,T
def boughs(k,seed,tr,bare):
    """a fir's boughs, from the lowest dead snags to the top: each is a limb, and how alive it is"""
    r=np.random.default_rng(seed+77); top=tr[-1][0].z; z0=top*bare; z=.9+r.random()*.5; a=r.random()*6.28; B=[]; thin=r.random()*6.28
    def at(z): i=next((i for i in range(1,len(tr)) if tr[i][0].z>=z),len(tr)-1); (p,ra),(q,rb)=tr[i-1],tr[i]; t=max(0,min(1,(z-p.z)/max(1e-4,q.z-p.z))); return p.lerp(q,t),ra+(rb-ra)*t
    while z<top-.12:
        o,ra=at(z); live=z>=z0; f=max(0,(z-z0)/(top-z0)); a+=2.4+(r.random()-.5)*.9; j=r.random(4); side=.80+.20*math.cos(a-thin)      # one side always gets less light
        if live: l=k['limb']*(top/17)*((1-f)**.72)*(.70+.50*j[0])*side*min(1,.55+f*5)+.16; el=-.12+.95*f**1.3+.16*(j[1]-.5); go=j[2]>.05
        else: l=(.25+1.3*j[0]**2)*(.6+.4*z/z0); el=-.25-.35*j[1]; go=j[2]>.35
        if go:
            d=V3((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); n=9 if l>1 else 6; P=[(o-d*ra*.5,0)]; w=(r.random()-.5)*.35; r0=min(ra*.55,.008+.0125*l)
            for i in range(1,n+1):
                t=i/n; bend=(-.62*(1-f)*(t<.62)+.78*(1-f*.6)*(t>=.62))*(.8+.5*j[3]) if live else -.12; d=(d+V3((-d.y*w,d.x*w,bend))/n*1.6+V3(r.normal(size=3))*.03).normalized(); P.append((P[-1][0]+d*l/n,r0*(1-.80*t)))
            P[0]=(P[0][0],r0*1.15); B.append((P,live,f,l))
        z+=(.095+.075*r.random())*(1 if live else 2.1)*(1.05-.35*f)
    return B
def needles(s,B,tr,seed,m='leaf/fir'):
    """sprays laid along the boughs: out to both sides, a few hanging, one at the tip"""
    r=np.random.default_rng(seed+9); top=tr[-1][0].z; q=dict(master=.72,pc=1.,headset=2.1,far=6.5,hit=0)[s.t]; big=dict(master=.95,pc=1.,headset=1.38,far=2.1,hit=0)[s.t]; n_,fold=(3,.22) if s.t=='master' else (2,.22) if s.t=='pc' else (1,0)
    for P,live,f,l in B:
        if not live: continue
        c=P[0][0]; R=max(.3,(P[-1][0]-c).to_2d().length); N=len(P)-1; pt=lambda t:(P[min(N-1,int(t*N))][0].lerp(P[min(N-1,int(t*N))+1][0],t*N-min(N-1,int(t*N))),(P[min(N-1,int(t*N))+1][0]-P[min(N-1,int(t*N))][0]).normalized())
        def lay(a,d,up,L,cell,wide,sag):
            e=a+d*L*.6; o=V3((e.x-c.x,e.y-c.y,0)); rho=min(1,o.length/(R+.35)); o=o.normalized()*.75+V3((0,0,.42+.4*f)) if o.length>1e-3 else V3((0,0,1)); s.spray(m,a,d,up,L,cell,wide,sag,fold,n_,o,float(np.clip(.20+.58*rho**1.4+.26*f,.12,1))*(.5 if s.t=='far' else 1),float(r.random()))
        step=.088*q*(.55 if s.t=='far' else 1); t=(.10+.16*r.random())*step/.088 if s.t!='far' else .25; t=min(t,.4); i=int(r.integers(2))
        while t<.97:
            a,d=pt(t); x=d.cross(V3((0,0,1))).normalized(); sd=1 if i%2 else -1; an=.98-.35*t+.25*(r.random()-.5); L=min(.98,.30+.34*l)*(1-.50*t)*(.72+.5*r.random())*big; dd=(d*math.cos(an)+x*sd*math.sin(an)+V3((0,0,-.16-.30*r.random()*(1-f)))).normalized(); lay(a,dd,V3((r.normal()*.30,r.normal()*.30,1))+x*sd*.15,L,int(r.integers(4)),1.,.30*(1-f*.7))
            if s.t in('master','pc') and r.random()<.55*(1-f*.5): lay(a,(d*.55+x*(r.random()-.5)*1.1+V3((0,0,-.95))).normalized(),x*sd+d*.4,L*.72,int(r.integers(2,4)),.9,.2)
            t+=step/max(l,.3)*(.75+.5*r.random()); i+=1
        a,d=pt(.80); lay(a,d,V3((0,0,1)),min(.95,.36+.24*l)*big**.6,int(r.integers(3)),.9,.0)
        if s.t in('master','pc'): lay(a,d,d.cross(V3((0,0,1)))+V3((0,0,.4)),min(.80,.30+.2*l),2,.8,.05)
    e,_=tr[-1]; b=tr[-1][0]-V3((0,0,.55))
    for i in range(dict(master=5,pc=5,headset=3,far=2,hit=0)[s.t]): an=i*1.26; x=V3((math.cos(an),math.sin(an),0)); s.spray(m,b+V3((0,0,.10*i)),(V3((0,0,1))+x*(.10+.12*i)).normalized(),x,.85-.08*i,2,.8,0,fold,n_,x*.6+V3((0,0,.6)),1.,.6)
WANT=dict(oak=dict(master=200000,pc=46000,headset=9000,far=1300,hit=14000),fen=dict(master=80000,pc=20000,headset=4500,far=700,hit=8000),mast=dict(master=80000,pc=16000,headset=3600,far=500,hit=6500),fir=dict(master=60000,pc=17000,headset=3400,far=260,hit=8000))
def build(s,kind='oak',size=1.,seedling=0,leaf='',bare=.17,full=1.,beard=0.):
    k=dict(KIND[kind]); seed=int(s.p.integers(1,9999)); L,T=grow(kind,k,seed); BB=[]; bark,bv=('bark/fir',1.) if kind=='fir' else('bark/oak',2.)
    if kind=='fir':
        tr=L[0]; BB=boughs(k,seed,tr,bare)
        for P,*_ in BB:      # the thick end is wood you can bump into, the thin end only bends
            n=sum(r>.020 for _,r in P)
            if P[0][1]>.030 and n>2: L.append(P[:n]); T.append(P[n-1:])
            else: T.append(P)
    if kind=='fir' and s.t=='far':      # from far off a fir is a pole and its needles: melting the skin down that small would lose the pole
        P=L[0][::3]+[L[0][-1]]; v,f=skin(P,6,0,seed); s.add(bark,v,f,[(.3*(i%6),float(P[i//6][0].z)) for g in f for i in g],.5,[max(0,.5-.25*p[0].z) for p in P for _ in range(6)]); needles(s,BB,L[0],seed); return
    fuse(s,L,k,seed,dict(oak=.030,fen=.014,mast=.026,fir=.022)[kind],WANT[kind],bark,bv)
    twigs(s,L,T,k,kind,seed,leaf,full)
    if beard: bearded(s,L,k,seed,beard)
    if kind=='fir' and s.t!='hit': needles(s,BB,L[0],seed)
