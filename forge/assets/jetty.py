"""A plank jetty on tarred piles, four metres of it along x, so lengths join end to end: the deck is always 0.62 m above the page's ground, which is the water or the bank. what=run (goes on) | end (the last length: a mooring post and a ladder) | broken (boards gone, one side down). Piles go 1.9 m below, so it can stand in the mere"""
from forge.bench import *; from forge.bench.wright import sweep; from forge.bench.bent import pipe
DECK=.62; L=4.; TAR='timber/tarred'
def life(r,**k): return dict(what=pick(r,['run','run','end','broken']),W=u(r,1.25,1.75),age=u(r,.15,1),wood=pick(r,['timber/weathered','timber/silver']),rail=int(r.random()<.4),wonk=u(r,.2,1),lash=int(r.random()<.6),frame=int(r.random()<.25))
def pile(s,x,y,top,R,q,wonk,m=TAR):
    """a round trunk driven in by hand: leans, thins where water has eaten it, split on top from the mallet"""
    n=14 if s.pc else 8 if s.full else 6; hs=[-1.9,-.5,-.12,.05,.25,DECK*.8,top-.03,top] if s.full else [-1.9,0,top]; lx,ly=(q[0]-.5)*.12*wonk,(q[1]-.5)*.12*wonk; R_=[]; sd=q[2]*40
    for h in hs:
        eat=1-.16*math.exp(-((h-.02)/.16)**2); r=R*eat*(1.06-.05*h)*(.86 if h==top else 1); ring=[]
        for i in range(n): a=6.2832*i/n; k=1+(.07*nz(math.cos(a)*1.4+sd,math.sin(a)*1.4,h*.8) if s.full else 0); ring.append(V3((x+lx*h+math.cos(a)*r*k,y+ly*h+math.sin(a)*r*k,h+(.025*nz(math.cos(a)*2+sd,math.sin(a)*2,5) if h>=top-.031 else 0))))
        R_.append(ring)
    sweep(s,m,R_,damp=.75,moss=.12); return lambda h:V3((x+lx*h,y+ly*h,h))
