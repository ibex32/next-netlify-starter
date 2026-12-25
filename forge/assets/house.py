"""A house for the Cluster. No two alike: life() decides what kind of house it is and what has happened to it since.
style=forest: stone foot. style=fen: up on piles, boarded against the wet. Every option has a sensible default, so build(s) alone still works."""
from forge.structure import *
WALLS=dict(daub='plaster/rough',limewash='plaster/limewash',ochre='plaster/ochre',soot='plaster/soot'); STONE=dict(stone='stone/slates',mossstone='stone/mossy')
FRAMES=dict(few=(1.55,0,.30,0),square=(1.05,1,.25,0),close=(.56,0,.10,0),cross=(1.30,1,.78,.45),tall=(.95,0,.45,0))     # post spacing, middle rail, how often braced, how often crossed
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q)
def life(r,style='forest'):
    """one life. r is a dice. Kinds come first, then numbers inside what that kind could be, then mishaps"""
    fen=style=='fen'; K=pick(r,['cottage','hut','longhouse','workshop','loft','cottage'] if fen else ['cottage','cottage','hut','longhouse','townhouse','townhouse','tallhouse','cornerhouse','cornerhouse','workshop','hall']); age=u(r,.1,1)
    B=dict(cottage=((4.3,5.6),(5.6,8.4),1,(2.0,2.5),(1.15,1.55)),hut=((3.3,4.0),(3.9,5.2),1,(1.8,2.05),(1.2,1.6)),longhouse=((5.0,6.2),(10.5,14.5),1,(1.9,2.3),(1.1,1.45)),townhouse=((4.4,5.8),(6.8,9.6),2,(2.2,2.6),(1.25,1.75)),tallhouse=((3.7,4.5),(4.6,6.6),3,(2.2,2.5),(1.4,1.9)),cornerhouse=((4.6,5.6),(7.0,9.4),2,(2.2,2.5),(1.2,1.6)),workshop=((5.0,6.4),(6.0,8.6),1,(2.4,2.9),(.85,1.2)),hall=((6.4,7.4),(11.0,14.0),1,(2.8,3.3),(1.3,1.6)),loft=((4.2,5.2),(5.6,7.6),2,(2.1,2.4),(1.1,1.5)))[K]
    W,D,H1=u(r,*B[0]),u(r,*B[1]),u(r,*B[3]); poor=K in('hut','cottage','longhouse'); wall=pick(r,['daub','daub','limewash','ochre','soot'])
    L=dict(style=style,kind=K,W=W,D=D,storeys=B[2],H1=H1,H2=u(r,1.85,2.2),jet=0. if K=='loft' else u(r,.0,.55),rise=round(W/2*u(r,*B[4]),2),cover=pick(r,['thatch','thatch','shingle'] if poor else ['shingle','slate','shingle','slate','thatch']),wood=pick(r,['timber/weathered','timber/silver','timber/weathered']),frame=pick(r,list(FRAMES)),
      wall1='boards' if fen or (K=='workshop' and r.random()<.7) else pick(r,['stone','stone','mossstone',wall,wall]) if B[2]>1 or K=='hall' else pick(r,[wall,wall,wall,'stone','boards']),wall2='boards' if K=='loft' else pick(r,[wall,wall,wall,'boards']),gab=pick(r,['boards','daub','boards']),
      wing=int(K=='cornerhouse' or (K=='hall' and r.random()<.5)),shed=int(r.random()<(.55 if poor or K=='workshop' else .3)),dormer=int(r.random()*3) if K in('townhouse','hall','cornerhouse','longhouse') and r.random()<.75 else 0,porch=int(r.random()<.3 and not fen),
      chim=pick(r,['none','ridge','end'] if poor else ['side','ridge','end','side']),moss=u(r,.05,.35+.6*age),bald=round(max(0,age-.45)*r.random()*.9,2),patch=u(r,0,.9) if r.random()<.45 else 0,shut=u(r,.05,.4),lit=u(r,.3,.85),tone=u(r,-.22,.2),
      lean=round((r.random()-.5)*.11*age,3),leany=round((r.random()-.5)*.05*age,3),twist=round((r.random()-.5)*1.6*age,2),sink=u(r,.02,.05+.22*age),bulge=u(r,.02,.04+.09*age),sag=u(r,.05,.10+.28*age),shore=int(age>.7 and r.random()<.6)); return L
def openings(s,L,H,dens=.7,lit=.3,shut=.15,keep=None,lo=.90):
    """windows where somebody wanted one. Always throws the same number of dice"""
    R=s.p.random((8,6)); n=max(1,min(8,int(L/1.75))); O=[]
    for i in range(n):
        a=R[i]; w=.50+.55*a[1]**1.5; h=.50+.5*a[2]; c=(i+.5)*L/n+(a[0]-.5)*.55; x0=max(.32,min(L-.32-w,c-w/2)); z0=min(H-h-.28,lo+.22*(a[3]-.4))
        if a[4]<dens and L>1.4 and not(keep and x0<keep[1]+.35 and x0+w>keep[0]-.35) and not(O and x0<O[-1][1]+.3): O.append((x0,x0+w,z0,z0+h,'lit' if a[5]<lit else 'shut' if a[5]>1-shut else 'dark'))
    return O
def cut(cells,h):
    o=[]
    for a,b,c,d in cells:
        x0,x1,z0,z1=max(a,h[0]),min(b,h[1]),max(c,h[2]),min(d,h[3])
        if x1-x0<.01 or z1-z0<.01: o.append((a,b,c,d)); continue
        o+=[q for q in((a,x0,c,d),(x1,b,c,d),(x0,x1,c,z0),(x0,x1,z1,d)) if q[1]-q[0]>.02 and q[3]-q[2]>.02]
    return o
