"""Everything inside a house that people made, used and wore out. what= picks the kind; life() decides size, make and what has happened to it.
A piece says where things get put down (s.top) and hung (s.hook), so the set designer can use it. Wall pieces have their back at y=+0 and face -y."""
from forge.structure import *; from forge import soft
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=3:round(float(a+(b-a)*r.random()),q); WOOD=['timber/worn','timber/brown','timber/weathered','timber/walnut']; WEAVE={'cloth/hessian':'cloth/burlap','cloth/wool':'cloth/homespun','cloth/linen':'cloth/flax'}; DYE=['cloth/madder','cloth/woad','cloth/wool','cloth/hessian']
def life(r,what='table'):
    L=dict(what=what,wood=pick(r,WOOD),wonk=u(r,.2,1)); A=lambda **k:k
    L.update(dict(table=lambda:A(kind=pick(r,['trestle','plank','board']),W=u(r,1.1,2.4),D=u(r,.6,.9),H=u(r,.68,.76)),bench=lambda:A(W=u(r,.9,2.2),D=u(r,.24,.34),H=u(r,.40,.47),kind=pick(r,['slab','legs'])),chair=lambda:A(W=u(r,.42,.52),H=u(r,.84,1.12),kind=pick(r,['ladder','plank','arm'])),bed=lambda:A(W=u(r,.85,1.4),D=u(r,1.75,2.0),kind=pick(r,['low','box','posts']),dye=pick(r,DYE),made=int(r.random()<.45)),shelf=lambda:A(W=u(r,.6,1.7),n=1+int(r.random()*3),D=u(r,.16,.26)),
      rack=lambda:A(W=u(r,.8,1.5),H=u(r,1.4,1.95),n=3+int(r.random()*2),D=u(r,.28,.42),back=int(r.random()<.6)),cupboard=lambda:A(W=u(r,.7,1.2),H=u(r,.8,1.8),D=u(r,.36,.5),ajar=int(r.random()<.4)),cradle=lambda:A(dye=pick(r,DYE)),loom=lambda:A(W=u(r,1.1,1.6),H=u(r,1.7,1.95),done=u(r,.2,.7),dye=pick(r,DYE)),herbs=lambda:A(kind=pick(r,['oak-brown','sedge-dry','reedmace-dry','sedge']),n=1+int(r.random()*3)),pegs=lambda:A(W=u(r,.7,1.4),n=2+int(r.random()*3),dye=pick(r,DYE),dye2=pick(r,DYE)),
      mat=lambda:A(W=u(r,.8,1.7),D=u(r,.6,1.2),kind=pick(r,['rush','wool','hide'])),rushes=lambda:A(W=u(r,.8,1.8),n=60+int(r.random()*90)),firewood=lambda:A(W=u(r,.45,1.),H=u(r,.25,.6)),candle=lambda:A(H=u(r,.03,.15),kind=pick(r,['stub','dish','pair'])),jar=lambda:A(H=u(r,.14,.42),fat=u(r,.55,1.05),glaze=pick(r,['clay/earthen','clay/glazed']),lid=int(r.random()<.45)),jug=lambda:A(H=u(r,.16,.30),fat=u(r,.6,.9),glaze=pick(r,['clay/earthen','clay/glazed'])),cup=lambda:A(H=u(r,.07,.12),glaze=pick(r,['clay/earthen','clay/glazed','timber/worn'])),
      platter=lambda:A(size=u(r,.11,.20),deep=u(r,.015,.07),glaze=pick(r,['clay/earthen','clay/glazed','timber/worn'])),loaf=lambda:A(size=u(r,.10,.16),cut=int(r.random()<.5)),cheese=lambda:A(size=u(r,.08,.15),cut=int(r.random()<.6)),book=lambda:A(n=1+int(r.random()*3)),boots=lambda:A(size=u(r,.9,1.1),fallen=int(r.random()<.4)),besom=lambda:A(H=u(r,1.2,1.5)),irons=lambda:A(n=2+int(r.random()*2)),cauldron=lambda:A(size=u(r,.13,.24),chain=u(r,.3,.8)),sack=lambda:A(size=u(r,.32,.5),slump=u(r,.1,.6),open=int(r.random()<.4)),onions=lambda:A(n=7+int(r.random()*9)),
      cloth=lambda:A(W=u(r,.3,.7),D=u(r,.2,.45),dye=pick(r,DYE+['cloth/linen','cloth/linen']),kind=pick(r,['fold','drape','crumple'])),hams=lambda:A(n=1+int(r.random()*3)),spindle=lambda:A(dye=pick(r,DYE)),toy=lambda:A(kind=pick(r,['horse','blocks'])))[what]()); return L
def build(s,what='table',wood='timber/worn',wonk=.5,**o):
    for k,v in o.items(): o[k]=WEAVE.get(v,v) if isinstance(v,str) else v      # older names for cloth, new weaves
    s.fine=True; s.wood=wood; s.board=wood if wood!='timber/weathered' else 'timber/brown'; s.mo=0; s.bald=s.patch=0; s.cover='shingle'; globals()['_'+what](s,wonk,**o)
B=lambda s,a,b,w,h,m=None,up=(0,0,1),**k:s.beam(a,b,w,h,m or s.wood,up=up,**{**dict(segs=1,ch=.004,warp=.002),**k})
def leg(s,x,y,h,w=.055,lean=(0,0),m=None): B(s,(x+lean[0],y+lean[1],0),(x,y,h),w,w,m,up=(0,1,0),taper=1.)
def planks(s,x0,x1,y0,y1,z,t,n,m=None,rag=.012):
    n=max(1,int(n)); n=n if s.full else 1
    for i in range(n): w=(y1-y0)/n; e=s.r.random(2)*rag*(1 if s.full else 0); B(s,(x0-e[0],y0+w*(i+.5),z-t/2+s.j(.0015)*s.pc),(x1+e[1],y0+w*(i+.5),z-t/2+s.j(.0015)*s.pc),w-.004*s.full,t,m or s.board,ch=.004)
