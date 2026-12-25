"""A pollarded willow: cut at head height every few years for its rods, so it has a fat old trunk, a knuckled fist on top and straight young wood springing from it.
years: how long since it was cut. 0 is bare knuckles and pegs, 1 to 3 whips, 5 and over poles, 9 so long neglected that the poles splay and the trunk is tearing. The young wood is what basket makers and fence weavers come for.
hollow=1: the heart has rotted out and one side is open, big enough to look into. heads=2: it was split low down long ago and carries two fists. tall: height of the cut. lean: how far it hangs towards the water, which is on its +z side. leaf=willow for summer, nothing for winter"""
from forge.structure import *; from forge.bench.growth import fuse,skin
K=dict(curl=.3,flute=.13,moss=.62)
WANT=dict(master=150000,pc=38000,headset=8000,far=1300,hit=14000)
def trunk(L,r,base,top,R,hollow,open_,seed,foot=.75):
    """returns the head's middle and the width there. A hollow one is a ring of ropes with one left out"""
    b,t=V3(base),V3(top); d=t-b; bow=V3(((r.random()-.5)*.35,(r.random()-.5)*.35,0)); mid=lambda k:b.lerp(t,k)+bow*math.sin(k*3.14)*d.length*.35
    fat=lambda k:R*(1+foot*math.exp(-max(0,k*d.length)/.28)-.16*math.sin(k*3.14)+.24*max(0,(k-.72)/.28)**1.5)
    if not hollow: L.append([(mid(k)+V3((0,0,-.35*(1-k)**8)),fat(k)*.80) for k in np.linspace(0,1,14)])
    n=9 if hollow else 8; ph=r.random()*9; tw=(r.random()-.5)*1.5
    for i in range(n):
        a0=open_+(i+.95)/(n+.9)*6.283 if hollow else i/n*6.283+r.random()*.5
        P=[]; w=r.random()*50
        for k in np.linspace(0,1,14): a=a0+tw*k*(.25 if hollow else 1)+.16*noise.noise(V3((w,k*4,2))); f=fat(k); o=f*(.74 if hollow else .80)+.05*noise.noise(V3((w,k*6,7))); q=f*((.36 if hollow else .27)+.14*noise.noise(V3((w,k*5,4)))); P.append((mid(k)+V3((math.cos(a)*o,math.sin(a)*o,-.35*(1-k)**8)),q))
        L.append(P)
    for _ in range(int(3+5*r.random())):      # burrs and healed wounds on the way up
        k=.15+.7*r.random(); a=r.random()*6.28
        if hollow and abs((a-open_+3.14)%6.283-3.14)<.6: continue
        d=V3((math.cos(a),math.sin(a),.15)); f=fat(k); z=f*(.16+.20*r.random()); L.append([(mid(k)+d*f*.6,z*1.3),(mid(k)+d*f*.86,z*1.1),(mid(k)+d*(f*.98+z*.22),z*.72)])
    if hollow: L.append([(t+V3((0,0,-.30)),R*.72),(t+V3((0,0,-.05)),R*.95),(t+V3((0,0,.10)),R*.8)])      # the head still closes over the top
    return t,fat(1.)
