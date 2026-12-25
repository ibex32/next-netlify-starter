"""Walls of a timber house and what goes in them: windows, doors, gables, ironwork, boards."""
from forge.bench import *; from forge.bench.stone import surround
WALLS=dict(daub='plaster/rough',limewash='plaster/limewash',ochre='plaster/ochre',soot='plaster/soot'); STONE=dict(stone='stone/slates',mossstone='stone/mossy')
FRAMES=dict(few=(1.55,0,.30,0),square=(1.05,1,.25,0),close=(.56,0,.10,0),cross=(1.30,1,.78,.45),tall=(.95,0,.45,0))     # post spacing, middle rail, how often braced, how often crossed
TI='timber/weathered'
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
@part('wall-timber','timber framed or boarded wall','House wall','a house wall between posts: daub, limewash, boards or stone, with windows and doors in it',['wattle and daub', 'half-timber'],['wall', 'house'])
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
@part('reveal','inside edge of an opening','Reveal','the thickness of the wall round an opening',[],['wall', 'window'])
def reveal(s,P,x0,x1,z0,z1,d0,d1,m):
    for a,b in(((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0))): s.sheet(m,lambda q,v,a=a,b=b:P(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q,d1+(d0-d1)*v),1,1,2.,None,lambda q,v:.4)
@part('window','casement window','Window','a timber window with leaded panes, lit, dark, shuttered or open',['casement', 'shutter'],['window', 'house'])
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
@part('lead-strip','lead strip','Lead strip','one strip of lead between panes',['came'],['window'])
def lead(s,a,b,out,w=.010):
    d=(b-a).normalized(); x=out.cross(d).normalized()*w/2; o=out*.006; V=[a-x,a+o,a+x,b-x,b+o,b+x]; s.add('iron/forged',V,[(0,1,4,3),(1,2,5,4)],[(0,0),(.02,0),(.02,.3),(0,.3)]*2)
@part('door','plank door in a frame','Door','a plank door in its frame with iron straps and a ring',['doorway'],['door', 'house'])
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
@part('iron-strap','iron strap','Iron strap','a flat iron strap: a hinge, a band, a brace',['hinge', 'band'],['iron', 'door'])
def iron(s,a,b,out,w,t):
    d=(b-a).normalized(); x=out.cross(d).normalized()*w/2; o=out*t; L=(b-a).length; V=[a-x,a+x,a+x+o,a-x+o,b-x,b+x,b+x+o,b-x+o]; F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]; s.add('iron/forged',V,F,[(0,0),(w/.5,0),(w/.5,L/.5),(0,L/.5)]*6)
@part('iron-ring','iron ring','Iron ring','an iron ring to pull or tie to',['handle'],['iron', 'door'])
def ring(s,c,out,R,t=.007):
    x=V3((0,0,1)).cross(out).normalized(); y=V3((0,0,1)); k=14 if s.pc else 6; V=[];F=[];U=[]
    for i in range(k):
        a=2*math.pi*i/k; e=x*math.cos(a)+y*math.sin(a)
        for j in range(4): b=2*math.pi*j/4+.78; V.append(c-y*R+e*(R+t*math.cos(b))+out*t*math.sin(b))
    for i in range(k):
        for j in range(4): F.append((i*4+j,i*4+(j+1)%4,((i+1)%k)*4+(j+1)%4,((i+1)%k)*4+j)); U+=[(0,0),(.02,0),(.02,.05),(0,.05)]
    s.add('iron/forged',V,F,U)
@part('gable','gable end','Gable end','the end wall under a pitched roof, boarded or framed',['gable wall'],['wall', 'roof', 'house'])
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
@part('boards-battened','boarded leaf','Battened boards','upright boards held by battens: a gate, a shutter, a barn door, some gone',['shutter', 'gate', 'barn door'],['timber', 'door'])
def planks(s,A,B,H,out,m=TI,w=.16,gone=0,bat=2,th=.03,dy=0):
    """a boarded leaf from A to B along the foot, H high"""
    A,B,out=V3(A),V3(B),V3(out).normalized(); L=(B-A).length; d=(B-A)/L; n=max(1,round(L/(w*s.lod if s.full else .5))); up=V3((0,0,1)); q=s.p.random((n,3)) if n else []
    for i in range(n):
        if q[i,0]<gone: continue
        c=A+d*L*(i+.5)/n; short=.35*q[i,2] if q[i,1]<gone*1.4 else 0; s.beam(c+up*.01,c+up*(H-short*H+.02*q[i,2]),L/n-.008,th,m,up=out,ch=.003,segs=1,damp=.4)
    if s.t!='far':
        for k in range(bat): z=H*(k+.5)/bat; s.beam(A+out*(th*.5+.014)+up*z,B+out*(th*.5+.014)+up*(z+.02*(k%2)),.12,.028,m,up=out,ch=.003,segs=1)
BASE=lambda P,x,z,out:P.o+P.dx*x+V3((0,0,z)) if hasattr(P,'o') else P(x,z,0)      # the flat of the wall, without its bulges
@part('window-farm','stone-framed farm window','Farm window','a 19th to 20th century casement in a dressed stone surround with painted shutters',['shutters'],['window', 'farm'])
def farmwin(s,P,x0,x1,z0,z1,out,dx,mode,rm=0):
    out,dx=V3(out),V3(dx); surround(s,P,x0,x1,z0,z1,out); g=lambda x,z,d:P(x,z,1)*0+BASE(P,x,z,out)+out*d; w=x1-x0
    s.add('glass/dark',[g(x0,z0,-.24),g(x1,z0,-.24),g(x1,z1,-.24),g(x0,z1,-.24)],[(0,1,2,3)],[(5,0),(5+w,0),(5+w,1),(5,1)],rnd=.5)
    if s.t=='far': return
    F=lambda a,b,W=.05:s.beam(g(*a,-.2),g(*b,-.2),W,.05,'timber/silver',up=out,ch=0,segs=1); broken=mode=='blown'
    F((x0+.03,z0),(x0+.03,z1),.07);F((x1-.03,z0),(x1-.03,z1),.07);F((x0,z0+.03),(x1,z0+.03),.07);F((x0,z1-.03),(x1,z1-.03),.07); broken or (F(((x0+x1)/2,z0),((x0+x1)/2,z1)),F((x0,z0+(z1-z0)*.62),(x1,z0+(z1-z0)*.62),.035))
    H=z1-z0+.04
    if mode=='shut':
        for sg,x in((1,x0),(-1,x1)): planks(s,g(x+sg*.01,z0-.02,.03),g(x+sg*(w/2-.01),z0-.02,.03),H,out,m='timber/shutter',w=.13)
    else:
        q=s.p.random(4)
        for sg,x,k in((-1,x0,q[0]),(1,x1,q[1])):
            if k<(.45 if broken else .06): continue
            sw=.03+.25*(q[2] if sg>0 else q[3])*(1 if broken else .5); dz=-.12*(k<.6 and broken); planks(s,g(x+sg*.05,z0-.02+dz,.06),g(x+sg*(.05+w/2),z0-.02+dz*2.2,.06+sw),H,out,m='timber/shutter',w=.13,gone=.12*broken)
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