def wall(s,o,dx,out,W,H,holes=(),kind='daub',frame='square'):
    """one wall. o: bottom left seen from outside, dx: along it, out: which way it faces. holes: (x0,x1,z0,z1,kind)"""
    o,dx,out=V3(o),V3(dx).normalized(),V3(out).normalized(); up=V3((0,0,1)); P=lambda x,z,d=0:o+dx*x+up*z+out*d; T=.17; step,mid,brc,crs=FRAMES[frame]; X=split(W,step); wd=s.wood; B=lambda a,b,w=T,h=.19,d=.035,**k:s.beam(P(*a,d),P(*b,d),w,h,wd,up=out,**k); far=s.t=='far'; boards=kind=='boards'; stone=kind in STONE; dice=s.p.random((40,5))
    if not stone:
        gaps=[h for h in holes if h[4]=='way']; ends=[-.05]+[v for h in sorted(gaps) for v in(h[0],h[1])]+[W+.05]; [B((p,T/2),(q,T/2),segs=3,damp=.5) for p,q in zip(ends[::2],ends[1::2])]; B((-.05,H-T/2),(W+.05,H-T/2),segs=3)
        for i,x in enumerate(X):
            if any(h[0]-.05<x<h[1]+.05 for h in holes) or (far and 0<i<len(X)-1 and (i%2 or step<.7)): continue
            B((x,T),(x,H-T),w=T*(.8+.35*dice[i,3]) if 0<i<len(X)-1 else .21,damp=.25)
        m=H*(.46+.12*dice[39,0])
        if not far and not boards:
            for i,(a,b) in enumerate(zip(X,X[1:])):
                k,k2,k3,k4,k5=dice[i]; busy=any(h[0]<b and h[1]>a for h in holes)
                if mid:      # the middle rail stops at anything that opens
                    G=[(a+T/2,b-T/2)]
                    for h in holes:
                        if h[2]-.08<m<h[3]+.08: G=[g for p,q in G for g in((p,min(q,h[0])),(max(p,h[1]),q)) if g[1]-g[0]>.10]
                    for p,q in G: B((p,m),(q,m),w=.13,d=.030)
                if k<brc and not busy:
                    z0,z1=((T,m) if k2<.6 else (m,H-T)) if mid else (T,H-T); q=(a+.12,b-.12); q=q if k3<.5 else q[::-1]; B((q[0],z0+.02),(q[1],z1-.02),w=.12,h=.12,d=.066)
                    if k4<crs: B((q[1],z0+.02),(q[0],z1-.02),w=.12,h=.11,d=.066)
    if boards:   # upright boards, uneven at the foot
        x=0
        while x<W-.02:
            w=min(W-x,.15+.15*s.r.random()) if not far else min(W-x,1.3); c=x+w/2; hh=[h for h in holes if h[0]<c<h[1]]; gone=s.full and s.r.random()<s.bald*.05
            for z0,z1 in ([(0.03,H-.05)] if not hh else [(.03,h[2]) for h in hh if h[2]>.1]+[(h[3],H-.05) for h in hh]): gone or s.beam(P(c,z0-s.r.random()*.09*s.full,.012+s.j(.008)*s.full),P(c+s.j(.012)*s.pc,z1,.012),w-.008,.035,s.board,up=out,ch=.004,segs=1,damp=.55 if z0<.1 else 0,ends=s.full,moss=.15*s.mo)
            x+=w
    pu=np.random.default_rng(int(s.seed*31+abs(s.off)*97)%99991).random((16,3)); fill=STONE.get(kind) or (s.board if boards else WALLS[kind]); n=lambda L:max(1,int(L/((.105 if s.fine else .16) if s.pc else .24 if s.fine and s.full else .9))); amp=.030 if stone else .010
    for i,(a,b) in enumerate(zip(X,X[1:]) if not stone else []):
        cells=[(a,b,0,H)]
        for h in holes: cells=cut(cells,h)
        bare=not boards and not stone and dice[i,4]<s.bald*.28 and len(cells)==1      # the daub has come away here
        for a_,b_,c_,d_ in cells:
            sd=s.off+i*3.7; dq=lambda x,z:min(x-a-T/2,b-T/2-x,z-T,H-T-z); base=(-.035 if boards else .096)-.10*bare; pil=lambda x,z:(.016*(1-math.exp(-max(0,dq(x,z))/.055))-.014+.011*noise.noise(V3((x*2.1+sd,z*2.1,sd)))+.006*noise.noise(V3((x*6+sd,z*4.4,sd+3)))) if s.full and not boards and not bare else 0
            f=lambda q,v:(lambda x,z:P(x,z,base+pil(x,z)))(a_+(b_-a_)*q,c_+(d_-c_)*v); mo=s.mo
            s.sheet('timber/brown' if bare else fill,f,1 if boards else n(b_-a_),1 if boards else n(d_-c_),2.5 if stone else 2.0,(lambda q,v:mo*max(0,.55-(c_+(d_-c_)*v)*.45)) if not boards else None,(lambda q,v:max(0,.8-(c_+(d_-c_)*v)*.55)+.25*(v>.9)),uvs=((a_-a)/2.+pu[i%16,0]*5,c_/2.+pu[i%16,1]*5),rnd=.30+.3*(.5+s.tone)+.14*pu[i%16,2])
            if bare and s.full:      # and the sticks show
                for j in range(int((d_-c_-.3)/.10)): z=c_+.2+j*.10; s.beam(P(a_+.06,z,-.040+.012*(j%2)),P(b_-.06,z+s.j(.03),-.040+.012*((j+1)%2)),.030,.022,'timber/brown',up=out,ch=0,segs=1,ends=False)
    if stone:
        s.masonry(lambda l,z,d=0:P(l,z,.02+d),W,H,fill,course=(.13,.27),long_=(.20,.58),holes=[(max(0,h[0]-.03),min(W,h[1]+.03),h[2],h[3]+(.17 if h[4] not in('door','way') else .05)) for h in holes],moss=lambda l,z:s.mo*max(0,.55-z*.45),damp=lambda l,z:max(0,.8-z*.55))
        for h in holes: h[4] not in('door','way') and s.beam(P(h[0]-.2,h[3]+.09,.03),P(h[1]+.2,h[3]+.09,.03),.18,.22,wd,up=out)
    for x0,x1,z0,z1,k in holes: (window if k not in('door','open','way') else door)(s,P,out,x0,x1,z0,z1,k)
