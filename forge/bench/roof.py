"""Roofs: a whole pitched roof with its cover, and slates for any slope."""
from forge.bench import *; from forge.bench.wall import iron
SL,TI='roof/slate','timber/weathered'
@part('roof','pitched roof','Pitched roof','a sagging pitched roof with kicked eaves, in shingle, slate or thatch, with its ridge and rafters',['gable roof', 'lean-to'],['roof', 'house'])
def roof(s,cx,y0,y1,half,z,rise,sag=.14,over=.45,flare=.30,sides=(-1,1),spike=True,ridge=True,cover=None):
    """slopes that have sunk, eaves that kick out. sides=(1,) is a lean-to. Returns surf(side,t,y): t 0 at the eave, 1 at the ridge"""
    e=half+over; L=y1-y0; r=s.r; cov=cover or s.cover; k_=over*rise/half*.75; O=s.off
    def surf(sd,t,y,lift=0):
        f=(y-y0)/L; zz=z-k_+(rise+k_)*(t-flare*.16*math.sin(math.pi*min(1,t*1.15))*(1-t)); zz-=sag*math.sin(math.pi*min(1,max(0,f)))**.8*(.35+.65*t)+.07*noise.noise(V3((y*.55+O,t*1.7+sd*5,cx+O))); return V3((cx+sd*e*(1-t),y,zz+lift))
    slope=math.hypot(e,rise+k_)
    def nrm(sd,t,y): v=((surf(sd,min(1,t+.02),y)-surf(sd,max(0,t-.02),y)).cross(V3((0,1,0)))*(-sd)).normalized(); return v if v.z>0 else -v
    MOS=lambda t,y,sd:max(0,min(1,(noise.noise(V3((y*.5+O,t*2.1+sd*9,O*.7)))*.75+noise.noise(V3((y*2.3+O,t*9,sd)))*.55+.34*(1-t)+.10*sd-.02)*s.mo*1.35)); P2=s.p.random(4)
    for sd in sides: dict(thatch=thatch,slate=slate,shingle=shingle)[cov](s,surf,nrm,MOS,sd,y0,y1,L,slope,P2,**(dict(ridge=len(sides)>1) if cov=='thatch' else {}))
    b=.26 if cov=='thatch' else 0
    if cov!='thatch':
        for y in(y0-.02,y1+.02):   # barge boards
            for sd in sides:
                q=[surf(sd,t,y,.012) for t in(0,.33,.66,1)]
                for a,c in zip(q,q[1:]): s.beam(a-V3((0,0,.05)),c-V3((0,0,.05)),.05,.24,s.wood,up=(c-a).cross(V3((0,1,0))),segs=1,ch=.008,moss=.25*s.mo)
        n=8 if s.full else 2
        for i in range(n if ridge else 0):
            a,c=y0+L*i/n-.05,y0+L*(i+1)/n+.05
            for sd in sides: p,q=surf(sd,1,a,.045),surf(sd,1,c,.045); s.beam(p+V3((sd*.075,0,-.055)),q+V3((sd*.075,0,-.055)),.20,.028,s.wood,up=V3((sd*.75,0,.65)),segs=1,ch=.005,moss=.6*s.mo)
    if spike and s.t!='far':
        for y in(y0+b,y1-b): p=surf(1,1,y,b); s.beam(p-V3((0,0,.5)),p+V3((0,0,.45)),.09,.09,s.wood,segs=1,taper=.6); [iron(s,p+V3((0,0,.4+.42*i)),p+V3((0,0,.82+.42*i)),V3((1,0,0)),.030-.011*i,.022-.008*i) for i in range(2)]
    return surf