def build(s,years=3,tall=2.2,thick=.42,hollow=0,heads=1,lean=.12,leaf='',full=1.,many=1.,size=1.,kind=''):
    seed=int(s.p.integers(1,9999)); r=np.random.default_rng(seed); L=[]; W=[]; years=float(years); H=[]; ph=r.random()*6.28; open_=-1.57+(r.random()-.5)*1.2      # the split faces the way you come at it from the water
    ln=V3(((r.random()-.5)*.25*tall,-lean*tall,0)); top=ln+V3((0,0,tall))
    if int(heads)==2:
        k=.42+.12*r.random(); fork=ln*k+V3((0,0,tall*k)); trunk(L,r,(0,0,0),fork,thick,hollow,open_,seed); a=r.random()*3.14
        for sg in(-1,1): e=top+V3((math.cos(a)*sg,math.sin(a)*sg,0))*(thick*1.35+.15*r.random())+V3((0,0,(r.random()-.5)*.35)); c,q=trunk(L,r,fork-V3((0,0,.30)),e,thick*(.64+.08*r.random()),0,0,seed,0.); H.append((c,q))
    else: H.append(trunk(L,r,(0,0,0),top,thick,hollow,open_,seed))
    for i in range(8):      # short thick roots, one or two reaching for the water
        a=(i+.7*r.random())/8*6.283; d=V3((math.cos(a),math.sin(a),0)); l=(.45+.8*r.random())*(1+.7*max(0,-d.y))*thick/.42; r0=thick*(.26+.16*r.random()); z0=.20+.25*r.random(); f=r.random()*20
        if hollow and abs((a-open_+3.14)%6.283-3.14)<.5: z0*=.35
        L.append([(d*(thick*.75+l*t)+V3((-d.y,d.x,0))*(noise.noise(V3((f,t*2.3,1)))*l*.5*t)+V3((0,0,z0*(1-t)**2.6-.17*t+.03*math.sin(t*9+f)*(t>.3)+.02)),r0*(1-.82*t**.8)) for t in np.linspace(0,1,11)])
    for h,(c,q) in enumerate(H):
        L.append([(c+V3((0,0,-q*.75)),q*.80),(c+V3((0,0,-q*.25)),q*1.02),(c+V3((0,0,q*.12)),q*.92),(c+V3((0,0,q*.42)),q*.55)]); n=int((25 if len(H)==1 else 17)*(q/.5)**.5); kn=[]
        for i in range(n):      # knuckles: each cut heals into a lump, and the next rods spring from the lump
            a=ph+i*2.4+(r.random()-.5)*.5; z=(i+.5)/n; e=math.radians(-26+104*z+14*(r.random()-.5)); d=V3((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); k=q*(.155+.13*r.random()**1.5); arm=q*(.10+.55*r.random()) if r.random()<.30 else 0.; b=c+V3((d.x*q*1.0,d.y*q*1.0,d.z*q*.55-q*.10)); up_=(d+V3((0,0,.5))).normalized(); tip=b+up_*arm
            L.append([(b-d*q*.35,k*1.15),(b,k*(1.1 if not arm else .85)),*([(b+up_*arm*.55,k*.80)] if arm else []),(tip+d*k*.12,k*1.12),(tip+d*k*.62,k*.74)]); kn.append((tip,d,k))
            for _ in range(3 if years<1 else 1): w=V3(r.normal(size=3))*.55+d; w.normalize(); u=tip+w*k*.55; L.append([(u,k*.30),(u+w*(k*.6+.09*r.random()),k*.25)])      # pegs: rods cut and never healed
        if years<=0: continue
        big=years>=5; N=max(5,int((120 if years<2 else 105 if years<4 else 60 if years<6 else 26 if years<8 else 15)*many/len(H)*(q/.5)**.5)); reach=(1.55 if years<2 else 2.5 if years<4 else 3.4 if years<6 else 4.6 if years<8 else 5.6)*(.92+.16*r.random()); r0=.0085 if years<2 else .015 if years<4 else .026 if years<6 else .050 if years<8 else .082
        for i in range(N):
            tip,d,k=kn[i%len(kn)] if not big else kn[int((i+.5)*len(kn)/N)]; w=V3(r.normal(size=3))*.42+d; w.normalize(); out=.95 if years>=8 else .62; o=V3((d.x,d.y,0))*out*(.6+.6*r.random())+V3((0,0,.78))+V3(r.normal(size=3))*.10; ll=reach*(.55+.55*r.random())*(.82+.18*max(0,d.z)); rr=r0*(.65+.6*r.random()); m=12; P=[(tip+w*k*.35,rr*1.35)]; e=(o.normalized()*.75+w*.45).normalized(); f=r.random()*90
            for j in range(1,m+1): t=j/m; e=(e+noise.noise_vector(V3((f+t*2.2,f,1.)))*(.10 if not big else .20)+V3((0,0,.13*(1-t)))+V3((d.x,d.y,-.35))*(.05*t*t*(2.6 if years>=3 else 1.6))).normalized(); P.append((P[-1][0]+e*ll/m,max(.0028,rr*(1-.80*t))))
            (L if rr>.028 else W).append(P)
            if years>=3:      # side shoots on the older rods, straight like the rods they spring from
                for j in range(2 if not big else 9 if years<6 else 16 if years<8 else 26):
                    u=int(r.integers(3,m)); p,pr=P[u]; g=(P[u][0]-P[u-1][0]).normalized(); g=(g*.9+V3(r.normal(size=3))*.42+V3((0,0,.12))).normalized(); l2=ll*(.13+.20*r.random())*(1.1-.4*u/m)*(1.35 if big else 1); Q=[(p.copy(),max(.0035,min(.012,pr*.36)))]
                    for v in range(1,6): g=(g+V3(r.normal(size=3))*.07+V3((0,0,.05))).normalized(); Q.append((Q[-1][0]+g*l2/5,Q[0][1]*(1-.15*v)))
                    W.append(Q)
                    for v in ((1,2,3,4) if big else ()):
                        g=(Q[v][0]-Q[v-1][0]).normalized(); g=(g+V3(r.normal(size=3))*.40+V3((0,0,.10))).normalized(); a=Q[v][0]; l3=l2*(.25+.25*r.random()); W.append([(a.copy(),Q[v][1]*.6),(a+g*l3*.5,Q[v][1]*.45),(a+(g+V3((0,0,.08))).normalized()*l3,.0022)])
    k=dict(K); k['r']=thick; k['moss']*=.6+.8*r.random(); fuse(s,L,k,seed,.022,WANT,'bark/willow',1.)
    if s.t=='hit': return
    q=np.random.default_rng(seed+5); hue=.62+.34*q.random(); every=dict(master=1,pc=1,headset=2,far=5)[s.t]; fat=dict(master=1,pc=1,headset=1.5,far=2.8)[s.t]      # one cut, one age, one colour of rod
    for i,P in enumerate(W):
        if i%every or(s.t=='far' and len(P)<4): continue
        Q=P if s.t in('master','pc') else P[::2]+([P[-1]] if len(P)%2==0 else []) if s.t=='headset' else [P[0],P[len(P)//2],P[-1]]; v,f=skin([(a,b*fat) for a,b in Q],5 if s.t=='master' else 3,0,1); s.add('bark/twig',v,f,[(.2+.01*(j%4),j*.03) for g in f for j in g],float(np.clip(hue+.25*(q.random()-.5),0,1)),0,sky=.9)
    if leaf:
        E=[P for P in W+[P for P in L if P[-1][0].z>tall+.8]]; C=np.array([tuple(P[-1][0]) for P in E]); c=V3(C.mean(0)); c.z-=.3*max(.6,np.ptp(C[:,2])); R=float(np.percentile(np.linalg.norm(C-np.array(c),axis=1),92)); want=dict(master=5200,pc=3600,headset=1500,far=420)[s.t]*full*min(1.,.45+years*.12); big_=dict(master=1.,pc=1.,headset=1.45,far=2.4)[s.t]; ln_=np.array([sum((b[0]-a[0]).length for a,b in zip(P,P[1:])) for P in E]); per=want*ln_/ln_.sum()
        for P,n_ in zip(E,per):
            for _ in range(int(n_)+(q.random()<n_%1)):
                u=.18+.82*q.random()**.8; j=min(len(P)-2,int(u*(len(P)-1))); a=P[j][0].lerp(P[j+1][0],q.random()); d=(P[j+1][0]-P[j][0]).normalized(); o=(a-c)/R; rho=min(1,o.length); d=(d*.95+V3(q.normal(size=3))*.34+o*.22).normalized(); up=V3(q.normal(size=3))*.5+V3((0,0,.6))+o*.7; l=(.40+.26*q.random())*big_*(.75 if years<2 else 1)
                s.spray('leaf/'+leaf,a-d*.04,d,up,l,int(q.integers(4)),1.,.30,.16 if s.t in('master','pc') else 0,1 if s.t!='master' else 2,o.normalized()*.9+V3((0,0,.35)),float(np.clip(.24+.62*rho**1.5+.18*o.z,.15,1))*(.6 if s.t=='far' else 1),float(q.random()))
    if size!=1: s.warp(lambda p:p*size)
def life(r,**fixed):
    y=float(r.choice([0,1,2,3,5,7,9])); L=dict(kind='cut' if y<1 else 'rods' if y<5 else 'poles' if y<8 else 'lapsed',years=y,tall=round(float(r.uniform(1.7,2.9)),2),thick=round(float(r.uniform(.32,.60)),2),hollow=int(r.random()<.4),heads=1+int(r.random()<.25),lean=round(float(r.uniform(0,.32)),2),leaf='willow' if y>0 and r.random()<.5 else ''); L.update(fixed); return L