def reveal(s,P,x0,x1,z0,z1,d0,d1,m):
    for a,b in(((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0))): s.sheet(m,lambda q,v,a=a,b=b:P(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q,d1+(d0-d1)*v),1,1,2.,None,lambda q,v:.4)
def window(s,P,out,x0,x1,z0,z1,k):
    F=lambda a,b,w=.075,h=.12,d=.082:s.beam(P(*a,d),P(*b,d),w,h,s.wood,up=out,ch=.008,segs=1); IN=-.09
    F((x0-.03,z0),(x1+.03,z0),.09,.20,.09); F((x0-.03,z1),(x1+.03,z1)); F((x0,z0),(x0,z1)); F((x1,z0),(x1,z1)); w=x1-x0; sh,two,hang,dq,sty,rm=s.p.random(6); drp=(dq-.5)*.07 if hang<.35 else 0
    if k=='gap':      # nothing in it: the room behind brings its own glass
        s.full and reveal(s,P,x0,x1,z0,z1,.03,IN,s.wood)
    elif k=='shut':
        s.sheet(s.board,lambda q,v:P(x0+w*q,z0+(z1-z0)*v,-.02),1,1,1.8)
        if s.t!='far':
            for i in range(3): zz=z0+(z1-z0)*(i+.5)/3; s.beam(P(x0-.10,zz+(dq-.5)*.12*(i-1),.160),P(x1+.10,zz-(dq-.5)*.12*(i-1)+(hang-.5)*.08,.160),.15,.028,'timber/brown',up=out,ch=.003,segs=1)
        return
    if k=='lit': s.light(P((x0+x1)/2,(z0+z1)/2,.12))
    if k!='gap': s.sheet('glass/lit' if k=='lit' else 'glass/dark',lambda q,v:P(x0+w*q,z0+(z1-z0)*v,IN),1,1,1.,uvs=(10*int(rm*60)+5-w/2,0))      # the whole tens say which room it is
    if s.full and k!='gap':
        reveal(s,P,x0,x1,z0,z1,.03,IN,s.wood); F(((x0+x1)/2,z0),((x0+x1)/2,z1),.045,.06,IN+.03); H=z1-z0
        if sty<.35: F((x0,z0+H*.52),(x1,z0+H*.52),.04,.05,IN+.03)
        elif s.pc:   # leaded panes, on the slant or square
            for half in(0,1):
                a=x0+half*w/2; b=a+w/2
                if sty>.78:
                    for i in range(1,5): lead(s,P(a,z0+H*i/5,IN+.008),P(b,z0+H*i/5,IN+.008),out)
                    lead(s,P((a+b)/2,z0,IN+.008),P((a+b)/2,z1,IN+.008),out); continue
                for i in range(-6,12):
                    for sg in(1,-1):
                        c=i*.115; (xa,za),(xb,zb)=[(xx,z0+((xx-a)*1.35+c if sg>0 else (b-xx)*1.35+c)) for xx in(a,b)]; t0,t1,dz=0,1,zb-za; bad=False
                        for lo,q in((z0,1),(z1,-1)):
                            f1,f2=(za-lo)*q,(zb-lo)*q
                            if f1<0 and f2<0: bad=True; break
                            if f1<0: t0=max(t0,f1/(f1-f2))
                            if f2<0: t1=min(t1,f1/(f1-f2))
                        if not bad and t1-t0>.03: lead(s,P(xa+(xb-xa)*t0,za+dz*t0,IN+.008),P(xa+(xb-xa)*t1,za+dz*t1,IN+.008),out)
    if s.t!='far' and sh<.6:      # a shutter, sometimes hanging, sometimes half to
        for sd in ((0,1) if two<.5 else (0,)):
            x=x0-.05 if sd==0 else x1+.05; sg=-1 if sd==0 else 1; dr=drp; op=.30 if hang>.8 else 0
            for i in range(3): xx=x+sg*(.08+i*w*.17); s.beam(P(xx,z0-.02+dr*i,.152+op*(i+.5)/3*w),P(xx+dr,z1+.02+dr*i,.152+op*(i+.5)/3*w),w*.165,.022,s.board,up=out,ch=.003,segs=1)
            for z in(z0+.14,z1-.14): s.beam(P(x+sg*.02,z,.173),P(x+sg*(.06+w*.5),z+dr*2,.173+op*w),.06,.018,s.board,up=out,ch=.003,segs=1)
def lead(s,a,b,out,w=.010):
    d=(b-a).normalized(); x=out.cross(d).normalized()*w/2; o=out*.006; V=[a-x,a+o,a+x,b-x,b+o,b+x]; s.add('iron/forged',V,[(0,1,4,3),(1,2,5,4)],[(0,0),(.02,0),(.02,.3),(0,.3)]*2)
def door(s,P,out,x0,x1,z0,z1,k):
    F=lambda a,b,w=.13,h=.20,d=.05,**q:s.beam(P(*a,d),P(*b,d),w,h,s.wood,up=out,segs=2,**q); F((x0,z0),(x0,z1+.05),damp=.6); F((x1,z0),(x1,z1+.05),damp=.6); F((x0-.14,z1+.08),(x1+.14,z1+.08),.17,.24); n=5 if s.full else 1; w=(x1-x0-.12)/n; IN=-.10; sty,rm=s.p.random(2)
    if s.full: reveal(s,P,x0+.05,x1-.05,z0,z1,.0,IN,s.wood)
    if k=='way': return      # an open doorway. The door is its own piece, so it can swing
    if k=='open':      # left on the latch: the room shows past it
        s.sheet('glass/lit',lambda q,v:P(x0+(x1-x0)*q,z0+(z1-z0)*v,IN-.02),1,1,1.,uvs=(10*int(rm*60)+5-(x1-x0)/2,0)); s.light(P((x0+x1)/2,z0+1.1,.25)); c,sn=math.cos(1.05),math.sin(1.05); O=P(x0+.07,0,IN+.02); ax=(P(1,0)-P(0,0)); Q=lambda x,z:O+ax*(x*c)+out*(x*sn)+V3((0,0,z)); on=out*c-ax*sn
        for i in range(n): cc=w*(i+.5); s.beam(Q(cc,z0+.03),Q(cc,z1-.03),w-.007*s.full,.05,s.board,up=on,ch=.004,segs=1,damp=.5)
        return
    for i in range(n): c=x0+.06+w*(i+.5); s.beam(P(c,z0+.02,IN+s.j(.003)*s.pc),P(c,z1,IN),w-.007*s.full,.05,s.wood if sty<.5 else s.board,up=out,ch=.004,segs=1,damp=.7)
    if s.full:
        for z in(z0+.35,z1-.35): iron(s,P(x0+.07,z,IN+.034),P(x1-.18,z,IN+.034),out,.055,.010)
        ring(s,P(x1-.20,z0+(z1-z0)*.5,IN+.045),out,.055)