@part('roof-shingles','shingles on a slope','Shingles','split wooden shingles laid one at a time, some gone, some mended',['shakes'],['roof', 'timber'])
def shingle(s,surf,nrm,MOS,sd,y0,y1,L,slope,P2):
    r=s.r; O=s.off; rows=max(3,int(slope/.215)); under=lambda q,v,d:surf(sd,v,y0+L*q,d); W2='timber/brown' if s.wood!='timber/silver' else 'timber/weathered'
    hole=lambda t,y:noise.noise(V3((y*.62+O*1.3,t*2.4+sd*3,O)))*.5+.5; mend=lambda t,y:noise.noise(V3((y*.45+O*.6,t*1.8+sd*4,O+8)))*.5+.5
    if not s.pc:
        if s.t=='headset':     # each course a step, with the shingles in the picture
            for i in range(rows): t0,t1=i/rows,(i+1.0)/rows; s.sheet('roof/shingle',lambda q,v:surf(sd,t0+(t1-t0)*v,y0+L*q,.045-.035*v),max(4,int(L/1.2)),1,2.,(lambda q,v:MOS(t0,y0+L*q,sd)),None,flip=sd<0,uvs=(O,i*slope/rows/2.))
        else: s.sheet('roof/shingle' if s.t=='far' else s.wood,lambda q,v:surf(sd,v,y0+L*q,.040),*((3,3) if s.t=='far' else (max(8,int(L)),8)),2.,lambda q,v:MOS(v,y0+L*q,sd),None,flip=sd<0,uvs=(O,0))
        s.sheet(s.wood,lambda q,v:under(q,v,-.07),*(dict(headset=(6,3),far=(3,3),hit=(max(8,int(L)),8))[s.t]),2.,flip=sd>0); return
    s.sheet(s.wood,lambda q,v:under(q,v,-.045),8,5,2.,flip=sd<0,damp=lambda q,v:.6); s.sheet(s.wood,lambda q,v:under(q,v,-.075),8,5,2.,flip=sd>0)
    for i in range(rows+1):
        t0=i/rows; y=y0-.03-r.random()*.12
        while y<y1:
            w=.11+.19*r.random(); h=hole(t0,y); gone=r.random()<.012+(max(0,h-(.86-.30*s.bald))*7 if s.bald else 0)
            if not gone:
                y_=min(y1+.03,y+w); c=(max(y0-.03,y)+y_)/2; w_=y_-max(y0-.03,y)
                if w_>.05:
                    new=s.patch and mend(t0,y)>.80-.22*s.patch; ta=max(0,t0-.012+r.normal()*.008); tb=min(1.0,ta+.40/slope); n=nrm(sd,(ta+tb)/2,c); A=surf(sd,ta,c)+n*(.030+.022*r.random()**2+(.03 if r.random()<.03 else 0)); B=surf(sd,tb,c)+n*.004; d=(B-A).normalized(); ax=V3((0,1,0)); ax=(ax+d*r.normal()*.045).normalized(); th=n*.018; q=ax*(w_/2-.004); m=W2 if new else s.wood; v0,v1,sz,o=s.strip(m)
                    V=[A-q,A+q,B+q,B-q,A-q-th,A+q-th,B+q-th,B-q-th]; F=[(0,1,2,3),(4,5,1,0),(5,6,2,1),(7,4,0,3)]; F=F if sd>0 else [f[::-1] for f in F]; ln=(B-A).length/sz; k=v0+(v1-v0)*min(1,w_/.21); U0=[(o,v0),(o,k),(o+ln,k),(o+ln,v0)]; U1=[(o,v0),(o,k),(o+.012,k),(o+.012,v0)]; U2=[(o,v0),(o+ln,v0),(o+ln,v0+.008),(o,v0+.008)]; s.add(m,V,F,[x for a in(U0,U1,U2,U2) for x in(a if sd>0 else a[::-1])],moss=0 if new else MOS(t0,c,sd),damp=.25*r.random())
            y+=w