def lump(s,m,c,R,seed=0,k=(10,7),size=.4,amp=.12,fr=6,flat=None,rnd=None):
    """a soft or rough round thing"""
    nu,nv=k if s.pc else (7,5) if s.full else (6,4); c=V3(c); R=V3(R)
    def f(a,b): t=a*2*math.pi; p=(b-.5)*math.pi; d=V3((math.cos(t)*math.cos(p),math.sin(t)*math.cos(p),math.sin(p))); q=V3((d.x*R.x,d.y*R.y,d.z*R.z)); q=q*(1+amp*noise.noise(d*fr*.35+V3((seed,seed*2,s.off)))+ (amp*.3*noise.noise(d*fr+V3((seed,0,0))) if s.pc else 0)); q=c+q; q.z=max(q.z,flat) if flat is not None else q.z; return q
    s.sheet(m,f,nu,nv,size,span=(2*math.pi*max(R.x,R.y),math.pi*R.z),rnd=rnd)
def _table(s,wk,kind='trestle',W=1.6,D=.75,H=.72):
    t=.045; planks(s,-W/2,W/2,-D/2,D/2,H,t,round(D/.21)); q=s.p.random(4)
    if kind=='trestle':
        for e in(-1,1):
            x=e*(W/2-.24)
            for f in(-1,1): B(s,(x,f*D*.42,0),(x,f*D*.10,H-t),.06,.07,up=(1,0,0))
            B(s,(x,-D*.40,H-t-.035),(x,D*.40,H-t-.035),.07,.07); B(s,(x,-D*.30,.22),(x,D*.30,.22),.045,.06)
        B(s,(-W/2+.2,0,.25),(W/2-.2,0,.25),.05,.09)
    else:
        for e in(-1,1):
            for f in(-1,1): leg(s,e*(W/2-.09),f*(D/2-.08),H-t,.075,(e*.03*wk*q[0],f*.02))
            B(s,(e*(W/2-.09),-D/2+.08,H-t-.06),(e*(W/2-.09),D/2-.08,H-t-.06),.03,.11)
        for f in(-1,1): B(s,(-W/2+.09,f*(D/2-.08),H-t-.06),(W/2-.09,f*(D/2-.08),H-t-.06),.03,.11)
        kind=='board' and B(s,(-W/2+.09,0,.14),(W/2-.09,0,.14),.05,.06); kind=='board' and [B(s,(e*(W/2-.09),-D/2+.08,.14),(e*(W/2-.09),D/2-.08,.14),.045,.06) for e in(-1,1)]
    s.top(-W/2+.04,W/2-.04,-D/2+.04,D/2-.04,H,'table')
def _bench(s,wk,W=1.4,D=.3,H=.44,kind='slab'):
    planks(s,-W/2,W/2,-D/2,D/2,H,.045,1 if D<.3 else 2)
    if kind=='slab': [B(s,(e*(W/2-.2),0,0),(e*(W/2-.22),0,H-.045),D*.9,.045,up=(1,0,0)) for e in(-1,1)]; B(s,(-W/2+.2,0,H-.12),(W/2-.2,0,H-.12),.035,.09)
    else: [leg(s,e*(W/2-.16),f*(D/2-.06),H-.03,.05,(e*.07,f*.05)) for e in(-1,1) for f in(-1,1)]
    s.top(-W/2+.05,W/2-.05,-D/2+.04,D/2-.04,H,'seat')
def _chair(s,wk,W=.46,H=.95,kind='ladder'):
    h=.43; d=.42
    for e in(-1,1): leg(s,e*W/2*.94,-d/2,h+(.23 if kind=='arm' else .02),.045); B(s,(e*W/2*.94,d/2,0),(e*W/2*.98,d/2+.08,H),.045,.045,up=(0,1,0),segs=2)
    for z in(.14,.30): [B(s,(e*W/2*.94,-d/2,z),(e*W/2*.94,d/2,z),.026,.030) for e in(-1,1)]; B(s,(-W/2,-d/2,z+.03),(W/2,-d/2,z+.03),.026,.03)
    if kind=='plank': planks(s,-W/2,W/2,-d/2-.02,d/2+.01,h+.02,.03,2)
    else:   # rush seat, sagging
        s.sheet('straw/loose',lambda a,b:(-W/2+W*a,-d/2+d*b,h-.030*math.sin(math.pi*a)*math.sin(math.pi*b)),6,6,.5); s.sheet('straw/loose',lambda a,b:(-W/2+W*a,-d/2+d*b,h-.03-.02*math.sin(math.pi*a)),3,3,.5,flip=True); [B(s,(-W/2,y,h-.012),(W/2,y,h-.012),.035,.035,'straw/loose') for y in(-d/2,d/2)]
    n=1 if kind=='plank' else 3
    for i in range(n): z=h+.16+(H-h-.24)*(i+.5)/n; y=d/2+.08*(z/H); B(s,(-W/2,y,z),(W/2,y,z),(H-h-.22)/n*(.95 if n==1 else .5),.018,up=(0,-1,.1))
    if kind=='arm': [B(s,(e*W/2*.96,-d/2-.02,h+.24),(e*W/2*.98,d/2+.06,h+.27),.05,.03) for e in(-1,1)]
    s.top(-W/2+.06,W/2-.06,-d/2+.04,d/2-.06,h,'seat')