def iron(s,a,b,out,w,t):
    d=(b-a).normalized(); x=out.cross(d).normalized()*w/2; o=out*t; L=(b-a).length; V=[a-x,a+x,a+x+o,a-x+o,b-x,b+x,b+x+o,b-x+o]; F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]; s.add('iron/forged',V,F,[(0,0),(w/.5,0),(w/.5,L/.5),(0,L/.5)]*6)
def ring(s,c,out,R,t=.007):
    x=V3((0,0,1)).cross(out).normalized(); y=V3((0,0,1)); k=14 if s.pc else 6; V=[];F=[];U=[]
    for i in range(k):
        a=2*math.pi*i/k; e=x*math.cos(a)+y*math.sin(a)
        for j in range(4): b=2*math.pi*j/4+.78; V.append(c-y*R+e*(R+t*math.cos(b))+out*t*math.sin(b))
    for i in range(k):
        for j in range(4): F.append((i*4+j,i*4+(j+1)%4,((i+1)%k)*4+(j+1)%4,((i+1)%k)*4+j)); U+=[(0,0),(.02,0),(.02,.05),(0,.05)]
    s.add('iron/forged',V,F,U)
def roof(s,cx,y0,y1,half,z,rise,sag=.14,over=.45,flare=.30,sides=(-1,1),spike=True,ridge=True,cover=None):
    """slopes that have sunk, eaves that kick out. sides=(1,) is a lean-to. Returns surf(side,t,y): t 0 at the eave, 1 at the ridge"""
    e=half+over; L=y1-y0; r=s.r; cov=cover or s.cover; k_=over*rise/half*.75; O=s.off
    def surf(sd,t,y,lift=0):
        f=(y-y0)/L; zz=z-k_+(rise+k_)*(t-flare*.16*math.sin(math.pi*min(1,t*1.15))*(1-t)); zz-=sag*math.sin(math.pi*min(1,max(0,f)))**.8*(.35+.65*t)+.07*noise.noise(V3((y*.55+O,t*1.7+sd*5,cx+O))); return V3((cx+sd*e*(1-t),y,zz+lift))
    slope=math.hypot(e,rise+k_)
    def nrm(sd,t,y): v=((surf(sd,min(1,t+.02),y)-surf(sd,max(0,t-.02),y)).cross(V3((0,1,0)))*(-sd)).normalized(); return v if v.z>0 else -v
    MOS=lambda t,y,sd:max(0,min(1,(noise.noise(V3((y*.5+O,t*2.1+sd*9,O*.7)))*.75+noise.noise(V3((y*2.3+O,t*9,sd)))*.55+.34*(1-t)+.10*sd-.02)*s.mo*1.35)); P2=s.p.random(4)
    for sd in sides: dict(thatch=thatch,slate=slate,shingle=shingle)[cov](s,surf,nrm,MOS,sd,y0,y1,L,slope,P2)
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
def thatch(s,surf,nrm,MOS,sd,y0,y1,L,slope,P2):
    """a coat a foot thick with rounded edges, lumpy where it has been mended, and a thicker cap along the top"""
    TH=.26+.10*P2[0]; O=s.off; rnd=lambda d,R:math.sqrt(max(0,1-max(0,1-d/R)**2)); sz=max(5.,slope/.92); pc=s.pc
    def ease(q,n,edge,both=True):      # crowd the first few steps into the rounded edge
        k=min(.34,3/n)
        if q<k: return edge*q/k
        if both and q>1-k: return 1-edge*(1-q)/k
        return edge+(q-k)/(1-(2 if both else 1)*k)*(1-(2 if both else 1)*edge)
    nu,nv=(max(20,int(L/.13)),max(16,int(slope/.085))) if pc else dict(headset=(14,10),far=(6,5),hit=(max(16,int(L*1.6)),14))[s.t]
    def course(d,y):      # laid in coats from the eave up: each coat's cut ends stand proud of the one below
        k=(d+.10*noise.noise(V3((y*1.1+O,3.,sd)))+.05*noise.noise(V3((y*3.7+O,8.,sd))))/.42; f=k-math.floor(k); return (min(1,f/.16) if f<.16 else 1-(f-.16)/.84)-.5
    def top(q,v):
        y=y0+L*ease(q,nu,.30/L); t=ease(v,nv,.055,False); n=nrm(sd,min(.96,max(.05,t)),y); lump=.055*noise.noise(V3((y*.9+O,t*3+sd*7,O)))+((.020*noise.noise(V3((y*5+O,t*slope*2.2,sd)))+.011*noise.noise(V3((y*13+O,t*slope*3.,sd+2)))+.034*course(t*slope,y)) if pc else 0); k=rnd(t*slope,.30)*rnd(min(y-y0,y1-y),.26); return surf(sd,t,y)+n*(TH+lump)*k
    s.sheet('roof/thatch',top,nu,nv,sz,lambda q,v:MOS(v,y0+L*q,sd),lambda q,v:.35*(v<.12)+.2*(q<.05 or q>.95),flip=sd<0,uvs=(O,.005),rnd=.45+.2*P2[1]); s.sheet('roof/thatch' if s.full else s.wood,lambda q,v:surf(sd,v,y0+L*q,-.005),*((8,5) if s.full else (3,3) if s.t=='far' else (max(8,int(L)),8)),sz,None,lambda q,v:.7,flip=sd>0,uvs=(O,.1),rnd=.12)
    T0=.84; sc=.5 if P2[2]<.6 else 0
    def cap(q,v):
        y=y0+.10+(L-.20)*q; t=T0+(.03*abs(math.sin(math.pi*y/.55)) if sc and pc else 0); t=t+(1-t)*max(0,(v-.25)/.75); n=nrm(sd,min(.96,t),y); return surf(sd,t,y)+n*(TH+.055*noise.noise(V3((y*.9+O,t*3+sd*7,O)))+.075*min(1,v/.25))*rnd(min(y-y0,y1-y),.26)
    s.sheet('roof/thatch',cap,nu if pc else max(6,nu//2),8 if pc else 4,sz,lambda q,v:MOS(.9,y0+L*q,sd)*.6,lambda q,v:.5*(v<.2),flip=sd<0,uvs=(O+.4,.3),rnd=.25)
    if pc and P2[3]<.7:      # hazel rods pinning the cap down
        n=int(L/.45)
        for i in range(n):
            a,b=y0+.25+(L-.5)*i/n,y0+.25+(L-.5)*(i+1)/n; g=lambda y,t:surf(sd,t,y)+nrm(sd,t,y)*(TH+.085+.055*noise.noise(V3((y*.9+O,t*3+sd*7,O)))); q,w=(.89,.95) if i%2 else (.95,.89); s.beam(g(a,q),g(b,w),.018,.018,'timber/brown',up=nrm(sd,.92,a),ch=0,segs=1,ends=False)
def gable(s,cx,y,out,half,z,rise,win='dark',fill='boards'):
    """the end wall under the roof: boarded, or framed and daubed"""
    dq=s.p.random(3); w=.21 if s.pc else .42 if s.full else half; x=-half; o=V3((0,out,0)); hw=.26+.12*dq[1]; hole=(-hw,hw,z+rise*.17,z+rise*.17+.55+.35*dq[2]); hole=hole if dq[0]<.72 and rise>2.2 else None; top=lambda q:z+rise*(1-abs(q)/half)
    if fill!='boards': w=.35 if s.full else half; x=-half; m=WALLS[fill]
    while x<half-.01:
        ww=min(half-x,w*(.8+.4*s.r.random()) if s.full and fill=='boards' else w); c=x+ww/2; tp=top(c)-.12; b=z-.06-.05*s.r.random()*s.full
        for a,t in ([(b,tp)] if not(hole and hole[0]<c<hole[1]) or not s.full else [(b,hole[2]),(hole[3],tp)]):
            if t-a>.05:
                if fill!='boards' and s.t!='far':
                    h=(lambda q:top(q)-.06) if t==tp else (lambda q:t); k=(max(1,int(ww/.17)),max(1,int((max(h(x),h(x+ww))-a)/.2))) if s.pc else (1,1 if s.t=='hit' else 2); g=lambda q,v:(lambda X,z:V3((cx+X,y+out*(.078+(.012*noise.noise(V3((X*2.2+s.off,z*2.2,out)))+.005*noise.noise(V3((X*6,z*5,out+s.off))) if s.full else 0)),z)))(x+ww*q,a+(h(x+ww*q)-a)*v); s.sheet(m,g,*k,2.,None,lambda q,v:.15,flip=out>0,uvs=(x/2+s.off,a/2),rnd=.35+.3*(.5+s.tone))
                elif s.t in('far','hit') or fill!='boards':
                    X0,X1=x,x+ww; lo=a; h=(lambda q:top(q)-.06) if t==tp else (lambda q:t); V=[V3((cx+X0,y,lo)),V3((cx+X1,y,lo)),V3((cx+X1,y,h(X1))),V3((cx+X0,y,h(X0)))]; q=[(X0/2,lo/2),(X1/2,lo/2),(X1/2,h(X1)/2),(X0/2,h(X0)/2)] if fill!='boards' else [(lo/2,X0/2),(lo/2,X1/2),(h(X1)/2,X1/2),(h(X0)/2,X0/2)]; s.add(s.board if fill=='boards' else m,V,[(0,1,2,3) if out<0 else (3,2,1,0)],q if out<0 else q[::-1],rnd=None if fill=='boards' else .35+.3*(.5+s.tone))
                else: s.beam((cx+c,y,a),(cx+c+s.j(.006),y,t),ww-.008,.034,s.board,up=o,ch=.004,segs=1,damp=.15)
        x+=ww
    if hole and s.full: window(s,lambda a,b,d=0:V3((cx+a,y+out*(d+.015),b)) if out<0 else V3((cx-a,y+out*(d+.015),b)),o,*hole,win)
    else: s.p.random(6)      # the plain versions skip this window but must still throw its dice
    B=lambda a,b,w=.15,h=.12:s.beam((cx+a[0],y+out*.05,a[1]),(cx+b[0],y+out*.05,b[1]),w,h,s.wood,up=o); s.beam((cx-half,y+out*.05,z),(cx+half,y+out*.05,z),.20,.22,s.wood,up=o,segs=3)
    if s.t!='far':
        B((-half*.42,z+rise*.585),(half*.42,z+rise*.585))
        if fill!='boards': [B((q*half,z+.1),(q*half,top(q*half)-.15),.14) for q in(-.62,-.30 if hole else -.33,.30 if hole else .33,.62)]; hole or B((0,z+.1),(0,z+rise-.2),.15); [B((q*half*.95,z+.1),(q*half*.62,top(q*half*.62)-.2),.12) for q in(-1,1)]
def chimney(s,x,y,z0,z1,w=.85,d=.70,m='stone/slates',lit=True):
    n=lambda L:max(1,int(L/.22)) if s.pc else max(1,int(L/2.2)); sd=s.p.random()*30; c=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]; nk=.55
    Q,L,T=s.path(c,True); h=z1-z0
    def P(l,g,e=0): k=1-.16*min(1,max(0,(g/h-nk)/.1)); p=Q(l,0,e); return V3((x+p.x*k,y+p.y*k,z0+g))
    s.masonry(P,L,h,m,turns=T,closed=True,course=(.12,.24),long_=(.18,.46),moss=lambda l,g:s.mo*(.5*(1-g/h)+.35*(g>h*.93)),damp=lambda l,g:.5*(1-g/h),dark=lambda l,g:max(0,g/h-.86)*5)
    s.block((x,y,z1+.05),w*.98,d*1.02,.12,m=m,rough=.012,moss=.5*s.mo); [s.block((x+q*w*.27,y,z1+.19),w*.22,d*.7,.18,m=m,rough=.015) for q in(-1,1)]; s.block((x,y,z1+.31),w*.92,d*.96,.07,m=m,rough=.012,moss=.6*s.mo); lit and s.smokes((x,y,z1+.42))
def foot(s,W,D,z,deep=.95):
    x,y=W/2+.06,D/2+.06; P,L,T=s.path([(-x,-y),(x,-y),(x,y),(-x,y)],True); hh=z+deep+.02
    s.masonry(lambda l,h,d=0:P(l,h-deep,d+.05*(1-h/hh)),L,hh,'stone/mossy' if s.mo>.5 else 'stone/slates',turns=T,closed=True,course=(.17,.34),long_=(.24,.72),proud=.040,moss=lambda l,h:s.mo*(.8*(1-h/hh)+.2),damp=lambda l,h:1-h/hh*.6)
    s.sheet('stone/mortar',lambda q,v:V3((-x+2*x*q,-y+2*y*v,z+.018)),1,1,1.4)
def piles(s,W,D,z,door):
    x0,y0=-W/2,-D/2; X=split(W,1.7); Y=split(D,1.8); w0=s.wood
    for x in X:
        for y in Y: s.beam((x0+x,y0+y,-1.1),(x0+x+s.j(.03),y0+y,z+.05),.24,.24,w0,segs=2,damp=1,up=(0,1,0))
    for y in Y: s.beam((x0-.15,y0+y,z-.05),(-x0+.15,y0+y,z-.05),.20,.24,w0,segs=3,damp=.8)
    if s.full: [s.beam((x0+a,y0+D*q,.1),(x0+b,y0+D*q,z-.15),.10,.12,w0,segs=1,damp=.9) for q in(0,1) for a,b in((0,1.6),(W,W-1.6))]
    n=int((W+.1)/.24) if s.full else 1
    for i in range(n): w=(W+.4)/n; s.beam((x0-.2+w*(i+.5),y0-1.35-(s.r.random()*.12 if s.full else .06),z+.10),(x0-.2+w*(i+.5),y0+.06,z+.10),w-.012,.045,s.board,up=(0,0,1),segs=1,ch=.004,damp=.6,moss=.2*s.mo)
    for x in(x0-.1,-x0+.1): s.beam((x,y0-1.28,-1.0),(x,y0-1.28,z+1.0),.16,.16,w0,damp=.7,up=(0,1,0))
    s.beam((x0-.1,y0-1.28,z+.02),(-x0+.1,y0-1.28,z+.02),.16,.18,w0,segs=3,damp=.6); a=x0+.15 if door<0 else -x0-1.45; s.full and s.beam((a+1.5 if door<0 else x0-.1,y0-1.28,z+.95),(-x0+.1 if door<0 else a-.1,y0-1.28,z+.95),.09,.10,w0,segs=3)
    for i in range(5+int((z-1)/.2)): s.beam((a,y0-1.42-.24*i,z-.12-.20*i),(a+1.3,y0-1.42-.24*i,z-.12-.20*i),.27,.055,s.board,up=(0,0,1),segs=1,damp=.7,moss=.2*s.mo)
def body(s,W,D,z,H1,H2,storeys,jet,rise,sag,o,front=True,back=True,rback=0,spike=True):
    """one box of a house with its roof, standing where s.at put it. Front faces -y"""
    x0,y0=-W/2,-D/2; q=s.p.random(4); xd=(.55+q[0]*(W*.42-.55)); xd=xd if q[1]<.5 else W-xd-1.05; dr=(xd,xd+1.0+.12*q[2],.0,1.88+.1*q[2],'open' if q[3]<.16*(o['lit']>.3) else 'door'); lit,shut=o['lit'],o['shut']; F1,F2=o['wall1'],o['wall2']; fr=o['frame']
    sidesq=(((x0,y0,z),(1,0,0),(0,-1,0),W,front),((-x0,-y0,z),(-1,0,0),(0,1,0),W,back),((x0,-y0,z),(0,-1,0),(-1,0,0),D,True),((-x0,y0,z),(0,1,0),(1,0,0),D,True))
    for i,(a,b,c,L,on) in enumerate(sidesq):
        h=openings(s,L,H1,.85 if i==0 else .5,min(1,lit*(1.5 if i==0 else .8)),shut,dr if i==0 and o['door'] else None); h=([dr] if i==0 and o['door'] else [])+h
        if o.get('own'): h=o['own'][i]
        if on: wall(s,a,b,c,L,H1,h,F1,fr)
        else: s.p.random((40,5)); [s.p.random(6 if k[4] not in('door','open') else 2) for k in h]
    z2=z+H1; hw,hd=W/2,D/2
    for st in range(int(storeys)-1):
        hd+=jet; hw+=jet*.6; k=split(2*hw,.72 if s.full else 5)
        if jet>.12:
            for y,e in((-hd,-1),(hd,1)):
                for x in k: s.t!='far' and s.beam((-hw+x,y-e*.75,z2+.09),(-hw+x,y+e*.10,z2+.09),.15,.18,s.wood,segs=1,up=(0,0,1))
                if s.full:
                    for x in(-hw+.12,0,hw-.12): s.beam((x,y-e*(jet+.03),z2-.62),(x,y-e*.05,z2+.02),.12,.14,s.wood,segs=2,up=(1,0,0))
        s.sheet(s.board,lambda q,v:V3((-hw+2*hw*q,-hd+2*hd*v,z2+.03)),1,1,2.,flip=True); jet>.12 and s.sheet(s.board,lambda q,v:V3((-hw+2*hw*q,-hd-.04+(2*hd+.08)*v,z2+.190)),1,1,2.,uvs=(.31,.67)); z2+=.18; w2,d2=2*hw,2*hd      # and the floor on top of the joists, or you see in between their ends
        for i,(a,b,c,L,on) in enumerate((((-hw,-hd,z2),(1,0,0),(0,-1,0),w2,front),((hw,hd,z2),(-1,0,0),(0,1,0),w2,back),((-hw,hd,z2),(0,-1,0),(-1,0,0),d2,True),((hw,-hd,z2),(0,1,0),(1,0,0),d2,True))):
            h=openings(s,L,H2,.9 if i==0 else .55,lit*(1.2 if i==0 else .7),shut,lo=.70)
            if on: wall(s,a,b,c,L,H2,h,F2,fr)
            else: s.p.random((40,5)); [s.p.random(6) for k in h]
        z2+=H2
    ov=.30+.35*q[2]; e=.30+.3*q[0]; surf=roof(s,0,-hd-e,hd+(e if back else rback),hw,z2,rise,sag,over=ov,spike=spike); gf=o['gab'] if o['gab']=='boards' else F2 if F2 in WALLS else F1 if F1 in WALLS else 'daub'
    for y,k,on in((-hd,-1,True),(hd,1,back)): on and gable(s,0,y,k,hw,z2,rise,'lit' if q[3]>.8 else 'dark',gf)
    if o.get('own'): dr=o['own'][0][0]
    return dict(hw=hw,hd=hd,z2=z2,surf=surf,door=x0+(dr[0]+dr[1])/2,top=z2+rise)
def build(s,W=5.0,D=7.2,style='forest',kind='townhouse',H1=2.35,H2=2.05,jet=.30,rise=4.1,sag=.16,lit=.3,storeys=2,cover='shingle',wood='timber/weathered',frame='square',wall1='daub',wall2='daub',gab='boards',wing=0,shed=0,dormer=0,porch=0,chim='side',moss=.45,bald=0,patch=0,shut=.15,tone=0,lean=0,leany=0,twist=0,sink=.05,bulge=.03,shore=0,room=''):
    """room: the id of a room (room.py). The house is then built round it: same width and depth, same door and windows, the chimney over the same hearth, so you can walk in"""
    G=None
    if room: G=json.load(open(ROOT+f'things/{room}/asset.json'))['room']; W,D,H1=G['W']+.24,G['D']+.24,max(H1 if storeys<2 else 0,G['H']+.30); style='forest'; wing=shed=shore=0; lean=leany=twist=sink=0; bulge=.008
    s.cover,s.wood,s.mo,s.bald,s.patch,s.tone=cover,wood,moss,bald,patch,tone; s.board='timber/brown' if wood!='timber/silver' else 'timber/silver'; fen=style=='fen'; q=s.p.random(12); z=.30 if G else (.95+.5*q[0]) if fen else .30+.4*q[0]; o=dict(lit=lit,shut=shut,wall1=wall1,wall2=wall2,frame=frame,gab=gab,door=True); sd=1 if q[1]<.5 else -1
    if G:
        d=G['door']; e=.03; own=[[(W/2+d['p'][0]-d['w']/2,W/2+d['p'][0]+d['w']/2,.0,d['h']+e,'way')],[],[],[]]      # e: the room's floor lies this far above the footing
        for v in G['windows']: x,_,zz=v['p']; i,l={'back':(1,W/2-x),'left':(2,D/2+zz),'right':(3,D/2-zz)}[v['wall']]; own[i].append((l-v['w']/2,l+v['w']/2,v['p'][1]+e,v['p'][1]+v['h']+e,'gap'))
        o['own']=own; s.home=dict(room=room,floor=round(z+e,3))
    if fen: piles(s,W,D,z,-1 if q[2]<.5 else 1)
    else: foot(s,W,D,z)
    b=body(s,W,D,z,H1,H2,storeys,jet,rise,sag,o); xd=b['door']
    if not fen: s.block((xd,-D/2-.36,.02+z*.18),1.35,.60,.30+z*.3,rough=.02,moss=.3*moss,damp=.7); s.block((xd,-D/2-.16,z*.55),1.2,.36,z*.5+.1,rough=.02,moss=.2*moss,damp=.6)
    if wing:
        Ww=W*(.72+.2*q[3]); Lw=2.6+2.2*q[4]; yw=(q[5]-.5)*(D-Ww)*.9; r2=min(rise*.93,rise*Ww/W*1.05); D2=Lw+.8
        with s.at((sd*(W/2+Lw/2-.4),yw,0),90*sd): foot(s,Ww,D2,z) if not fen else [s.beam((x,y,-1.),(x,y,z+.05),.22,.22,s.wood,damp=1) for x in(-Ww/2,Ww/2) for y in(-D2/2,0)]; body(s,Ww,D2,z,H1,H2,storeys,jet*.5,r2,sag*.6,dict(o,door=False),back=False,rback=W*.5,spike=False)
    if shed:      # a lean-to that somebody added
        e=-sd; ws=1.5+.9*q[6]; Ls=min(D-.6,2.6+q[7]*4); yc=(q[8]-.5)*(D-Ls)*.9; z0=z-.05 if fen else .12; hs=1.45+.3*q[9]; r3=max(.35,min(z+H1-.12-(z0+hs),ws*.75)); xs=e*(W/2+ws); wl='boards' if q[10]<.7 or fen else wall1 if wall1 in WALLS or wall1 in STONE else 'boards'; m=STONE.get(wl) or WALLS.get(wl) or s.board
        ey=dict(a=yc-Ls/2,b=yc+Ls/2); hd2=openings(s,Ls,hs,.35,.1,.3,lo=.55); wall(s,(xs,ey['b'] if e<0 else ey['a'],z0),(0,-e*-1 if e>0 else -1,0),(e,0,0),Ls,hs,hd2,wl,'few')
        for y,k in((ey['a'],-1),(ey['b'],1)):
            n=int(ws/.2) if s.full else 1
            for i in range(n):
                a,c=ws*i/n,ws*(i+1)/n; ha,hc=[z0+hs+r3*(1-t/ws)-.05 for t in(a,c)]; xa,xc=e*(W/2+a),e*(W/2+c); V=[V3((xa,y,z0-.05)),V3((xc,y,z0-.05)),V3((xc,y,hc)),V3((xa,y,ha))]; fwd=(k<0)==(e>0); U=[(z0/2,a/2),(z0/2,c/2),(hc/2,c/2),(ha/2,a/2)]; s.add(m,V,[(0,1,2,3) if fwd else (3,2,1,0)],U if fwd else U[::-1],damp=.4)
            s.beam((xs,y,-.9),(xs,y,z0+hs),.16,.16,s.wood,up=(0,1,0),damp=.6)
        fen or s.block((e*(W/2+ws/2),yc,-.32),ws+.1,Ls+.1,.92,rough=.02,moss=.4*moss,damp=.8); roof(s,e*W/2,ey['a']-.2,ey['b']+.2,ws,z0+hs,r3,.05+sag*.4,over=.28,sides=(e,),spike=False,ridge=False,cover='shingle' if cover=='thatch' and q[11]<.6 else None)
    if dormer:
        for i in range(int(dormer)):
            dd=s.p.random(4); side=sd if (i%2==0)!=bool(wing) else -sd; yd=(dd[0]-.5)*D*.55 if dormer<2 else ((i-.5)*D*.42); A=b['surf'](side,.20+.12*dd[1],yd); w=1.0+.35*dd[2]; h=.95+.2*dd[3]; bk=min(2.6,b['hw']*.62)
            with s.at((A.x,A.y,A.z-.05),90*side):
                wall(s,(-w/2,0,0),(1,0,0),(0,-1,0),w,h,[(w/2-.32,w/2+.32,.28,.28+.55,'lit' if dd[0]>.45 else 'dark')],'boards','few'); [s.sheet(s.board,lambda q_,v,e=e:V3((e*w/2,bk*q_,h*v)),2,1,1.8,flip=e<0) for e in(-1,1)]; roof(s,0,-.28,bk,w/2,h,.55+.25*dd[2],.02,over=.2,spike=False); gable(s,0,-.01,-1,w/2,h,.55+.25*dd[2],'dark','boards')
    if porch and not fen:
        with s.at((xd,-D/2-jet*(storeys>1),0),-90):
            for y in(-.85,.85): s.beam((1.15,y,-.6),(1.15,y,z+1.92),.15,.15,s.wood,damp=.5,up=(0,1,0)); s.full and s.beam((1.15,y,z+1.2),(.05,y,z+1.95),.09,.10,s.wood)
            roof(s,0,-1.1,1.1,1.15,z+1.92,min(.75,z+H1-.05-(z+1.92)+.35),.03,over=.25,sides=(1,),spike=False,ridge=False,cover='shingle' if cover=='thatch' else None)
    cq=s.p.random(3); hw,hd,z2=b['hw'],b['hd'],b['z2']; cm='stone/slates' if cq[2]<.6 else 'stone/mossy'; bs=-1.0
    if G:      # over the hearth that is really there
        h=G['hearth']; X,_,Z=h['p']; t=z2+rise; (chimney(s,X,hd+.28,bs,t+.35+.4*cq[2],1.15,.75,m=cm) if h['wall']=='back' else chimney(s,(1 if X>0 else -1)*(hw+.30),-Z,bs,z2+rise*(.95+.12*cq[2]),m=cm))
    elif chim=='side': e=-sd if wing else (1 if cq[0]<.5 else -1); chimney(s,e*(hw+.30),(cq[1]-.5)*D*.44,bs,z2+rise*(.95+.12*cq[2]),m=cm)
    elif chim=='ridge': chimney(s,(cq[0]-.5)*.5,(cq[1]-.5)*D*.5,z2+rise*.45,z2+rise+.75+.5*cq[2],.72,.72,m=cm)
    elif chim=='end': chimney(s,(cq[0]-.5)*hw*.5,hd+.28,bs,z2+rise+.35+.5*cq[2],1.25,.75,m=cm)
    else: s.p.random(1); s.smokes((0,(cq[1]-.5)*D*.4,z2+rise+.1))
    if shore:      # and props, where it has started to go
        e=1 if lean>0 else -1
        for i in range(2): y=(i-.5)*D*.5+(cq[0]-.5); s.beam((e*(W/2+1.5+(ws if shed and e==-sd else 0)),y,-.3),(e*(hw+.12),y,z+H1*(.95 if storeys<2 else 1.3)),.19,.17,s.wood,up=(0,1,0),damp=.4)
    off=s.off; tw=math.radians(twist); sx,sy=(q[3]-.5)*2,(q[4]-.5)*2; ax,ay=W/2,D/2; sm=lambda t:0 if t<0 else 1 if t>1 else t*t*(3-2*t); N=noise.noise
    def settle(p):
        h=max(0,p.z); k=sm(h/1.6); a=tw*h*.35; x,y=p.x*math.cos(a)-p.y*math.sin(a),p.x*math.sin(a)+p.y*math.cos(a)
        return V3((x+lean*h*(.6+.06*h)+bulge*N(V3((p.y*.28+off,h*.3,1)))*k,y+leany*h+bulge*N(V3((p.x*.3+off,h*.3,7)))*k,p.z-k*sink*(.5+.5*max(-1,min(1,(p.x/ax*sx+p.y/ay*sy)*.6)))+bulge*.7*k*N(V3((p.x*.25,p.y*.22,off)))))
    s.warp(settle)
