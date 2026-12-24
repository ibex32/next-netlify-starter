"""Hanging moss: grey-green beards that trail from a bough. Soft, so you walk through it.
wide: metres along the bough. drop: how high it hangs from. It hangs from exactly y = drop and its tips come down towards the ground, so to hang one under a bough, place it at the bough's height less drop.
curtain(...) is for other recipes that want moss on something"""
from forge.structure import *
SOFT=True
def curtain(s,P,r,full=1.,floor=0.,long=1.):
    """hangs moss under a limb. P: (point, thickness) along it"""
    step={'master':.16,'pc':.125,'headset':.24,'far':.62}[s.t]/max(.2,full); big={'master':1.,'pc':1.,'headset':1.15,'far':1.5}[s.t]; n_,fold=(4,.22) if s.t in('master','pc') else(2,0) if s.t=='headset' else(1,0); t=step*r.random(); run=0.; ph=r.random()*50
    for (a,ra),(b,rb) in zip(P,P[1:]):
        l=(b-a).length; d=(b-a).normalized()
        while t<run+l:
            q=(t-run)/l; p=a.lerp(b,q); th=ra+(rb-ra)*q; g=noise.noise(V3((ph,t*.9,3.3))); t+=step*(.6+.8*r.random())
            if g<-.17: continue      # it comes in clumps, with bare wood between
            L=long*(.35+1.0*r.random()**1.5)*(.85+1.3*max(0,g)); L=min(L,p.z-floor-.05)*1.
            if L<.18: continue
            x=(d+V3(r.normal(size=3))*V3((.30,.30,.05))).normalized(); x.z=max(-1.1,min(1.1,x.z)); W=min(.62,.42+.30*L)*big*(.8+.4*r.random())/2; W*=1-.45*abs(d.z)      # the top edge lies along the bough, whichever way it slopes
            top=p+V3((r.normal()*th*.15,r.normal()*th*.15,-th*.50+(r.random()-.6)*.05)); cell=int(r.integers(4)); u0,v0=(cell%2)*.5,.5-(cell//2)*.5; nrm=x.cross(V3((0,0,1))).normalized(); bow=r.normal()*.10*L; V=[];U=[];F=[]
            for i in range(n_+1):
                k=i/n_
                for j in range(3 if fold else 2): e=j/(2 if fold else 1)*2-1; V.append(top+V3((x.x*W*e,x.y*W*e,x.z*W*e*(1-.6*k)-L*k))+nrm*(bow*k*k+(W*fold*abs(e)*(1 if cell%2 else -1) if fold else 0))); U.append((u0+.25*(e+1),v0+.5*k))
            w_=3 if fold else 2
            for i in range(n_):
                for j in range(w_-1): b0=i*w_+j; F.append((b0,b0+1,b0+w_+1,b0+w_))
            s.add('leaf/beard',V,F,[U[i] for f in F for i in f],float(r.random()),sky=float(np.clip(.55+.3*r.random(),.1,1))*(.55 if s.t=='far' else 1),N=[(nrm*.22+V3((0,0,.6))).normalized()]*len(V))
        run+=l
def build(s,wide=2.,drop=1.7,full=.85):
    sd=int(s.p.integers(1,9999)); r=np.random.default_rng(sd); n=8; P=[(V3((wide*(i/n-.5),.05*math.sin(i*1.9+sd),drop)),.0) for i in range(n+1)]
    for k in range({'far':1}.get(s.t,2)): curtain(s,[(p+V3((0,.07*(k-.5),0)),th) for p,th in P],r,full,0.,drop/1.25)