def _bed(s,wk,W=1.1,D=1.9,kind='low',dye='cloth/madder',made=1):
    h=.36; q=s.p.random(6)      # head at +y
    for f,hh in((-1,.52),(1,.80)):
        y=f*D/2; [B(s,(e*W/2,y,0),(e*W/2,y,hh if kind!='posts' else (1.75 if f>0 else 1.35)),.075,.075,up=(0,1,0)) for e in(-1,1)]
        n=2 if f<0 else 3; [B(s,(-W/2,y,h-.10+(hh-h+.05)*(i+.5)/n),(W/2,y,h-.10+(hh-h+.05)*(i+.5)/n),(hh-h+.05)/n-.006,.028,s.board,up=(0,f,0)) for i in range(n)]
    for e in(-1,1): B(s,(e*W/2,-D/2,h-.06),(e*W/2,D/2,h-.06),.24 if kind=='box' else .16,.03,s.board,up=(e,0,0))
    if kind=='posts': [B(s,(-W/2,f*D/2,1.72 if f>0 else 1.32),(W/2,f*D/2,1.72 if f>0 else 1.32),.05,.05) for f in(-1,1)]
    k=(12,18) if s.pc else (6,8); N=lambda x,y,f=3.:noise.noise(V3((x*f+s.off,y*f,s.off)))
    edge=lambda a,b:min(1,min(a,1-a,b*1.6,(1-b)*1.6)/.07)**.5 if 0<a<1 and 0<b<1 else 0
    mz=lambda a,b:h-.05+.17*edge(a,b)+.035*N(a*W,b*D)*edge(a,b)-.04*math.exp(-((a-.5)**2/.05+(b-.6)**2/.08)); w,d=W-.05,D-.08
    s.sheet('cloth/flax',lambda a,b:(-w/2+w*a,-d/2+d*b,mz(a,b)),k[0],k[1],.9); s.full and [s.sheet('straw/loose',lambda a,b,e=e:(e*(w/2-.02*b),-d/2+.05+(d-.4)*a,h-.10+.10*b+.02*N(a*4,b)),6,2,.8,flip=e<0) for e in(-1,1)]
    # the blanket falls on the mattress that is there. Thrown back, it lands in the heap somebody left
    P=[(-w/2+w*i/12,-d/2+d*j/20,mz(i/12,j/20)) for j in range(21) for i in range(13)]; mat=(P,[(j*13+i,j*13+i+1,(j+1)*13+i+1,(j+1)*13+i) for j in range(20) for i in range(12)]); hh=.24 if kind=='box' else .16
    T=[mat]+[soft.box(e*W/2-.015,e*W/2+.015,-D/2,D/2,h-.06-hh/2,h-.06+hh/2) for e in(-1,1)]+[soft.box(-W/2-.04,W/2+.04,f*D/2-.02,f*D/2+.02,0,.52 if f<0 else .80) for f in(-1,1)]+[soft.box(-3,3,-3,3,-.4,0)]
    bw,bl=W+.34,d*(.74 if made else .72); ln=1. if made else .60; y0=-d/2+.03; sd=int(W*1000+D*100)%997
    K=soft.sheet(bw,bl,lambda u,v:(-bw/2+bw*u,y0+bl*ln*v,h+.20+(0 if made else .09+.09*math.sin(v*17+u*2.2+q[0]*6)*v+.05*math.sin(u*9+q[1]*6)*v)),T,step=.032,seed=sd,frames=48,mass=.12,bend=.6,stiff=12); s.cloth(dye,K,size=.8)
    n=1+(W>1.15)
    for i in range(n):
        x=0 if n==1 else (i-.5)*W*.48; pw=min(.56,(W-.16)/n); K=soft.pillow(pw,.34,.9,[([(a-x,b-(d/2-.24),c) for a,b,c in P],mat[1])],seed=i+3,z=float(mz(.5,.88))+.05); s.cloth('cloth/flax',K,(x,d/2-.24,0),.5,.4)
    s.top(-W/2+.12,W/2-.12,-D/2+.15,D*.05,h+.15,'bed')
def _shelf(s,wk,W=1.1,n=2,D=.2):
    for i in range(int(n)):
        z=i*.34; planks(s,-W/2,W/2,-D,0,z+.028,.028,1); s.top(-W/2+.03,W/2-.03,-D+.02,-.02,z+.028,'shelf')
        for e in(-1,1): x=e*(W/2-.14); B(s,(x,-.018,z-.20),(x,-.018,z),.045,.036,up=(1,0,0)); B(s,(x,-.03,z-.17),(x,-D+.03,z-.01),.035,.04,up=(1,0,0))
def _rack(s,wk,W=1.1,H=1.7,n=4,D=.34,back=1):
    n=int(n)
    for e in(-1,1): B(s,(e*(W/2-.018),-D/2,0),(e*(W/2-.018),-D/2,H),D,.034,s.board,up=(1,0,0))
    if back: m=max(1,int(W/.2)) if s.full else 1; [B(s,(-W/2+W*(i+.5)/m,-.012,.05),(-W/2+W*(i+.5)/m,-.012,H),W/m-.005,.018,s.board,up=(0,1,0)) for i in range(m)]
    for i in range(n): z=.12+(H-.18)*i/(n-1); planks(s,-W/2+.02,W/2-.02,-D,-.02,z,.028,2,rag=0); s.top(-W/2+.06,W/2-.06,-D+.03,-.05,z,'shelf' if i else 'low')