@part('roof-slates-house','slates on a house roof','House slates','courses of slate for roof()',['slating'],['roof', 'slate'],second='roof() bends its slates to its own sag and moss. Owed: have it use slated()')
def slate(s,surf,nrm,MOS,sd,y0,y1,L,slope,P2):
    """the courses in the picture are 19 cm deep, so the real steps are cut to match them"""
    C=.1925; rows=max(3,round(slope/C)); O=round(s.off,2); h=slope/rows; sz=h*5.6/C; r=s.r
    if s.t in('pc','master'):
        for i in range(rows):
            t0,t1=i/rows,min(1,(i+1.25)/rows); n=max(6,int(L/.32)); wob=[r.normal()*.0045 for _ in range(n+1)]
            y=y0-(.13 if i%2 else 0)-r.random()*.03      # every slate is its own: a little askew, a chipped corner, some gone
            while y<y1-.02:
                w=(.20 if L<11 else .27)+.10*r.random(); a,b=max(y0,y),min(y1,y+w); y+=w
                if b-a<.05 or r.random()<.006+.05*s.bald: continue
                c,ww=(a+b)/2,b-a-.005; N_=nrm(sd,(t0+t1)/2,c); up=.030+.010*r.random()**3; t_=max(0,t0-.004*r.random()); A=surf(sd,t_,c)+N_*up; B=surf(sd,t1,c)+N_*.006; d=(B-A).normalized(); ax=(V3((0,1,0))+d*r.normal()*.022).normalized(); q=ax*ww/2; th=N_*-.009; k0,k1=[(.03*r.random() if r.random()<.22 else .003) for _ in(0,1)]; tl=r.normal()*.003
                if max(k0,k1)<.01: V=[A-q+N_*tl,A+q-N_*tl,B+q,B-q,A-q+th,A+q+th]; F=[(0,1,2,3),(4,5,1,0),(0,3,4),(1,5,2)]
                else: V=[A-q+d*k0+N_*tl,A-q+ax*k0*1.3,A+q-ax*k1*1.3,A+q+d*k1-N_*tl,B+q,B-q]; V+=[v+th for v in V[:4]]; F=[(0,1,2,3,4,5),(6,7,1,0),(7,8,2,1),(8,9,3,2),(0,5,6),(3,9,4)]
                F=F if sd>0 else [f[::-1] for f in F]; o=r.random(2)*3; uv=lambda k:(o[0]+(V[k]-A).dot(ax)/1.1,o[1]+(V[k]-A).dot(d)/1.1-(.02 if k>5 else 0)); s.add('roof/slate-one',V,F,[uv(k) for f in F for k in f],.12+.76*r.random(),MOS(t0,c,sd),.1+.3*r.random())
        for _ in range(int(L*slope*(.10+.55*s.bald))):      # the odd one has slipped
            t,y=r.random()*.93,y0+.2+r.random()*(L-.4); n=nrm(sd,t,y); d=(surf(sd,min(1,t+.03),y)-surf(sd,t,y)).normalized(); a=r.normal()*.22; x=(V3((0,1,0))*math.cos(a)+d*math.sin(a)); d2=n.cross(x)*(1 if n.cross(x).dot(d)>0 else -1); c=surf(sd,t,y)+n*.050; V=[c-x*.11,c+x*.11,c+x*.11+d2*.27-n*.03,c-x*.11+d2*.27-n*.03]; q,p=r.random()*5,int(r.random()*20)*C/5.6+.003; s.add('roof/slate-one',V,[(0,1,2,3) if sd>0 else (3,2,1,0)],[(q,p),(q+.2,p),(q+.2,p+.25),(q,p+.25)] if sd>0 else [(q,p+.25),(q+.2,p+.25),(q+.2,p),(q,p)])
    else: n=dict(headset=(8,rows//3),far=(3,3),hit=(max(8,int(L)),10))[s.t]; s.sheet('roof/slate',lambda q,v:surf(sd,v,y0+L*q,.030),*n,sz,lambda q,v:MOS(v,y0+L*q,sd),lambda q,v:.15,flip=sd<0,uvs=(O,.0015))
    s.sheet(s.wood,lambda q,v:surf(sd,v,y0+L*q,-.06),*(dict(far=(3,3),hit=(max(8,int(L)),8)).get(s.t,(6,4))),2.,flip=sd>0)
@part('roof-thatch','thatch on a slope','Thatch','a thick thatched coat laid in layers, with a pinned cap',['reed', 'straw roof'],['roof', 'straw'])
def thatch(s,surf,nrm,MOS,sd,y0,y1,L,slope,P2,ridge=True):
    """a coat a foot thick with rounded edges, lumpy where it has been mended, and a thicker cap along the top"""
    TH=.26+.10*P2[0]; O=s.off; rnd=lambda d,R:math.sqrt(max(0,1-max(0,1-d/R)**2)); sz=max(5.,slope/.92); pc=s.pc
    def ease(q,n,edge,both=True):      # crowd the first few steps into the rounded edge
        k=min(.34,3/n)
        if q<k: return edge*q/k
        if both and q>1-k: return 1-edge*(1-q)/k
        return edge+(q-k)/(1-(2 if both else 1)*k)*(1-(2 if both else 1)*edge)
    two=surf(1,1,(y0+y1)/2).x-surf(-1,1,(y0+y1)/2).x; two=abs(two)<.02 and ridge      # does the other slope meet this one? Then both coats turn upright towards the top and close over it: they used to leave a slot along the ridge
    w1=lambda t:max(0,min(1,(t-.80)/.20))**1.5 if two else 0.
    way=lambda t,y,lim=.96:(lambda n,w:(n*(1-w)+V3((0,0,1.12))*w) if w else n)(nrm(sd,min(lim,max(.05,t)),y),w1(t))
    bump=lambda t,y:(lambda w:noise.noise(V3((y*.9+O,t*3+sd*7,O)))*(1-w)+noise.noise(V3((y*.9+O,31.,O)))*w)(w1(t))
    nu,nv=(max(20,int(L/.13)),max(16,int(slope/.085))) if pc else dict(headset=(14,10),far=(6,5),hit=(max(16,int(L*1.6)),14))[s.t]
    def course(d,y):      # laid in coats from the eave up: each coat's cut ends stand proud of the one below
        k=(d+.10*noise.noise(V3((y*1.1+O,3.,sd)))+.05*noise.noise(V3((y*3.7+O,8.,sd))))/.42; f=k-math.floor(k); return (min(1,f/.16) if f<.16 else 1-(f-.16)/.84)-.5
    def top(q,v):
        y=y0+L*ease(q,nu,.30/L); t=ease(v,nv,.055,False); n=way(t,y); lump=.055*bump(t,y)+(1-w1(t))*((.020*noise.noise(V3((y*5+O,t*slope*2.2,sd)))+.011*noise.noise(V3((y*13+O,t*slope*3.,sd+2)))+.034*course(t*slope,y)) if pc else 0); k=rnd(t*slope,.30)*rnd(min(y-y0,y1-y),.26); return surf(sd,t,y)+n*(TH+lump)*k
    s.sheet('roof/thatch',top,nu,nv,sz,lambda q,v:MOS(v,y0+L*q,sd),lambda q,v:.35*(v<.12)+.2*(q<.05 or q>.95),flip=sd<0,uvs=(O,.005),rnd=.45+.2*P2[1]); s.sheet('roof/thatch' if s.full else s.wood,lambda q,v:surf(sd,v,y0+L*q,-.005),*((8,5) if s.full else (3,3) if s.t=='far' else (max(8,int(L)),8)),sz,None,lambda q,v:.7,flip=sd>0,uvs=(O,.1),rnd=.12)
    T0=.84; sc=.5 if P2[2]<.6 else 0
    def cap(q,v):
        y=y0+.10+(L-.20)*q; t=T0+(.03*abs(math.sin(math.pi*y/.55)) if sc and pc else 0); t=t+(1-t)*max(0,(v-.25)/.75); n=way(t,y); return surf(sd,t,y)+n*(TH+.055*bump(t,y)+.075*min(1,v/.25))*rnd(min(y-y0,y1-y),.26)
    s.sheet('roof/thatch',cap,nu if pc else max(6,nu//2),8 if pc else 4,sz,lambda q,v:MOS(.9,y0+L*q,sd)*.6,lambda q,v:.5*(v<.2),flip=sd<0,uvs=(O+.4,.3),rnd=.25)
    if pc and P2[3]<.7:      # hazel rods pinning the cap down
        n=int(L/.45)
        for i in range(n):
            a,b=y0+.25+(L-.5)*i/n,y0+.25+(L-.5)*(i+1)/n; g=lambda y,t:surf(sd,t,y)+way(t,y)*(TH+.085+.055*bump(t,y)); q,w=(.89,.95) if i%2 else (.95,.89); s.beam(g(a,q),g(b,w),.018,.018,'timber/brown',up=nrm(sd,.92,a),ch=0,segs=1,ends=False)
@part('roof-slates','slates on any slope','Slates','slates laid one at a time on any slope, half over the one below, a few slipped, with holes where they have gone',['slating', 'tiles'],['roof', 'slate'])
def slated(s,surf,U0,U1,V0,V1,keep,exp=.21,w=.27,L=.40,m='roof/slate-one',seed=0,back=False,big=1.):
    """each slate its own, half over the one below, a few slipped. keep(u,v): has it stayed on. back: nothing is boarded beneath, so give each slate an underside in the lighter versions too. big: a roof seen from far off, fewer and bigger, still in rows"""
    w,exp=(w,exp) if s.pc else (w*1.5,exp*1.27)
    if big>1: w,exp,L=w*big,exp*big,max(L,exp*big*1.25)
    R=np.random.default_rng(s.seed*733+seed); v=V0; k=0; e=.05
    while v<V1-.04:
        u=U0-(w*.5 if k%2 else 0)
        while u<U1:
            q=R.random(9); ww=w*(.78+.44*q[0]); a,b=max(U0,u),min(U1,u+ww-.007); u+=ww; um=(a+b)/2
            if b-a<.07 or not keep(um,min(V1,v+exp*.5)): continue
            c=surf(um,v); ax=(surf(um+e,v)-c).normalized(); up=(surf(um,v+e)-c).normalized(); n=ax.cross(up).normalized(); n=n if n.z>0 else -n; loose=q[4]>.965; sl=(q[2]-.5)*.035+(.30*(q[3]-.5) if loose else 0); dv=-.12*q[5] if loose else (q[5]-.5)*.02; t=(.008+.007*q[1])*(1 if big<=1 else 2.6); ln=min(L,V1-v+.02); up2=(up*math.cos(sl)+ax*math.sin(sl)); ax2=(ax*math.cos(sl)-up*math.sin(sl)); ch=.022*q[7]*(q[8]>.5)
            A=lambda x,y,h:c+ax2*(x-um)+up2*(y+dv)+n*(.052+h+.030*(1-y/L)+.004*q[6]+.02*loose); p=[A(a+ch,0,0),A(b-ch*.4,.006*q[0],0),A(b,ln,0),A(a,ln,0)]; p+=[A(a+ch,0,t),A(b-ch*.4,.006*q[0],t),A(b,ln,t),A(a,ln,t)]; F=[(4,5,6,7),(0,1,5,4)]+([(1,2,6,5),(3,0,4,7),(3,2,1,0)] if s.pc else [(3,2,1,0)] if back or U1-U0<3 else []); rt=(p[1]-p[0]).cross(p[3]-p[0]).dot(n)>0; F=F if rt else [f[::-1] for f in F]; o=(q[1]*3,q[2]*3); s.add(m,p,F,[(o[0]+(p[i]-p[0]).dot(ax2)/1.1,o[1]+(p[i]-p[0]).dot(up2)/1.1-(.02 if i>3 else 0)) for f in F for i in f],.10+.80*q[3],.35*max(0,nz(um*1.2,v*1.2,s.off)),.1+.3*q[6])
        v+=exp; k+=1
@part('roof-slates-broken','slate roof with holes in it','Broken slate roof','slates on a roof that has been hit: each its own up close, cells of them further off, boards beneath, ragged holes',['ruined roof','shelled roof'],['roof','slate','ruin'])
def slates(s,surf,U0,U1,V0,V1,cu,cv,keep,m=SL,under=True,size=5.6,lift=.05):
    """slates laid in cells, so that a hole has a ragged edge. surf(u,v): u metres along, v metres up the slope. keep(u,v): is it still there"""
    if near(s): 
        slated(s,surf,U0,U1,V0,V1,keep,seed=int(abs(surf(U0,V0).y)*100+U1*10+(surf(U0,V0).y>0)*7)); m=None
    elif s.full and m==SL: slated(s,surf,U0,U1,V0,V1,keep,seed=int(U1*10+(surf(U0,V0).y>0)*7),big=1.45); m=None      # across a valley it still wants its rows
    k=s.lod**.8 if s.full else 2.2; nu,nv=max(2,round((U1-U0)/(cu*k))),max(2,round((V1-V0)/(cv*k))); n=(surf(U1,V0)-surf(U0,V0)).cross(surf(U0,V1)-surf(U0,V0)).normalized(); n=n if n.z>0 else -n; right=(surf(U1,V0)-surf(U0,V0)).cross(surf(U0,V1)-surf(U0,V0)).z>0
    for j in range(nv):
        for i in range(nu):
            a,b,c,d=U0+(U1-U0)*i/nu,U0+(U1-U0)*(i+1)/nu,V0+(V1-V0)*j/nv,V0+(V1-V0)*(j+1)/nv; um,vm=(a+b)/2,(c+d)/2
            if not keep(um,vm): continue
            r=s.r.random(4)*.014 if s.full else [0]*4; e=[(.0,0) if keep(um+(q if ax==0 else 0),vm+(q if ax else 0)) else (.12,0) for ax,q in((0,-(b-a)),(0,(b-a)))]
            a_,b_=a+(e[0][0]*s.r.random()*2 if s.full else 0),b-(e[1][0]*s.r.random()*2 if s.full else 0)
            Q=[surf(a_,c)+n*(lift+.02+r[0]),surf(b_,c)+n*(lift+.02+r[1]),surf(b_,d+.03)+n*(lift+r[2]*.4),surf(a_,d+.03)+n*(lift+r[3]*.4)]; u=[(a_/size+s.off,c/size),(b_/size+s.off,c/size),(b_/size+s.off,d/size),(a_/size+s.off,d/size)]
            m and s.add(m,Q if right else Q[::-1],[(0,1,2,3)],u if right else u[::-1],rnd=.42+.2*s.r.random())
            if under: Q=[surf(a_,c),surf(b_,c),surf(b_,d),surf(a_,d)]; w=[(a_/2,c/2),(b_/2,c/2),(b_/2,d/2),(a_/2,d/2)]; s.add(TI,Q[::-1] if right else Q,[(0,1,2,3)],w[::-1] if right else w,rnd=.3,damp=.5)
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