def build(s,what='run',W=1.5,age=.5,wood='timber/weathered',rail=0,wonk=.5,lash=1,frame=0):
    """frame: two tall poles and a bar down one side, for drying nets"""
    s.wood=wood; s.mo=.5*age; hw=W/2; q=s.p.random((12,6)); xs=(-1.35,.05,1.4); P={}
    for i,x in enumerate(xs):
        for j,e in enumerate((-1,1)):
            a=q[i*2+j]; tall=(rail and e==1) or (what=='end' and i==2 and e==-1); top=DECK+(.98+.12*a[3] if tall and not(what=='end' and e==-1) else .62+.1*a[3] if tall else -.02+.16*a[3]*(a[4]<.5)); P[i,e]=(pile(s,x+(a[5]-.5)*.12,e*(hw+.03),top,.085+.022*a[4],a,wonk),top)
    down=lambda x,y:-(.30*max(0,min(1,(x-.2)/1.8))*max(0,y/hw*.5+.5)) if what=='broken' else 0.      # one side has gone down
    warp=lambda x,y:V3((x,y,down(x,y)))
    for i,x in enumerate(xs):      # a bearer across each pair, pinned to the piles
        z=DECK-.20; a,b=V3((P[i,-1][0](z).x,-hw-.20,z)),V3((P[i,1][0](z).x,hw+.20,z+down(x,hw))); s.beam(a+V3((.11,0,0)),b+V3((.11,0,0)),.10,.14,TAR if q[i,5]<.6 else wood,segs=3,damp=.7,moss=.3*s.mo)
        if lash and s.full:
            for e in(-1,1):
                c=P[i,e][0](z)+V3((.045,0,down(x,e*hw))); pipe(s,[c+V3((math.cos(t*.785)*.165,math.sin(t*.785)*.115,-.06+.0045*t)) for t in range(26 if s.pc else 9)],.011,'rope/hemp',k=5 if s.pc else 3,n=1)
        if i<2 and s.full and q[i,3]<.75: f=1 if q[i,2]<.5 else -1; e=1 if q[i,4]<.5 else -1; s.beam(P[i,e][0](.02 if f>0 else .36)+V3((0,e*.10,0)),P[i+1,e][0](.36 if f>0 else .02)+V3((0,e*.10,0)),.045,.09,wood,up=(0,1,0),segs=2,damp=.9,moss=.6*s.mo)
    for j,y in enumerate((-hw+.14,.02,hw-.14)):      # stringers along, two lengths each, meeting over the middle
        z=DECK-.085; s.beam((-L/2,y,z),(.12,y+.03*(q[j,0]-.5),z),.09,.09,wood,segs=2,damp=.5); s.beam((-.02,y,z-.002),(L/2,y,z+down(L/2,y)),.09,.09,wood,segs=2,damp=.5)
    n=23; d=s.p.random((n,6)); x=-L/2; wd=[.13+.075*k[0] for k in d]; f=L/sum(wd); lost=what=='broken'
    for i in range(n):
        w=wd[i]*f; c=x+w/2; x+=w; k=d[i]
        if (lost and k[1]<.16+.42*(c>.1) and 1<i<n-1) or (not lost and age>.55 and k[1]<.05 and 2<i<n-3): continue
        o0,o1=(k[2]-.5)*.12,(k[3]-.5)*.12; tw=(k[4]-.5)*.035*(1+wonk); z=DECK-.02; a=V3((c-tw,-hw-.06+o0,z+down(c,-hw))); b=V3((c+tw,hw+.06+o1,z+down(c,hw))); snap=lost and k[5]<.22
        if snap: b=a.lerp(b,.45+.2*k[2]); b.z-=.05
        s.beam(a+V3((0,0,s.j(.004)*s.pc)),b+V3((0,0,s.j(.004)*s.pc)),w-.012*s.full,.040,wood if k[5]<.86 else 'timber/brown',up=(0,0,1),ch=.006,segs=2,damp=.35+.3*k[3],moss=.35*s.mo*(k[4]<.5))
    if rail:      # a pole along the tall piles, tied on
        g=[P[i,1][0](P[i,1][1]-.10) for i in range(3)]; g=[V3((-L/2,g[0].y+.1,g[0].z-.02))]+[p+V3((0,.10,.02*(q[i,1]-.5))) for i,p in enumerate(g)]+[V3((L/2,g[2].y+.1,g[2].z))]
        if what=='broken': g=g[:3]+[g[2]+V3((.8,.12,-.55))]
        for a,b in zip(g,g[1:]): s.beam(a,b,.062,.058,wood,up=(0,1,0),segs=2,ch=.016,damp=.3,moss=.2*s.mo)
    if frame:
        t=s.p.random((3,4)); g=[]
        for i in(0,2): c=P[i,-1][0](.1); f=c+V3((.12,-.11,-.9)); h=f+V3(((t[i,0]-.5)*.2,(t[i,1]-.5)*.12,3.0+.25*t[i,2])); s.beam(f,h,.085,.080,wood,up=(0,1,0),segs=3,ch=.022,damp=.5,taper=.8); g.append(f.lerp(h,.95)+V3((0,.075,0)))
        d=(g[1]-g[0]).normalized(); s.beam(g[0]-d*.35,g[1]+d*.45,.060,.058,'bark/willow',up=(0,1,0),segs=4,ch=.018,warp=.03,taper=.75); s.beam(g[0]-V3((0,0,.95))-d*.2,g[1]-V3((0,0,.88))+d*.25,.050,.046,'bark/willow',up=(0,1,0),segs=4,ch=.014,warp=.03,taper=.8)
    if what=='end':
        z=P[2,-1][1]; c=P[2,-1][0]
        if s.full:      # the mooring rope, wound round and left in a heap on the boards
            t0=c(DECK+.25); pipe(s,[t0+V3((math.cos(t*.7)*.112,math.sin(t*.7)*.112,.0036*t)) for t in range(34 if s.pc else 12)]+[t0+V3((-.13,.10,.06)),t0+V3((-.20,.24,-.16)),t0+V3((-.24,.34,-.235))],.0125,'rope/hemp',k=5 if s.pc else 3,n=1)
            o=t0+V3((-.36,.42,-.238)); pipe(s,[o+V3((math.cos(t*.55)*(.19-.05*((t*.021)%1)+.035*nz(t*.3,s.off,1)),math.sin(t*.55)*(.16-.05*((t*.021)%1)+.035*nz(t*.3,s.off,4)),.0017*t+.010*abs(nz(t*.4,s.off,9)))) for t in range(46 if s.pc else 14)],.0125,'rope/hemp',k=5 if s.pc else 3,n=1)
        for e in(-.21,.21): s.beam((L/2+.10,e,-1.1),(L/2+.05,e,DECK+.02),.065,.055,TAR,up=(1,0,0),segs=2,damp=.9)
        for i in range(6): h=-.95+.27*i; s.beam((L/2+.115,-.27,h),(L/2+.115,.27,h+.012),.050,.045,wood,up=(0,0,1),segs=1,damp=1,moss=.5 if h<.2 else .1)