def _cupboard(s,wk,W=.9,H=1.3,D=.42,ajar=0):
    for e in(-1,1): B(s,(e*(W/2-.02),-D/2,.06),(e*(W/2-.02),-D/2,H-.03),D,.036,s.board,up=(1,0,0)); [B(s,(e*(W/2-.04),y,0),(e*(W/2-.04),y,.08),.07,.07,up=(0,1,0)) for y in(-D+.04,-.04)]
    B(s,(-W/2+.02,-.012,H/2),(W/2-.02,-.012,H/2),H-.08,.02,s.board,up=(0,1,0)); planks(s,-W/2-.03,W/2+.03,-D-.03,0,H,.036,2); planks(s,-W/2+.03,W/2-.03,-D+.03,-.02,.10,.03,1); planks(s,-W/2+.03,W/2-.03,-D+.03,-.02,H*.55,.025,1); q=s.p.random(2)
    for e in(-1,1):
        o=(.35+.9*q[0]) if ajar and e>0 else 0; w=W/2-.03; c,sn=math.cos(o),math.sin(o); X=e*(W/2-.02); P=lambda t:(X-e*t*c,-D-.012-t*sn); m=2 if s.full else 1; nn=(e*-sn*0-e*sn,-c,0)
        for i in range(m): a=P(w*(i+.5)/m); B(s,(*a,.12),(*a,H-.06),w/m-.005,.026,s.board,up=(e*sn,-c,0))
        if s.full:
            for z in(.24,H-.18): a,b=P(.02),P(w-.05); B(s,(a[0]+e*sn*.016,a[1]-c*.016,z),(b[0]+e*sn*.016,b[1]-c*.016,z),.035,.008,'iron/forged',up=(e*sn,-c,0),ch=0)
    s.top(-W/2+.04,W/2-.04,-D+.04,-.04,H,'high')
def _cradle(s,wk,dye='cloth/madder'):
    W,D=.44,.80
    for f in(-1,1): B(s,(0,f*D/2,.16),(0,f*D/2,.52 if f>0 else .44),W,.022,s.board,up=(0,f,0)); [B(s,(-.26+.13*i,f*(D/2-.06),.035+.05*abs(i-1.5)**1.6*.35),(-.26+.13*(i+1),f*(D/2-.06),.035+.05*abs(i-.5)**1.6*.35),.035,.06) for i in range(4)]; B(s,(0,f*(D/2-.06),.05),(0,f*(D/2-.06),.18),.2,.03,up=(0,1,0))
    for e in(-1,1): B(s,(e*(W/2+.01),-D/2,.29),(e*(W/2+.01),D/2,.29),.26,.02,s.board,up=(e,0,.15))
    lump(s,'cloth/flax',(0,0,.27),(W/2-.02,D/2-.03,.08),2); s.sheet(dye,lambda a,b:((a-.5)*(W+.02),-D/2+.05+D*.62*b,.345+.05*math.sin(math.pi*a)+.012*noise.noise(V3((a*5,b*5,s.off)))),10,10,.7)
def _loom(s,wk,W=1.3,H=1.8,done=.4,dye='cloth/woad'):
    for e in(-1,1): B(s,(e*W/2,-.32,0),(e*W/2,-.02,H),.075,.075,up=(1,0,0)); s.t!='far' and B(s,(e*W/2,-.02,0),(e*W/2,-.10,H*.8),.05,.05,up=(1,0,0))
    B(s,(-W/2-.10,-.03,H-.03),(W/2+.10,-.03,H-.03),.09,.09); B(s,(-W/2,-.24,.62),(W/2,-.24,.62),.045,.045); y=lambda z:-.32+.30*z/H-.05; zb=H-.1-(H-.75)*done
    s.sheet(dye,lambda a,b:(-W/2+.12+(W-.24)*a,y(H-.08-(H-.08-zb)*b),H-.08-(H-.08-zb)*b),8,6,.5,flip=True); s.sheet(dye,lambda a,b:(-W/2+.12+(W-.24)*a,y(H-.08-(H-.08-zb)*b)+.006,H-.08-(H-.08-zb)*b),4,4,.5)
    n=34 if s.pc else 12 if s.full else 5
    for i in range(n): x=-W/2+.13+(W-.26)*i/(n-1); B(s,(x,y(zb),zb),(x+s.j(.006),y(.28),.30),.004 if s.pc else .010,.004,'cloth/flax',up=(0,1,0),ch=0,ends=False)
    m=11 if s.full else 5
    for i in range(m): x=-W/2+.14+(W-.28)*i/(m-1); s.lathe('clay/earthen',[(.012,0),(.042,.012),(.048,.035),(.040,.06),(.012,.07)],(x,y(.28)+s.j(.01),.21+s.j(.012)),10)
def _herbs(s,wk,kind='oak-brown',n=2):
    for i in range(int(n)):
        q=s.p.random(4); x=(i-(n-1)/2)*.17; L=.30+.16*q[0]; B(s,(x,0,0),(x,0,-.09),.006,.006,'rope/hemp',up=(0,1,0),ch=0); m=16 if s.pc else 7 if s.full else 4
        for k in range(m): a=2*math.pi*(k+q[1])/m; sp=.12+.22*s.r.random(); s.spray('leaf/'+kind,(x,0,-.07),(math.cos(a)*sp,math.sin(a)*sp,-1),(math.cos(a),math.sin(a),.2),L*(.7+.4*s.r.random()),k%4,.55,.0,.2,2,sky=.8)
        s.lathe('rope/hemp',[(.016,-.10),(.022,-.09),(.022,-.075),(.014,-.065)],(x,0,0),8)
def _pegs(s,wk,W=1.,n=3,dye='cloth/homespun',dye2='cloth/madder'):
    B(s,(-W/2,-.014,0),(W/2,-.014,0),.085,.028,up=(0,-1,0)); n=int(n); D=[dye,dye2,'cloth/burlap']; q=s.p.random((5,5))
    for i in range(n):
        x=-W/2+W*(i+.5)/n; B(s,(x,-.02,0),(x,-.11,.03),.022,.022,up=(0,0,1),ch=.004); s.hook((x,-.09,-.01))
        if q[i,0]<.72:   # a cloak on it
            L=.75+.55*q[i,1]; cw=.62+.38*q[i,2]; ph=q[i,3]*9
            K=soft.sheet(cw,L,lambda u,v:((u-.5)*cw*(.34+.22*v),-.075-.035*math.sin(u*19+ph)*(.4+.6*v)-.05*(1-(2*u-1)**2),.035-abs(u-.5)*.10-L*v*.98),[soft.box(-2,2,0,1,-3,1),soft.box(-.012,.012,-.11,0,-.01,.022)],step=.030,seed=int(cw*1000)+i,frames=45,mass=.12,bend=.5,pins=lambda u,v:1 if v<.05 and abs(u-.5)<.10 else 0); s.cloth(D[i%3],K,(x,0,0),.8)
def _mat(s,wk,W=1.2,D=.8,kind='rush'):
    m=dict(rush='straw/loose',wool='cloth/madder',hide='cloth/fleece')[kind]; N=lambda x,y:noise.noise(V3((x*3+s.off,y*3,1)))
    if kind=='hide':
        k=(28,8) if s.pc else (14,4) if s.full else (10,2); f=lambda a,b:(lambda t,r:(math.cos(t)*r*W/2*(1+.22*math.cos(4*t+.8)+.08*math.sin(7*t+s.off)),math.sin(t)*r*D/2*(1+.22*math.cos(4*t+.8)),.012+.010*N(t,r)*(r<.97)+(.012 if r<.9 else 0)))(a*2*math.pi,1-b); 
        V=[V3(f(i/k[0],j/k[1])) for j in range(k[1]+1) for i in range(k[0]+1)]; w=k[0]+1; F=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(k[1]) for i in range(k[0])]; s.add(m,V,F,[(V[q].x/.6+s.off,V[q].y/.6) for g in F for q in g]); return
    s.sheet(m,lambda a,b:(-W/2+W*a+.03*N(b*D,2)*(1 if a in(0,1) else 0),-D/2+D*b,.010+.007*N(a*W,b*D)+(.02*max(0,(a-.9)/.1)**2*max(0,(b-.85)/.15) if s.full else 0)),12 if s.pc else 5,8 if s.pc else 4,.7 if kind!='wool' else .8)
    if s.pc: [B(s,(e*W/2,-D/2+D*i/18,.006),(e*(W/2+.05+.02*s.r.random()),-D/2+D*i/18+s.j(.02),.004),.008,.004,m,ch=0,ends=False) for e in(-1,1) for i in range(19)]
def _rushes(s,wk,W=1.3,n=100):
    n=int(n) if s.pc else int(n)//3 if s.full else 0
    if s.t in('far','hit'): s.sheet('straw/loose',lambda a,b:(W*.56*b*math.cos(a*6.2832),W*.41*b*math.sin(a*6.2832),.003),10,1,1.,span=(W*3,W*.5)); return
    for i in range(n): r=W/2*math.sqrt(s.r.random()); a=s.r.random()*6.28; t=s.r.random()*3.14; L=.08+.22*s.r.random(); x,y=r*math.cos(a),r*math.sin(a)*.7; dx,dy=math.cos(t)*L/2,math.sin(t)*L/2; B(s,(x-dx,y-dy,.003+.004*s.r.random()),(x+dx,y+dy,.003+.010*s.r.random()),.0045 if s.pc else .009,.003,'straw/loose',ch=0,ends=False)
def _firewood(s,wk,W=.7,H=.4):
    from forge.bench.growth import log; k=9 if s.pc else 5; z=0; row=0
    while z<H:
        x=-W/2+.05*(row%2)+row*.012
        while x<W/2-row*.02: q=s.p.random(4); R=.030+.032*q[0]; log(s,(x+R,-.19+.05*q[1],z+R),(x+R+.02*(q[2]-.5),.19+.05*q[1],z+R),R,s.r.random()*3,k); x+=R*2.05
        z+=.085; row+=1
def candle_(s,x,y,z,H,R=.014):
    s.lathe('wax/tallow',[(0,z),(R*1.25,z),(R*1.05,z+.006),(R,z+H*.4),(R*1.04,z+H-.004),(R*.8,z+H),(R*.35,z+H-.003),(0,z+H-.003)],(x,y,0),14,.3); q=s.p.random(4)
    if s.pc: [s.lathe('wax/tallow',[(0,z+H-.035-.05*q[i]*min(1,H/.1)),(.0035,z+H-.030-.05*q[i]*min(1,H/.1)),(.0026,z+H-.008),(0,z+H-.002)],(x+math.cos(i*2.1+q[3]*6)*R,y+math.sin(i*2.1+q[3]*6)*R,0),6,.3) for i in range(3) if H>.045]
    B(s,(x,y,z+H-.004),(x+.002,y,z+H+.009),.002,.002,'timber/charred',up=(0,1,0),ch=0); s.flame((x+.002,y,z+H+.012),.032)
def _candle(s,wk,H=.08,kind='dish'):
    if kind=='dish': s.lathe('iron/forged',[(0,0),(.045,0),(.058,.012),(.054,.013),(.042,.004),(0,.004)],(0,0,0),18); s.lathe('iron/forged',[(.017,.003),(.018,.022),(.0155,.022),(.0155,.004)],(0,0,0),10); candle_(s,0,0,.005,H)
    elif kind=='pair': lump(s,'wax/tallow',(0,0,.002),(.05,.04,.006),1,flat=0); candle_(s,-.018,0,.002,H); candle_(s,.022,.008,.002,H*.55,.012)
    else: lump(s,'wax/tallow',(0,0,.001),(.032,.028,.006),1,flat=0); candle_(s,0,0,.002,H,.017)
def pot(H,f,neck,lip): R=H*f/2; return [(0,0),(R*.62,0),(R*.86,H*.18),(R,H*.42),(R*.93,H*.64),(R*.70,H*.82),(R*neck,H*.90),(R*neck*1.02,H*.95),(R*lip,H),(R*lip*.93,H*1.0),(R*neck*.90,H*.93),(R*.62,H*.80),(R*.55,H*.55)]
def _jar(s,wk,H=.26,fat=.8,glaze='clay/earthen',lid=0):
    P=pot(H,fat,.60,.72); s.lathe(glaze,P,(0,0,0),26,.5,wob=.012); R=H*fat/2
    if lid: s.lathe('timber/worn',[(0,H+.001),(R*.80,H+.001),(R*.82,H+.016),(R*.2,H+.018),(R*.16,H+.034),(0,H+.036)],(0,0,0),18,.5)
    else: s.lathe('timber/charred',[(R*.58,H*.72),(0,H*.72)],(0,0,0),12)
def handle(s,m,R,z0,z1,out,w=.012):
    k=14 if s.pc else 6; s.tube(m,[(R(z0+(z1-z0)*i/k)+out*math.sin(math.pi*i/k)**.8-(.006 if i in(0,k) else 0),0,z0+(z1-z0)*i/k) for i in range(k+1)],w*2.0,w*.95)
def _jug(s,wk,H=.24,fat=.7,glaze='clay/glazed'):
    P=pot(H,fat,.55,.62); s.lathe(glaze,P,(0,0,0),24,.5,wob=.01); R=H*fat/2; handle(s,glaze,lambda z:R*.55+(H*.93-z)*.35,H*.45,H*.93,R*.55); s.lathe('timber/charred',[(R*.5,H*.74),(0,H*.74)],(0,0,0),10)
def _cup(s,wk,H=.09,glaze='clay/glazed'): R=H*.42; s.lathe(glaze,[(0,0),(R*.8,0),(R*.94,H*.3),(R*.96,H*.7),(R*1.04,H),(R*.95,H),(R*.84,H*.6),(R*.7,H*.35),(0,H*.35)],(0,0,0),18,.4,wob=.012); handle(s,glaze,lambda z:R*.92,H*.22,H*.82,R*.62,.008)
def _platter(s,wk,size=.15,deep=.03,glaze='timber/worn'): R=size; s.lathe(glaze,[(0,0),(R*.5,0),(R*.62,deep*.3),(R*.94,deep+.006),(R,deep+.012),(R*.97,deep+.016),(R*.88,deep+.004),(R*.55,.010),(0,.008)],(0,0,0),28,.5,wob=.008); s.top(-R*.5,R*.5,-R*.5,R*.5,.010,'plate')
def _loaf(s,wk,size=.13,cut=0):
    N=lambda p:noise.noise(p*9+V3((s.off,0,0)))
    def f(a,b): t=a*6.283; p=b*1.5708; r=math.cos(p); d=V3((math.cos(t)*r,math.sin(t)*r,math.sin(p))); cr=max(0,1-abs(d.x)/.10)*.10*(d.z>.35)+max(0,1-abs(d.y)/.10)*.10*(d.z>.35); q=V3((d.x*size,d.y*size,d.z*size*.62))*(1+.07*N(d)-cr); 
    f=lambda a,b:(lambda d:(V3((d.x*size,d.y*size,.002+d.z*size*.62))*(1+.06*N(d)-(.09 if s.full else 0)*max(0,1-min(abs(d.x),abs(d.y))/.09)*(d.z>.3))) if not cut or d.x<.42 else V3((.42*size,d.y*size*(1+.06*N(d)),.002+d.z*size*.60)))(V3((math.cos(a*6.283)*math.cos(b*1.5708),math.sin(a*6.283)*math.cos(b*1.5708),math.sin(b*1.5708))))
    s.sheet('food/crust',f,30 if s.pc else 12 if s.full else 8,12 if s.pc else 5 if s.full else 3,.35,span=(size*6.28,size*1.6)); 
    if cut:
        k=12 if s.pc else 6; h=.9*size; s.sheet('cloth/flax',lambda a,b:(.425*size,(a-.5)*2*h*math.cos(b*1.45),.004+math.sin(b*1.45)*size*.53),k,5,.3); q=s.p.random(3)
        for i in range(2): x=size*(.75+.35*i); s.lathe('food/crust',[(size*.62,0),(size*.66,.006),(size*.62,.012)],(x,(q[i]-.5)*.06,.001+.012*i),16,.35); s.lathe('cloth/flax',[(size*.62,.012),(0,.012)],(x,(q[i]-.5)*.06,.001+.012*i),16,.3)
def _cheese(s,wk,size=.12,cut=1):
    H=size*.7; A=2*math.pi*(.78 if cut else 1); k=26 if s.pc else 12 if s.full else 8; P=[(0,0),(size*.95,0),(size,H*.12),(size,H*.86),(size*.93,H),(0,H)]
    s.sheet('food/cheese',lambda a,b:(lambda r:(math.cos(a*A)*r[0],math.sin(a*A)*r[0],r[1]))(P[int(round(b*5))]),k,5,.4,span=(size*6,size*3))
    if cut: [s.sheet('wax/tallow',lambda a,b,t=t:(math.cos(t)*size*a,math.sin(t)*size*a,H*b),3,2,.3,flip=t==0) for t in(0,A)]
def _book(s,wk,n=1):
    z=0; q=s.p.random((3,4))
    for i in range(int(n)):
        w,d,h=.15+.05*q[i,0],.21+.06*q[i,1],.025+.035*q[i,2]
        with s.at((0,0,z),(q[i,3]-.5)*50*(i>0)): B(s,(-w/2,0,h/2),(w/2-.004,0,h/2),d-.012,h-.010,'cloth/flax',ch=0); c=['timber/walnut','cloth/madder','timber/charred'][i%3]; [B(s,(-w/2-.004,0,zz),(w/2,0,zz),d,.005,c,ch=.001) for zz in(.003,h-.003)]; B(s,(-w/2-.006,-d/2,h/2),(-w/2-.006,d/2,h/2),.008,h,c,ch=.002)
        z+=h+.001
def _boots(s,wk,size=1.,fallen=0):
    for i in(0,1):
        with s.at((.13*i-.065,.02*i,0),-8+22*i):
            H=.27*size; k=(14,12) if s.pc else (8,7) if s.full else (6,4)
            def f(a,b):
                t=a*6.283
                if b<.45: v=b/.45; r=.052-.004*v; y=-.11*(1-v)**1.4; ln=1+1.35*(1-v)**1.2; return V3((math.cos(t)*r*(1-.12*v),y*.55+math.sin(t)*r*ln,.012+.085*v))
                v=(b-.45)/.55; r=.046+.010*v+.004*math.sin(v*14+t*2); return V3((math.cos(t)*r,math.sin(t)*r*1.05+.012*math.sin(v*5),.10+(H-.10)*v))
            g=(lambda a,b:(lambda p:V3((p.z-.02,p.y,.055+p.x)))(f(a,b))) if fallen and i else f
            s.sheet('timber/walnut',g,*k,.4,span=(.36,.4)); s.sheet('timber/walnut',lambda a,b:V3(g(a,1-b*.35))*1.0+V3((0,0,-.001)),k[0],2,.4,flip=True); (fallen and i) or s.sheet('timber/walnut',lambda a,b:(math.cos(a*6.283)*.055*(1-b),-.06+math.sin(a*6.283)*.125*(1-b),.006),12,1,.3)
def _besom(s,wk,H=1.35):
    B(s,(0,0,.38),(.01,0,H),.026,.026,up=(0,1,0),segs=3,warp=.006); m=46 if s.pc else 16 if s.full else 6
    for i in range(m): a=2*math.pi*s.r.random(); r=.085*math.sqrt(s.r.random()); B(s,(math.cos(a)*.022,math.sin(a)*.022,.46),(math.cos(a)*r,math.sin(a)*r,.0+.05*s.r.random()),.006 if s.pc else .016,.006 if s.pc else .016,'bark/twig' if 0 else 'timber/brown',up=(0,1,0),ch=0,ends=False)
    [s.lathe('rope/hemp',[(.026,z),(.036,z+.01),(.026,z+.02)],(0,0,0),10) for z in(.36,.43)]
def _irons(s,wk,n=3):
    for i in range(int(n)):
        x=(i-(n-1)/2)*.09; q=s.p.random(2); L=.62+.15*q[0]; B(s,(x,0,0),(x+.01,.0,-L),.011,.011,'iron/forged',up=(0,1,0),ch=.002); B(s,(x,0,0),(x,-.03,.02),.010,.010,'iron/forged')
        if i%3==0: B(s,(x+.01,0,-L),(x+.01,-.045,-L+.01),.010,.010,'iron/forged')
        elif i%3==1: B(s,(x+.01,-.005,-L-.10),(x+.01,-.005,-L),.10,.006,'iron/forged',up=(0,1,0))
        else: s.lathe('iron/forged',[(0,-.035),(.04,-.02),(.05,.0),(.046,.0),(.035,-.016),(0,-.028)],(x+.01,-.03,-L),14)
def _cauldron(s,wk,size=.18,chain=.5):      # hangs from z=0
    z=-chain; n=int(chain/.045); 
    for i in range(n if s.full else 1):
        a=-chain*i/(n if s.full else 1); b=-chain*(i+1)/(n if s.full else 1); B(s,(0,0,a),(0,0,b-.008*s.full),.016 if i%2 else .006,.006 if i%2 else .016,'iron/forged',up=(0,1,0),ch=0)
    R=size; k=10 if s.pc else 6; P=[V3((math.cos(math.pi*i/k)*R*.96,0,z-R*.55+math.sin(math.pi*i/k)*R*.56)) for i in range(k+1)]; s.tube('iron/forged',P,.011,.011)
    b=z-R*.55; s.lathe('iron/forged',[(0,b-R*1.12),(R*.55,b-R*1.04),(R*.92,b-R*.72),(R,b-R*.38),(R*.90,b-R*.08),(R*.96,b),(R*1.02,b+.008),(R*.95,b+.010),(R*.84,b-R*.08),(R*.90,b-R*.35)],(0,0,0),26); s.lathe('mud/trench',[(R*.9,b-R*.24),(0,b-R*.22)],(0,0,0),14); [B(s,(math.cos(t)*R*.6,math.sin(t)*R*.6,b-R*1.0),(math.cos(t)*R*.72,math.sin(t)*R*.72,b-R*1.28),.022,.022,'iron/forged',up=(0,1,0)) for t in(.5,2.6,4.7)]
def _sack(s,wk,size=.4,slump=.3,open=0):
    R=size*.46; H=size*1.55; sd=int(size*1000)%97+int(slump*100); W='cloth/burlap'
    if open:
        K=soft.sack(R,H*.86,1,False,seed=sd,fill=.6,things=[soft.box(-2,2,-2,2,-.3,0),soft.lump(R*.93,H*.60)]); s.cloth(W,K,size=.55); P=soft.row(K,R,H*.86,.62); k=len(P); m=P.mean(0); s.sheet('straw/loose',lambda a,b:tuple(m+(P[int(round(a*k))%k]-m)*.985*(1-b)+np.array([0,0,.045*b])),k if s.pc else 9,3,.5); return
    K=soft.sack(R,H,.80,True,seed=sd,lean=slump*.12,fill=1-.55*slump); s.cloth(W,K,size=.55)
    if s.full:      # the cord goes round the neck wherever the neck has ended up
        P=soft.row(K,R,H,.80); m=P.mean(0); Q=[tuple(m+(p-m)*1.06) for p in P[::3]]; [s.stick(a,b,.011,.011,'rope/hemp',ch=.002,warp=0,segs=1,ends=False) for a,b in zip(Q,Q[1:]+Q[:1])]
def _onions(s,wk,n=11):
    L=.055*n*.62; B(s,(0,0,.05),(0,0,-L),.016,.016,'straw/loose',up=(0,1,0),segs=3); q=s.p.random((18,4))
    for i in range(int(n)): a=i*2.4; r=.036; R=.026+.012*q[i,0]; lump(s,'food/crust' if q[i,1]<.75 else 'food/cheese',(math.cos(a)*r,math.sin(a)*r,-L*(i+.5)/n),(R,R,R*.88),i,(9,6),.2,.05,rnd=.4+.5*q[i,2]); s.pc and B(s,(math.cos(a)*r,math.sin(a)*r,-L*(i+.5)/n+R*.8),(0,0,-L*(i+.5)/n+.05),.006,.006,'straw/loose',ch=0,ends=False)
def _cloth(s,wk,W=.45,D=.3,dye='cloth/flax',kind='fold'):
    N=lambda x,y,f=4:noise.noise(V3((x*f+s.off,y*f,s.off*2)))
    if kind=='fold':
        for i in range(3): z=.012+.020*i; k=.97-.03*i; s.sheet(dye,lambda a,b:(-W/2*k+W*k*a,-D/2*k+D*k*b,z+.008*N(a,b)+.004),6,5,.6); [s.sheet(dye,lambda a,b,e=e:((-W/2*k+W*k*a),e*(D/2*k+.006*math.sin(math.pi*b)),z-.012+.018*b),6,2,.6,flip=e>0) for e in(-1,1)]; [s.sheet(dye,lambda a,b,e=e:(e*W/2*k,(-D/2*k+D*k*a),z-.012+.018*b),4,1,.6,flip=e<0) for e in(-1,1)]
    elif kind=='drape':      # over an edge at y=0: half lies flat, half hangs
        L=D*1.9; K=soft.sheet(W,L,lambda u,v:(-W/2+W*u,L*(.44-v)+.02*math.sin(u*5),.012+.01*math.sin(u*9+v*5)),[soft.box(-2,2,0,2,-.03,0)],step=.022,seed=int(W*1000),frames=45,mass=.10,bend=.4,pins=lambda u,v:.6 if v<.06 else 0); s.cloth(dye,K,size=.6)
    else:
        q=s.p.random(3)*6; X,Y=W*1.15,D*1.5; K=soft.sheet(X,Y,lambda u,v:((u-.5)*X*.62,(v-.5)*Y*.62,.10+.055*math.sin(u*11+q[0]+v*3)+.05*math.sin(v*13+q[1]+u*4)),[soft.box(-2,2,-2,2,-.3,0)],step=.022,seed=int(W*1000),frames=40,mass=.08,bend=.35); s.cloth(dye,K,size=.6)
def _hams(s,wk,n=2):
    for i in range(int(n)):
        q=s.p.random(4); x=(i-(n-1)/2)*.24; L=.30+.12*q[0]; B(s,(x,0,0),(x,0,-.14),.007,.007,'rope/hemp',up=(0,1,0),ch=0); k=(14,12) if s.pc else (8,6)
        f=lambda a,b:(lambda t,r:(x+math.cos(t)*r*1.0,math.sin(t)*r*.72,-.12-L*b))(a*6.283,.020+.085*math.sin(math.pi*min(1,b*.96+.02)**1.9)*(1+.06*noise.noise(V3((a*4,b*4,i+s.off))))); s.sheet('clay/earthen' if i%2 else 'food/crust',f,*k,.4,span=(.5,L),rnd=.15)
def _spindle(s,wk,dye='cloth/homespun'): 
    with s.at((0,0,0)): B(s,(-.13,0,.03),(.13,.02,.018),.008,.008); s.lathe('clay/earthen',[(.004,-.0),(.02,.004),(.02,.014),(.004,.018)],(.09,.012,.012),12); lump(s,dye,(-.02,.004,.03),(.055,.026,.026),1,(12,7),.3); lump(s,'cloth/flax',(-.20,.06,.035),(.085,.07,.036),4,(12,8),.3,.4,8)
def _toy(s,wk,kind='horse'):
    if kind=='blocks':
        q=s.p.random((4,3)); [B(s,((i-1.5)*.055+.02*q[i,0],-.02,.018+.036*(i==3)),((i-1.5)*.055+.02*q[i,0],.016,.018+.036*(i==3)),.036,.036,ch=.003) for i in range(4)]; return
    B(s,(-.05,0,.075),(.05,0,.08),.034,.045,ch=.010); B(s,(.045,0,.085),(.075,0,.13),.024,.030,up=(0,1,0),ch=.006); B(s,(.070,0,.13),(.105,0,.118),.020,.024,ch=.005); [B(s,(e*.040,f*.011,.0),(e*.036,f*.010,.065),.011,.013,up=(0,1,0),ch=.002) for e in(-1,1) for f in(-1,1)]; B(s,(-.05,0,.085),(-.075,0,.05),.008,.008,'rope/hemp',up=(0,1,0),ch=0)
