"""What armies leave behind, December 1944. For Stand To, never for Aschehafen.
what=sherman | jeep | chute | canister | grave | marker | helmet | steelhelm | garand | kar | crate | tin | tubes | jerry | wicker | wire | enamel | board | tele | reel | stove | halfshelter | cover | sandbags | kbox | boots | letters | cards | basin | stretcher | plasma | can | pack | bough"""
from forge.structure import *
from forge.assets.ardennes import tube,turned,dressed,planks,nz,rubble,shelve,eased,fine,spl,soft,pipe,strap,loft
ROUND=44
OL,RU,CA,TI='iron/olive','iron/burnt','cloth/tilt','timber/brown'
def prism(s,pts,x0,x1,m,size=1.2,skip=(),caps=True):
    """an outline seen from the side (y,z), pulled across from x0 to x1"""
    n=len(pts); A=[V3((x0,*p)) for p in pts]; B=[V3((x1,*p)) for p in pts]; c=sum((V3((0,*p)) for p in pts),V3())/n; ar=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n)); run=0
    for i in range(n):
        j=(i+1)%n; L=(A[j]-A[i]).length
        if i not in skip:
            V=[A[i],A[j],B[j],B[i]]; f=(0,1,2,3) if ar>0 else (3,2,1,0); u=[(0,run/size),(0,(run+L)/size),((x1-x0)/size,(run+L)/size),((x1-x0)/size,run/size)]; s.add(m,V,[f],[u[k] for k in f],rnd=.5)
        run+=L
    if caps:
        for Q,fl in((A,ar>0),(B,ar<0)): f=tuple(range(n)); f=f[::-1] if fl else f; s.add(m,Q,[f],[(pts[k][0]/size,pts[k][1]/size) for k in f],rnd=.5)
def decal(s,c,X,Z,w,cell):
    """a cell of the painted sheet, laid just proud of something. cell: (column, row) from the top"""
    c,X,Z=V3(c),V3(X).normalized(),V3(Z).normalized(); h=w/2 if cell[1]<3 else w/2; u0,v1=cell[0]*.5,1-cell[1]*.25; e=.004
    s.add('paint/signs',[c-X*w/2-Z*h/2,c+X*w/2-Z*h/2,c+X*w/2+Z*h/2,c-X*w/2+Z*h/2],[(0,1,2,3)],[(u0+e,v1-.25+e),(u0+.5-e,v1-.25+e),(u0+.5-e,v1-e),(u0+e,v1-e)],rnd=.5)
def tyre(s,c,R,w,ax=(1,0,0),m='rubber/tyre',hub=OL,k=16):
    c,ax=V3(c),V3(ax).normalized(); M_=ax.to_track_quat('Z','Y').to_matrix(); k=36 if s.pc else (20 if s.lod<1.3 else 12) if s.full else 6; pr=[(R*.60,-w*.34),(R*.66,-w*.46),(R*.86,-w*.5),(R*.97,-w*.36),(R,0),(R*.97,w*.36),(R*.86,w*.5),(R*.66,w*.46),(R*.60,w*.34)]; hb=[(R*.61,-w*.30),(R*.5,-w*.12),(R*.22,-w*.10),(R*.20,-w*.26),(0,-w*.28)]
    if not s.pc: pr=[pr[0],pr[2],pr[4],pr[6],pr[8]]
    for P,mt,fl in((pr,m,0),(hb,hub,1),([(a,-z) for a,z in hb],hub,0)):
        for (r0,z0),(r1,z1) in zip(P,P[1:]):
            V=[];F=[];U=[]
            for i in range(k): a=2*math.pi*i/k; V+=[c+M_@V3((math.cos(a)*r0,math.sin(a)*r0,z0)),c+M_@V3((math.cos(a)*r1,math.sin(a)*r1,z1))]
            for i in range(k): j=(i+1)%k; f=(2*i,2*j,2*j+1,2*i+1); F.append(f[::-1] if fl else f); u=[(i*R*.4,z0),((i+1)*R*.4,z0),((i+1)*R*.4,z1+abs(r1-r0)),(i*R*.4,z1+abs(r1-r0))]; U+=u[::-1] if fl else u
            s.add(mt,V,F,U,rnd=.4)
def _sherman(s,**o):
    """burnt out: one track off, hatches open, gun drooping"""
    m='iron/olive' ; b=RU; X=.98
    prism(s,[(-2.55,.62),(-2.55,1.02),(-2.30,1.20),(-1.45,1.88),(1.75,1.88),(2.62,1.72),(2.78,1.15),(2.45,.62),(2.2,.48),(-2.2,.48)],-X*.70,X*.70,m); [prism(s,[(-1.98,1.12),(-1.52,1.50),(2.70,1.50),(2.80,1.12)],a,c,m) for a,c in((-1.31,-X*.70),(X*.70,1.31))]; [prism(s,[(-1.66,1.36),(-1.10,1.86),(1.75,1.86),(2.62,1.70),(2.70,1.36)],a,c,m) for a,c in((-1.31,-X*.70),(X*.70,1.31))]
    k=16 if s.pc else 9 if s.full else 4        # the round cast nose over the gearbox
    f=lambda u,v:V3((-.98+1.96*u,-2.42-.36*math.sin(v*math.pi*.92),.52+.72*(1-math.cos(v*math.pi*.92))/2+.0)); s.sheet(m,f,4,k,1.2,rnd=.5)
    for x in(-.45,.45): s.block((x,-1.72,1.77),.62,.42,.20,m=m,size=1.2,rough=.004,k=2); s.beam((x-.27,-1.40,1.92),(x+.27,-1.32,2.24 if x>0 else 1.93),.44,.05,m,up=(0,-1,.4) if x>0 else (0,0,1),ch=.01)
    turned(s,[(.16,0),(.15,.12),(.07,.17),(0,.17)],(.52,-1.90,1.52),m,10); tube(s,(.52,-1.98,1.62),(.55,-2.36,1.58),.018)      # bow gun
    # running gear
    for sg in(-1,1):
        x=sg*1.10
        for i,y in enumerate((-1.45,0.02,1.49)):
            soft(s,(x,y,.62),.30,.36,.42,b,.05,.0,.004,1.); s.beam((x+sg*.06,y-.36,.44),(x+sg*.06,y+.36,.44),.13,.12,b,ch=.02); tube(s,(x-.07,y+.12,.93),(x+.10,y+.12,.93),.075,b,8)
            for q in(-.37,.37): tyre(s,(x,y+q,.27),.255,.23,m=b,hub=b,k=14)
        tyre(s,(x,-2.18,.76),.33,.34,m=b,hub=b,k=16); tyre(s,(x,2.22,.60),.29,.24,m=b,hub=b,k=14)
        if s.full and s.lod<1.3:
            for i in range(13): a=2*math.pi*i/13; s.block((x+sg*.13,-2.18+math.cos(a)*.35,.76+math.sin(a)*.35),.04,.07,.07,m=b,size=1,rough=0,k=1,rot=0)
        path=[(-2.18,1.12),(-2.50,.94),(-2.55,.70),(-2.40,.45),(-1.95,.10),(-1.80,.02),(1.85,.02),(2.05,.14),(2.45,.40),(2.52,.62),(2.42,.82),(2.22,.92),(1.5,1.01),(.02,1.01),(-1.45,1.01)]
        if sg>0: path=[(-2.55,.70),(-2.40,.45),(-1.95,.10),(-1.80,.02),(1.85,.02),(2.05,.14),(2.45,.40),(2.52,.62),(2.42,.82),(2.22,.92),(1.7,1.00)]
        # links along the path
        def links(P,closed,flat=0):
            Q=[V3((x if not flat else x+.02*i,*p)) for i,p in enumerate(P)]; Q+=[Q[0]] if closed else []
            for a_,b_ in zip(Q,Q[1:]):
                L=(b_-a_).length; n=max(1,round(L/(.155*s.lod if s.full else .5)))
                for i in range(n): p,q=a_.lerp(b_,i/n),a_.lerp(b_,(i+.93)/n); s.beam(p,q,.42,.055,b,up=(b_-a_).cross(V3((1,0,0))),ch=0,segs=1,rnd=None) if 0 else s.beam(p,q,.42,.055,b,up=(b_-a_).cross(V3((1,0,0))),ch=0,segs=1)
        links(path,sg<0)
        if sg>0: links([(-2.0,.03),(-2.9,.03),(-3.5,.10),(-4.0,.04),(-4.9,.03)],0,1)      # the thrown track, laid out in front
    # turret, slewed
    with s.at((0,-.15,1.90),-34):
        def tur(u,v):      # cast: near upright cheeks, a rolled shoulder, a bustle behind and a flat face for the gun
            a=u*6.2832; c,sn=math.cos(a),math.sin(a); sh=min(1,v/.62); w=1.0-.07*sh-(.0 if v<.62 else (1-math.cos((v-.62)/.38*1.5708))*.93); z=.70*sh**.95 if v<.62 else .70+.10*math.sin((v-.62)/.38*1.5708); y=sn*(1.02 if sn<0 else 1.32-.10*sh); x=c*(.97-.14*max(0,-sn)**2-.10*max(0,sn)**3); k_=1+.012*nz(x*3,y*3,z*4); return V3((x*w*k_,y*w*k_-(.0 if v<.62 else 0),z+.02))
        n,q_=(44,18) if s.pc else (20,7) if s.full else (8,3); s.sheet(m,tur,n,q_,1.2,span=(6,1.6),rnd=.5)
        soft(s,(0,-.98,.36),.98,.36,.52,m,.10,.02,.006,1.2); g=lambda t:V3((0,-1.1-2.15*t,.36-.36*t)); tube(s,g(0),g(.16),.10,m,10,.085); tube(s,g(.16),g(1),.066,m,10,.055,ends=False); tube(s,g(.985),g(1.01),.060,'glass/dark',10,.03)
        turned(s,[(.36,.70),(.36,.80),(.30,.82),(.27,.82)],(-.38,.28,0),m,14); turned(s,[(.27,.815),(0,.80)],(-.38,.28,0),'glass/dark',12); [s.beam((-.38+q*.30,.28,.83),(-.38+q*.36,.28,1.14),.50,.035,m,up=(1,0,0),ch=.006) for q in(-1,1)]; s.beam((.40,.12,.77),(.40,.55,.86),.42,.04,m,ch=.006)
        turned(s,[(.05,.76),(.04,.9),(.055,.96),(0,1.0)],(.1,-.5,0),m,8); decal(s,(-.985,.30,.34),(0,-1,0),(.12,0,1),.80,(0,3))
    decal(s,(-1.318,.55,1.50),(0,-1,0),(0,0,1),.95,(0,3)); decal(s,(1.318,.55,1.50),(0,1,0),(0,0,1),.95,(0,3))
    soot(s,m,(((-.3,.1,2.8),1.3),((0,1.7,1.95),1.5),((.45,-1.7,1.9),.9),((.2,-2.2,1.2),1.0)),1.3)
    # stowage and holes
    if s.full:
        [tube(s,(x,1.9+i*.0,2.0),(x+.9,1.95,2.0),.13,CA,8,.12) for i,x in enumerate((-1.0,.05))]; s.block((.95,1.2,1.97),.5,.7,.22,m=TI,size=1,rough=.01,k=1); [s.block((-1.0+.18*i,2.72,1.42),.15,.13,.42,m=m,size=1,rough=.004,k=1) for i in range(3)]; tube(s,(-1.05,-.9,1.92),(-1.05,1.0,1.92),.03,TI,5); s.beam((-1.2,-.6,1.89),(-1.2,.7,1.89),.05,.05,TI)
        for y,z in((-.7,1.62),(.15,1.38)): turned(s,[(.085,0),(.05,.012),(0,.002)],(0,0,0),'glass/dark',8) if 0 else tube(s,(1.30,y,z),(1.326,y,z),.062,'glass/dark',8)
def soot(s,m,spots,k=.9,dirt=1.1):
    """burnt black round the hatches, muddy below"""
    G=s.g.get(m); 
    if G: G['D']=[min(1,max(0,.28+.5*nz(v[0]*1.1,v[1]*1.1,v[2]*1.4)+sum(k*max(0,1-(V3(v)-V3(c)).length/r) for c,r in spots)+max(0,dirt-v[2])*.35)) for v in G['V']]
def _jeep(s,**o):
    """a jeep that met a mine: front wheel gone, screen flat, bonnet up a little"""
    m=OL; W=.60
    prism(s,[(-.62,.44),(-.62,.92),(-.50,.96),(-.40,.92),(-.33,.62),(.15,.60),(.22,.72),(.42,.80),(1.30,.88),(1.38,.86),(1.38,.44)],-W-.02,-W+.02,m); prism(s,[(-.62,.44),(-.62,.92),(-.50,.96),(-.40,.92),(-.33,.62),(.15,.60),(.22,.72),(.42,.80),(1.30,.88),(1.38,.86),(1.38,.44)],W-.02,W+.02,m)
    s.beam((0,-.6,.47),(0,1.38,.47),2*W,.04,m,ch=0); s.beam((-W,1.37,.66),(W,1.37,.66),.04,.42,m,ch=0); s.beam((0,.72,.70),(0,1.36,.70),2*W-.05,.03,m,ch=0); s.beam((0,.72,.47),(0,.72,.71),2*W-.05,.03,m,up=(0,1,0),ch=0)
    prism(s,[(-1.52,.52),(-1.50,.90),(-.62,.97),(-.62,.52)],-.42,.42,m); s.beam((0,-1.50,.955),(0,-.63,1.09),.86,.025,m,ch=0); s.beam((-W,-.62,.72),(W,-.62,.72),.03,.42,m,ch=0)
    if s.full: [s.beam((-.27+.09*i,-1.535,.56),(-.27+.09*i,-1.52,.86),.035,.015,'glass/dark',up=(0,-1,0),ch=0) for i in range(7)]; [(tube(s,(x,-1.545,.80),(x,-1.49,.80),.088,OL,12),spun(s,[(0,.012),(.05,.009),(.078,.0)],'iron/tin',12,c=(0,0,0),n=2) if 0 else tube(s,(x,-1.552,.80),(x,-1.54,.80),.074,'iron/tin',12)) for x in(-.33,.33)]
    for sg in(-1,1): s.beam((sg*.60,-1.62,.74),(sg*.60,-1.30,.86),.34,.025,m,ch=0); s.beam((sg*.60,-1.30,.86),(sg*.60,-.72,.84),.34,.025,m,ch=0); s.beam((sg*.60,-.72,.84),(sg*.60,-.52,.52),.34,.025,m,ch=0)
    s.beam((-.72,-1.72,.50),(.72,-1.70,.52),.05,.14,m); [s.beam((x,-1.72,.50),(x,1.5,.50),.07,.10,m) for x in(-.3,.3)]
    tyre(s,(-.63,-1.13,.36),.36,.17); tyre(s,(-.63,.90,.36),.36,.17); tyre(s,(.63,.90,.36),.36,.17); tyre(s,(.10,1.50,.80),.36,.17,(0,1,0)); s.beam((-.6,-1.13,.36),(.66,-1.10,.33),.07,.07,RU); turned(s,[(.13,0),(.13,.05),(.05,.08),(0,.08)],(0,0,0),RU,10) if 0 else tube(s,(.60,-1.10,.33),(.69,-1.10,.33),.13,RU,10)
    for x in(-.30,.30): soft(s,(x,.02,.70),.45,.43,.11,CA,.04,.02,.006); soft(s,(x,.275,.92),.43,.085,.40,CA,.035,.02,.006,tip=-13)
    soft(s,(0,.98,.76),1.0,.36,.11,CA,.04,.02,.006)
    c=V3((-.30,-.30,.98)); k=30 if s.pc else 14 if s.full else 6; P=[c+V3((math.cos(a)*.20,math.sin(a)*.12,math.sin(a)*.16)) for a in[i*2*math.pi/k for i in range(k)]]; [s.beam(P[i],P[(i+1)%k],.025,.025,'glass/dark',ch=0,ends=False) for i in range(k)]; tube(s,c,(-.30,-.62,.80),.018,m,5); [s.beam(c,P[int(k*q)],.018,.012,m,ch=0) for q in(.0,.33,.66)]
    for a,b in(((-.58,-.60,1.02),(.58,-.60,1.02)),((-.58,-1.16,1.06),(.58,-1.16,1.06)),((-.58,-.60,1.02),(-.58,-1.16,1.06)),((.58,-.60,1.02),(.58,-1.16,1.06)),((0,-.60,1.02),(0,-1.16,1.06))): s.beam(a,b,.035,.03,m,ch=0)
    soot(s,m,(((.65,-1.2,.7),.9),),1.2,.8)
    soft(s,(-.45,1.50,.72),.345,.165,.46,m,.04,.006,.0,1.); decal(s,(0,-1.02,1.052),(1,0,0),(0,1,.155),.62,(0,3)); decal(s,(W+.025,.98,.66),(0,1,0),(0,0,1),.42,(0,3)); decal(s,(-W-.025,.98,.66),(0,-1,0),(0,0,1),.42,(0,3))
def _chute(s,R=3.4,lie=1,**o):
    """a supply parachute that has collapsed: lie=1 across the ground, 0 hung over a tree, to be stood at its foot"""
    n,k=(44,30) if s.pc else ((30,16) if s.lod<1.3 else (20,11)) if s.full else (12,6)
    if lie:
        def f(u,v):
            a=u*2*math.pi; r=R*v*(1+.20*nz(math.cos(a)*1.2+s.off,math.sin(a)*1.2,1))*(1-.10*abs(math.sin(a*6))*v); x,y=math.cos(a)*r*1.35,math.sin(a)*r*.72; h=1.05*max(0,nz(x*.55+s.off,y*.55,2)+.36)+.20*abs(nz(x*1.5,y*1.5+s.off,5)); g=abs(math.sin(a*12))*.07*v; return V3((x,y,.02+(h+g)*(1-v**5)+.02))
        s.sheet('cloth/chute',f,n*2,k,1.5,rnd=.55,span=(R*6,R))
        for i in range(10): a=i*.23-.9; s.beam(f((a/6.283)%1,1),(R*1.35+2.6+.1*i,(i-5)*.12,.05),.012,.012,'cloth/cord',ch=0,segs=1,ends=False)
    else:
        for w in(1,-1):
            def f(u,v,w=w):
                a=u*2*math.pi; hang=v**.8; r=.30+R*.52*math.sin(min(1,v*1.25)*1.57)*(1+.28*nz(math.cos(a)*1.6+s.off,math.sin(a)*1.6,v*2)); fo=1+.17*math.sin(a*9+3*v)*v; drop=5.4*hang**1.5*(1+.42*nz(math.cos(a)*1.1,math.sin(a)*1.1,s.off)); return V3((math.cos(a)*r*fo+.5*v,math.sin(a)*r*fo*.8,-drop))
            s.sheet('cloth/chute',f,n+(28 if s.pc else 8 if s.full else 0),k,1.5,rnd=.5,span=(R*5,R*1.6),flip=w<0)
        for i in range(12): a=i*.5236; p=V3((math.cos(a)*1.4+.4,math.sin(a)*1.1,-4.4-(i%3)*.7)); s.beam(p,(.9,.2,-8.2),.012,.012,'cloth/cord',ch=0,segs=1,ends=False)
def _garand(s,**o): rifle(s,1.10,.42,0)
def _kar(s,**o): rifle(s,1.11,.50,1)
def _wire(s,L=3.2,**o):
    """a stretched coil of barbed wire on two stakes"""
    n=int(L/.24)*(16 if s.pc else 9) if s.full else int(L/.3)*5; per=16 if s.pc else 9 if s.full else 5; P=[]
    for i in range(n+1): a=i/per*2*math.pi; t=i/n; R=.36*(1+.10*nz(t*9+s.off,1,1)); P.append(V3((-L/2+L*t+.05*math.sin(a),math.cos(a)*R,max(.01,.36+math.sin(a)*R-.05*math.sin(t*math.pi)))))
    for a,b in zip(P,P[1:]): s.beam(a,b,.010,.010,'iron/wire',ch=0,segs=1,ends=False)
    if s.full:
        for i in range(2,len(P)-1,4): p=P[i]; s.beam(p-V3((.022,.0,.018)),p+V3((.022,.0,.018)),.006,.006,'iron/wire',ch=0,ends=False)
    for x in(-L*.36,L*.33): s.beam((x,0,-.3),(x+.05,.04,1.02),.05,.05,'timber/weathered',ch=.008)
def _enamel(s,cell=0,**o): s.beam((0,0,-.4),(0.05,.0,2.25),.075,.075,'timber/weathered',ch=.01); s.block((.05,-.05,1.95),.92,.012,.46,m='iron/tin',size=1,rough=0,k=1); decal(s,(.05,-.058,1.95),(1,0,0),(0,0,1),.90,(int(cell),0))
def _board(s,c=0,r=1,**o): [s.beam((x,0,-.35),(x*1.02,.02,1.22),.05,.04,TI,ch=0) for x in(-.30,.30)]; [s.beam((-.46,-.03,.86+.155*i),(.46,-.03,.86+.155*i),.15,.018,TI,up=(0,-1,0),ch=0) for i in range(3)]; decal(s,(0,-.042,1.015),(1,0,.02),(0,0,1),.90,(int(c),int(r)))
def shoe(u,v):
    a=u*6.283; k=min(1,max(0,(v-.16)/.30)); k=k*k*(3-2*k); L=.142*(1-k)+.057*k; y=-.02*(1-k)+.050*k; toe=max(0,-math.sin(a))*(1-k); wr=.004*math.sin(v*38)*k; return V3((math.cos(a)*(.049-.006*k+wr),y+math.sin(a)*(L+wr),.022+.235*v*(1-.34*toe*min(1,v*6))))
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
def _canister(s,**o):
    """a padded roll of canvas, strapped, with a cap at each end"""
    k,n=(30,34) if s.pc else (30,34) if s.t=='hit' else (14,8)
    def f(u,v): a=u*6.2832; y=-.74+1.48*v; e=min(1,(.74-abs(y))/.09); r=.235*math.sin(max(.02,e)*1.5708)**.45; st=sum(math.exp(-((y-q)/.045)**2) for q in(-.46,0,.46)); r*=1-.075*st+.035*nz(math.cos(a)*2,math.sin(a)*2,y*4+s.off)+.02*nz(math.cos(a)*6,math.sin(a)*6,y*9); return V3((math.cos(a)*r,y,.225+math.sin(a)*r*(.94 if math.sin(a)<0 else 1)))
    s.sheet(CA,f,k,n,.9,span=(1.47,1.6),rnd=.5,flip=True); [s.add(CA,[f(i/k,e) for i in range(k)],[tuple(range(k))[::-1] if e else tuple(range(k))],[(math.cos(i/k*6.28)*.2,math.sin(i/k*6.28)*.2) for i in range(k)]) for e in(0,1)]
    for y in(-.46,0,.46): strap(s,[(math.cos(a)*.226,y,.225+math.sin(a)*.222) for a in[i*6.2832/10 for i in range(11)]],.045,'cloth/cord',.006,(0,1,0) if 0 else (0,0,1)) if 0 else [s.beam((math.cos(a)*.234,y,.225+math.sin(a)*(.232 if math.sin(a)>0 else .222)),(math.cos(b)*.234,y,.225+math.sin(b)*(.232 if math.sin(b)>0 else .222)),.045,.008,'cloth/cord',up=(math.cos(a),0,math.sin(a)),ch=0,segs=1,ends=False) for a,b in[(i*6.2832/k,(i+1)*6.2832/k) for i in range(k)]]
    [pipe(s,[(.0,sg*.12-.06,.445),(0,sg*.12-.03,.485),(0,sg*.12+.03,.485),(0,sg*.12+.06,.445)],.010,'cloth/cord') for sg in(-1,1)]
def dome(s,prof,m,k,ov=(1,1.18),c=(0,0,0),inner=None): spun(s,prof,m,k,ov,c,4,.45,inner or 'glass/dark',.005)
def _helmet(s,sit=1,**o):
    spun(s,[(.1335,.004),(.130,.0),(.1275,.006),(.1245,.026),(.121,.055),(.113,.088),(.098,.122),(.074,.150),(.040,.167),(0,.172)],'iron/hat',15,(1,1.18),n=3,size=.45,inner='glass/dark',thick=.005,crease=(1,))
    if s.full: strap(s,[(-.118,-.02,.02),(-.150,.02,.004 if sit else -.05),(-.172,.075,.006 if sit else -.09),(-.140,.13,.008 if sit else -.11)],.017,'cloth/cord',.003); strap(s,[(.118,-.02,.02),(.128,-.05,-.0 if sit else -.05),(.150,-.09,.006 if sit else -.09)],.017,'cloth/cord',.003)
def _steelhelm(s,**o):
    k,n=(44,16) if s.pc else (18,7)      # deeper over the ears and neck, with a step down to the peak
    def f(u,v,q=0):
        a=u*6.2832; fr=max(0,-math.sin(a)); h=.225*math.sin(min(1,v)*1.5708)**.92; t=v; r=.131*(max(0,math.cos(max(0,t-.18)/.82*1.5708))**.62 if t>.18 else 1); fl=max(0,1-t/.20); r+=fl**1.4*(.036-.012*fr)-.0; z=h+.030*fr*fl+.0; return V3((math.cos(a)*(r-q),math.sin(a)*(r-q)*1.16,z-q*(v>.5)))
    s.sheet('iron/feld',lambda u,v:f(u,v),k,n,.45,span=(.85,.3),rnd=.45); s.sheet('glass/dark',lambda u,v:f(u,v,.005),k,n,.45,span=(.85,.3),rnd=.45,flip=True); s.full and [tube(s,(sg*.128,-.03,.115),(sg*.142,-.03,.113),.008,'iron/feld',7) for sg in(-1,1)]
def rifle(s,L,stock,mag,m='timber/walnut'):
    """lying along y, muzzle away from the butt, right way up. Carved stock, not a plank"""
    a=-L*stock; loft(s,[(.440,-.066,.040,.118,.72),(.420,-.066,.043,.124,.72),(.33,-.052,.043,.104,.8),(.24,-.032,.042,.074,.95),(.175,-.016,.038,.052,1),(.125,-.006,.041,.052,.9),(.05,-.002,.046,.056,.7),(-.06,.002,.046,.050,.7),(a*.55,.008,.042,.042,.85),(a,.012,.036,.034,.95)],m,9)
    mt='iron/gun'; s.beam((0,.443,-.064),(0,.452,-.064),.040,.118,mt,ch=.006,up=(0,0,1)); tube(s,(0,.02,.030),(0,-L+.42,.034),.0105,mt,8,.0088); s.pc and tube(s,(0,-L+.424,.034),(0,-L+.418,.034),.0045,'glass/dark',6)
    loft(s,[(.135,.022,.026,.026,.8),(.115,.030,.034,.038,.7),(-.10,.030,.034,.038,.7),(-.125,.032,.026,.028,.9)],mt,8); 
    if not mag: loft(s,[(a*.52,.034,.030,.022,.9),(a*.52-.02,.036,.036,.028,.9),(a*.98,.038,.032,.024,.9)],m,8); tube(s,(0,a,.016),(0,-L+.52,.018),.0085,mt,7); s.beam((0,-L+.52,.025),(0,-L+.49,.025),.022,.034,mt,ch=.005)
    pipe(s,[(0,.070,-.022),(0,.066,-.058),(0,.020,-.064),(0,-.008,-.052),(0,-.012,-.022)],.0032,mt,6); s.beam((0,.034,-.022),(0,.026,-.048),.005,.008,mt,ch=.002)
    if mag: tube(s,(.012,.095,.034),(.044,.095,.026),.0052,mt,7); s.pc and spun(s,[(0,0),(.007,.002),(.0095,.009),(.007,.016),(0,.018)],mt,7,c=(.047,.095,.017),n=2); s.beam((0,-.02,-.030),(0,-.09,-.030),.022,.028,mt,ch=.004); [s.beam((0,y,.008),(0,y-.018,.008),.046,.052,mt,ch=.004) for y in(a*.62,a*.94)]
    else: s.beam((0,.01,-.030),(0,-.055,-.030),.026,.022,mt,ch=.004)
    s.beam((0,-L+.50,.046),(0,-L+.48,.066),.006,.010,mt,ch=.001); s.beam((0,.10,.052),(0,.125,.060),.018,.014,mt,ch=.003); strap(s,[(-.022,.30,-.060),(-.029,.12,-.058),(-.030,-.08,-.046),(-.026,a*.5,-.022),(-.021,a*.82,-.004)],.021,'leather/boot',.003,(1,0,.1))
def _tin(s,open=0,**o):
    W,D,H=.095,.28,.165; soft(s,(0,0,H/2),W,D,H,OL,.009,.0025,0,.5); s.beam((0,0,.012),(0,0,.030),W+.004,D+.004,OL,up=(0,1,0),ch=.002) if 0 else None
    if not open: soft(s,(0,0,H+.004),W*1.06,D*1.03,.026,OL,.007,.001,0,.5); pipe(s,[(0,-.062,H+.017),(0,-.060,H+.034),(0,-.045,H+.040),(0,.045,H+.040),(0,.060,H+.034),(0,.062,H+.017)],.0045,OL,7); 
    else:
        soft(s,(W*.5+.013,0,H*.60),.022,D*1.03,H*.62,OL,.007,.001,0,.5); s.beam((0,-D/2+.01,H),(0,D/2-.01,H),W*.84,.006,'glass/dark',ch=0)
        for i in range(17 if s.pc else 0):      # the belt, folded in, round by round
            y=-D/2+.024+i*.0142; tube(s,(-.034,y,H+.004+.002*(i%2)),(.012,y,H+.004+.002*(i%2)),.0056,'cloth/belt',6); tube(s,(.012,y,H+.004),(.030,y,H+.004),.0044,'cloth/belt',6,.0018)
        s.pc or s.beam((0,-D/2+.01,H+.004),(0,D/2-.01,H+.004),W*.7,.01,'cloth/belt',ch=0)
    s.beam((-.012,-D/2-.003,H-.045),(-.012,-D/2-.003,H+.004),.024,.006,OL,up=(0,1,0),ch=.002); s.pc and pipe(s,[(-.020,-D/2-.008,H-.030),(-.020,-D/2-.014,H-.052),(-.004,-D/2-.014,H-.052),(-.004,-D/2-.008,H-.030)],.0022,'iron/tin',5)
def _tubes(s,n=5,**o):
    q=s.p.random((int(n),3))
    for i in range(int(n)):
        x,z=((i*.105,.050) if i<3 else ((i-2.5)*.105,.141)); a=(q[i,0]-.5)*.25; y=(q[i,1]-.5)*.06; tube(s,(x,-.29+y,z),(x+a*.3,.29+y,z),.0465,'paper/card',10,size=.5)
        for e in(0,1):
            A=V3((x+a*.3*e,(.29 if e else -.29)+y,z)); d=V3((a*.3*.0,(1 if e else -1),0)); [tube(s,A+d*u,A+d*w,R0,OL,10,R1,ends=l,size=.5) for u,w,R0,R1,l in((-.050,.004,.0495,.0495,False),(.004,.010,.0495,.040,True))]
        s.pc and [tube(s,(x+a*.3*t,-.29+.58*t+y,z),(x+a*.3*(t+.03),-.29+.58*(t+.03)+y,z),.0475,'cloth/cord',10,ends=False) for t in(.30,.66)]
def _jerry(s,**o):
    soft(s,(0,0,.232),.345,.165,.455,OL,.040,.006,.0015,.7); [pipe(s,[(-.085,y,.450),(-.075,y,.488),(-.050,y,.497),(.070,y,.497),(.095,y,.488),(.105,y,.450)],.0085,OL,7) for y in(-.046,0,.046)]
    tube(s,(-.125,0,.435),(-.158,0,.492),.030,OL,9,.027); tube(s,(-.155,0,.487),(-.168,0,.509),.033,OL,9); s.beam((-.150,-.035,.505),(-.150,.035,.505),.020,.008,OL,ch=.002)
    for sg in(-1,1):      # the pressed cross
        for a,b in(((-.118,.085),(.118,.385)),((.118,.085),(-.118,.385))): loft_=[(sg*.0885)]; pipe(s,[(a[0],sg*.083,a[1]),(a[0]*.5+b[0]*.5,sg*.0905,(a[1]+b[1])/2),(b[0],sg*.083,b[1])],.0085,OL,6,4)
        pipe(s,[(-.166,sg*.0,.05),(-.172,0,.23),(-.166,0,.41)],.007,OL,5) if sg>0 else None
def _tele(s,**o):
    C='cloth/tilt'; soft(s,(0,0,.112),.105,.195,.222,C,.020,.006,.004,.5); soft(s,(-.012,0,.205),.092,.202,.050,C,.018,.004,.003,.5)      # case and its flap
    loft(s,[(-.105,.252,.050,.034,.9),(-.088,.262,.052,.040,.9),(-.055,.276,.028,.024,1),(0,.284,.026,.022,1),(.055,.276,.028,.024,1),(.088,.262,.052,.040,.9),(.105,.252,.050,.034,.9)],'glass/dark',10); [tube(s,(0,y,.250),(0,y,.232),.030,'glass/dark',10,.024) for y in(-.088,.088)]
    tube(s,(.052,.03,.125),(.062,.03,.125),.014,'iron/tin',9); pipe(s,[(.062,.03,.125),(.068,.03,.150),(.070,.03,.165)],.0035,'iron/tin',6); tube(s,(.066,.03,.165),(.090,.03,.165),.006,'glass/dark',8)
    strap(s,[(-.053,-.070,.200),(-.075,-.085,.12),(-.110,-.04,.018),(-.135,.06,.008),(-.10,.13,.008),(-.055,.085,.16)],.026,'cloth/cord',.004); s.pc and pipe(s,[(-.04,-.10,.245),(-.075,-.13,.18),(-.05,-.15,.08),(.01,-.13,.03),(.04,-.105,.09)],.0035,'glass/dark',6)
    s.pc and [s.beam((-.057,y,.150),(-.057,y,.196),.016,.004,'cloth/cord',up=(1,0,0),ch=.001) for y in(-.05,.05)]
def _reel(s,**o):
    for x,e in((-.135,-1),(.125,1)):
        spun_=[(.040,0),(.105,.004),(.180,.004),(.190,.010),(.193,.006),(.190,0),(.178,-.004)]; k=fine(s,14)
        for (r0,z0),(r1,z1) in list(zip(spun_,spun_[1:]))+[((.178,-.002),(.040,-.002))]:
            V=[];F=[];U=[]
            for i in range(k): a=6.2832*i/k; V+=[(x+e*z0,math.cos(a)*r0,.193+math.sin(a)*r0),(x+e*z1,math.cos(a)*r1,.193+math.sin(a)*r1)]
            for i in range(k): j=(i+1)%k; f=(2*i,2*j,2*j+1,2*i+1); F.append(f if e>0 else f[::-1]); u=[(math.cos(6.28*i/k)*r0,math.sin(6.28*i/k)*r0),(math.cos(6.28*j/k)*r0,math.sin(6.28*j/k)*r0),(math.cos(6.28*j/k)*r1,math.sin(6.28*j/k)*r1),(math.cos(6.28*i/k)*r1,math.sin(6.28*i/k)*r1)]; U+=u if e>0 else u[::-1]
            s.add(OL,V,F,U,rnd=.45)
    n=15 if s.pc else 1      # wire, laid turn by turn
    for i in range(n):
        if s.pc: x=-.118+.236*(i+.5)/n; [pipe(s,[(x+.004*math.cos(a*.5),math.cos(a)*.134,.193+math.sin(a)*.134) for a in[6.2832*j/22 for j in range(23)]],.0083,'glass/dark',5,1,ends=False)]
        else: tube(s,(-.13,0,.193),(.12,0,.193),.137,'glass/dark',12,size=.2)
    tube(s,(-.17,0,.193),(.17,0,.193),.012,'iron/tin',8); [pipe(s,[(sg*.160,0,.193),(sg*.163,.0,.33),(sg*.150,0,.405),(sg*.10,0,.418)],.0085,OL,7) for sg in(-1,1)]; tube(s,(-.105,0,.418),(.105,0,.418),.013,TI,9)
    pipe(s,[(.05,-.134,.18),(.07,-.20,.05),(.10,-.36,.010),(.04,-.55,.010),(.0,-.75,.012),(.10,-.98,.010),(.22,-1.25,.010)],.0045,'glass/dark',5)
def _stove(s,**o):
    k=fine(s,14); m='iron/burnt'; spun(s,[(.0,.004),(.074,.003),(.0785,.006),(.0785,.030),(.0775,.034),(.0785,.038),(.0785,.140),(.0775,.144),(.0785,.148),(.0785,.172),(.0805,.176),(.0795,.180),(.0765,.178),(.0755,.172),(.0745,.05),(0,.046)],m,14,n=1,size=.4)
    for i in range(8): a=i*.785+.2; c=V3((math.cos(a),math.sin(a),0)); tube(s,c*.0775+V3((0,0,.060)),c*.0797+V3((0,0,.060)),.0085,'glow/ember',7); s.pc and pipe(s,[c*.0797+V3((-c.y*.0092*math.cos(t),c.x*.0092*math.cos(t),.060+.0092*math.sin(t))) for t in[6.2832*j/8 for j in range(9)]],.0011,m,4,1,ends=False)
    spun(s,[(.072,.052),(.05,.060),(.02,.064),(0,.062)],'glow/ember',12,n=2,size=.3); [s.beam((math.cos(a)*.079,math.sin(a)*.079,.182),(-math.cos(a)*.079,-math.sin(a)*.079,.182),.004,.004,'iron/tin',ch=0) for a in(.3,1.35,2.4)]
    spun(s,[(0,.186),(.046,.186),(.0515,.190),(.0525,.250),(.0545,.262),(.0555,.264),(.0545,.266),(.0525,.262),(.0500,.200),(0,.196)],'iron/tin',13,n=1,size=.4); spun(s,[(.0505,.236),(0,.236)],'timber/walnut',12,n=1); pipe(s,[(.052,0,.246),(.088,.004,.250),(.120,.010,.246),(.150,.016,.240)],lambda t:.0045,'iron/tin',6)
def _halfshelter(s,W=2.3,**o):
    """a shelter half rigged low on two sticks, sagging under snow, taut only along its ropes"""
    def f(u,v): x=(u-.5)*W; e=abs(u-.5)*2; pull=math.exp(-((e-1)/.10)**2)*math.exp(-(v/.12)**2); fo=.020*math.sin(u*31+3*nz(v*3,u*2,1))*(1-v)**1.2+.034*nz(u*4.5+s.off,v*4.5,2)+.012*nz(u*13+s.off,v*12,4); return V3((x*(1+.05*math.sin(v*3)),-.75+1.65*v+.03*math.sin(u*3.14),(.98-.78*v**1.12)-.19*math.sin(math.pi*u)**1.3*math.sin(math.pi*min(1,v*1.02+.04))+fo*(1-pull)))
    n=(40,26) if s.pc else (14,8); s.sheet(CA,f,*n,1.6,rnd=.5); s.sheet(CA,lambda u,v:f(u,v)-V3((0,0,.006)),*n,1.6,rnd=.3,flip=True)
    pipe(s,[f(u,0) for u in[i/8 for i in range(9)]],.010,CA,5,3); [pipe(s,[f(e,v) for v in[i/6 for i in range(7)]],.009,CA,5,3) for e in(0,1)]
    for sg in(-1,1): loft_=0; pipe(s,[(sg*(W/2-.03),-.76,-.25),(sg*(W/2-.01),-.755,.4),(sg*(W/2),-.77,1.06)],lambda t:.021-.006*t,'bark/fir',7,3); pipe(s,[(sg*W/2,-.77,.99),(sg*(W/2+.22),-1.05,.48),(sg*(W/2+.47),-1.38,-.02)],.0055,'cloth/cord',5,3); pipe(s,[(sg*(W/2+.44),-1.34,.10),(sg*(W/2+.50),-1.42,-.12)],lambda t:.016-.010*t,TI,6); pipe(s,[(sg*W/2,.90,.21),(sg*(W/2+.09),1.02,.05)],.0055,'cloth/cord',5); pipe(s,[(sg*(W/2+.06),.98,.12),(sg*(W/2+.12),1.07,-.10)],lambda t:.016-.010*t,TI,6)
def knotty(s,a,b,R,m='bark/fir',seed=0):
    """a log: bent a little, never round, sawn ends"""
    a,b=V3(a),V3(b); d=(b-a); L=d.length; d.normalize(); x=d.orthogonal().normalized(); y=d.cross(x); k,n=(18,max(6,int(L*7))) if s.pc else (9,2) if s.full else (6,1); r_=lambda t,w:R*(1+.10*nz(math.cos(w)*1.6+seed,math.sin(w)*1.6,t*L*2)+(.05*nz(math.cos(w)*6+seed,math.sin(w)*6,t*L*7) if s.pc else 0)+.05*(.5-t)); P=lambda u,v:a+d*L*v+x*.02*L*math.sin(v*3+seed)*.5+(x*math.cos(u*6.2832)+y*math.sin(u*6.2832))*r_(v,u*6.2832)
    s.sheet(m,P,k,n,.9,span=(6.28*R,L),rnd=.45)
    for e in(0,1): V=[P(i/k,e) for i in range(k)]; c=sum(V,V3())/k+d*(.002 if e else -.002); s.add('timber/bare' if 0 else 'timber/brown',V+[c],[((i,(i+1)%k,k) if e else ((i+1)%k,i,k)) for i in range(k)],[q for i in range(k) for q in([(math.cos(i/k*6.28)*.05+.1,math.sin(i/k*6.28)*.04+.1),(math.cos((i+1)/k*6.28)*.05+.1,math.sin((i+1)/k*6.28)*.04+.1),(.1,.1)] if e else [(math.cos((i+1)/k*6.28)*.05+.1,math.sin((i+1)/k*6.28)*.04+.1),(math.cos(i/k*6.28)*.05+.1,math.sin(i/k*6.28)*.04+.1),(.1,.1)])],rnd=.8)
def _cover(s,L=2.3,n=6,**o):
    """logs laid side by side with earth on top: half a roof for a hole"""
    n=int(n); q=s.p.random((n,3)); [knotty(s,(-L/2-.16*q[i,1],(i-(n-1)/2)*.165+.02*q[i,2],.078+.02*q[i,0]),(L/2+.18*q[i,2],(i-(n-1)/2)*.165,.085+.02*q[i,0]),.070+.022*q[i,0],seed=q[i,1]*30) for i in range(n)]; w=n*.165
    def f(u,v): a=u*6.2832; r=1.0*(1+.16*nz(math.cos(a)*1.7+s.off,math.sin(a)*1.7,3)); x,y=math.cos(a)*v*r*L*.41,math.sin(a)*v*r*w*.56; cl=.055*nz(x*5+s.off,y*5,1)+.030*abs(nz(x*13,y*13+s.off,2))+.012*nz(x*30,y*30,3); return V3((x,y,.125+(.19*(1-v**2.6)+cl*(1-v**4))))
    s.sheet('mud/churned',f,56 if s.pc else 16,18 if s.pc else 5,1.4,rnd=.5,flip=True,span=(4.2,.95))
    for i in range(26 if s.pc else 6): a,v=s.r.random()*6.28,.75+.5*s.r.random(); p=f(a/6.2832,min(1,v)); z=.022+.05*s.r.random()**2; clod(s,p+V3((math.cos(a)*(v-1)*.2*(v>1),math.sin(a)*(v-1)*.2*(v>1),z*.3)),z)
def clod(s,c,R,m='mud/churned'):
    sd=s.r.random()*90; f=lambda u,v:V3(c)+V3((math.cos(u*6.2832)*math.sin(v*3.1416),math.sin(u*6.2832)*math.sin(v*3.1416),-math.cos(v*3.1416)*.75))*R*(1+.55*nz(math.cos(u*6.2832)*math.sin(v*3.1416)*1.4+sd,math.sin(u*6.2832)*math.sin(v*3.1416)*1.4,math.cos(v*3.1416)*1.4)); s.sheet(m,f,9 if s.pc else 5,6 if s.pc else 3,1.,span=(6*R,3*R),rnd=.4)
def _grave(s,**o):
    def f(u,v): a=u*6.2832; e=lambda q:math.copysign(abs(q)**.72,q); r=1+.12*nz(math.cos(a)*1.5+s.off,math.sin(a)*1.5,3); x,y=e(math.cos(a))*v*r*.47,e(math.sin(a))*v*r*1.08; cl=.07*nz(x*4+s.off,y*4,1)+.035*abs(nz(x*11,y*11+s.off,2))+.013*nz(x*27,y*27,3); return V3((x,y,-.04+.33*(1-v**2.8)+cl*(1-v**5)))
    s.sheet('mud/churned',f,52 if s.pc else 18,20 if s.pc else 6,1.4,rnd=.5,flip=True,span=(4.6,1.)); [clod(s,V3(f(q/14,1))*1.02+V3((s.j(.10),s.j(.10),.05)),.025+.05*s.r.random()**2) for q in range(14 if s.pc else 5)]
    h=lambda t:V3((.03*t,1.18+.05*t,-.3+1.30*t)); pipe(s,[h(0),h(.5)+V3((.008,0,0)),h(1)],lambda t:.024-.005*t,'bark/fir',8,4); pipe(s,[h(.78)+V3((-.32,-.030,.025)),h(.78)+V3((0,-.034,.006)),h(.78)+V3((.31,-.030,-.02))],lambda t:.021-.004*t,'bark/fir',8,4)
    for i in range(5 if s.pc else 0): z=h(.78)+V3((0,-.02,-.02+.01*i)); pipe(s,[z+V3((math.cos(t)*.036,math.sin(t)*.036-.005,.016*math.sin(t*2+i))) for t in[6.2832*j/8 for j in range(9)]],.0032,'cloth/cord',4,2,ends=False)
    tg=h(.70); pipe(s,[tg+V3((0,-.03,.02)),tg+V3((.004,-.034,-.03))],.0015,'iron/tin',4); s.beam(tg+V3((-.012,-.036,-.045)),tg+V3((.014,-.036,-.045)),.028,.0016,'iron/tin',up=(0,1,0),ch=0)
    with s.at((.03,1.225,.955),20): _helmet(s,sit=0)
def _marker(s,**o):
    """a rifle stuck in the ground by its muzzle, his helmet on the butt"""
    q=type(s)(s.t,3); q.lod=1; q.game=1; rifle(q,1.10,.42,0); R=Matrix.Rotation(math.radians(-86),3,'X')@Matrix.Rotation(math.radians(8),3,'Y')
    for m,G in q.g.items(): s.add(m,[R@V3(v)*1.0+V3((0,0,.58)) for v in G['V']],G['F'],G['U'],rnd=.5)
    with s.at((-.005,.0,.975),35): _helmet(s,sit=0)
    f=lambda u,v:V3((math.cos(u*6.2832)*.27*v*(1+.2*nz(math.cos(u*6.28)*2,math.sin(u*6.28)*2,1)),math.sin(u*6.2832)*.27*v,.075*(1-v**2)-.02+.03*abs(nz(math.cos(u*6.28)*v*5,math.sin(u*6.28)*v*5,2))*(1-v))); s.sheet('mud/churned',f,28 if s.pc else 9,8 if s.pc else 3,1.4,flip=True,span=(1.6,.26))
def _sandbags(s,n=5,**o):
    for i in range(int(n)):
        r=i%3+(0 if i<3 else .5); x,z=(r-1)*.47,.075+(.135 if i>=3 else 0); a=(s.p.random()-.5)*.3; R=Matrix.Rotation(a,3,'Z'); c=V3((x,.05*(i%2),z)); sd=i*7.3
        def f(u,v,c=c,R=R,sd=sd):
            t=u*6.2832; e=min(v,1-v)*2; w=min(1,e/.5)**.45; neck=max(0,1-(1-v)/.10); w=max(.06,w*(1-.75*neck)); sg=lambda q,k:math.copysign(abs(q)**k,q); y=sg(math.cos(t),.8)*.150*w; h=sg(math.sin(t),.75)*.082*w; cr=.010*nz(v*9+sd,math.cos(t)*2,math.sin(t)*2)+.007*abs(nz(v*22+sd,math.cos(t)*4,math.sin(t)*4))+.010*math.sin(t*9)*neck; sag=-.012*math.cos((v-.5)*3)*(h<0); return c+R@V3(((v-.5)*.54,y*(1+cr*4),max(-.072,h*(1+cr*5)+sag)))
        s.sheet('cloth/sack',f,24 if s.pc else 10,20 if s.pc else 7,.7,span=(.72,.54),rnd=.35+.3*(i%3)/2,flip=False); s.pc and pipe(s,[c+R@V3((.222,math.cos(t)*.034,math.sin(t)*.026)) for t in[6.2832*j/9 for j in range(10)]],.0045,'cloth/cord',5,2,ends=False)
def _kbox(s,**o): soft(s,(0,0,.024),.17,.09,.046,'paper/card',.0035,.0015,.0010,.35)
def _boots(s,**o):
    for sg in(-1,1):
        with s.at((sg*.075,.03*sg,0),sg*9+4):
            tr=.012*sg; k=26 if s.pc else 12
            def sole(z,g): return [V3(((math.cos(6.2832*i/k)*(.046+g)*(1-.16*max(0,math.sin(6.2832*i/k))-.10*math.exp(-((math.sin(6.2832*i/k)-.25)/.3)**2)))+tr*(-math.sin(6.2832*i/k)),-.02+math.sin(6.2832*i/k)*(.146+g),z)) for i in range(k)]
            A,B_=sole(0,0),sole(.017,0); s.add('glass/dark',A+B_,[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k,2*k)),tuple(range(k))[::-1]],[(.1*math.cos(q),.1*math.sin(q)) for q in range(4*k+2*k)]); H=[V3((.0+math.cos(6.2832*i/10)*.036,.085+math.sin(6.2832*i/10)*.036,z)) for z in(.0,.028) for i in range(10)]; s.add('glass/dark',H,[(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)],[(.1,.1)]*40)
            f=lambda u,v:(lambda p:V3((p.x+tr*(-math.sin(u*6.2832))*(1-min(1,v*2)),p.y,p.z-.004)))(shoe(u,v)); s.sheet('leather/boot',f,k,17 if s.pc else 7,.4,span=(.5,.25)); s.sheet('leather/boot',lambda u,v:V3((math.cos(u*6.2832)*(.041)*(1-.05*v),.050+math.sin(u*6.2832)*.055,.254-.06*v)),k,2,.4,flip=True,span=(.3,.05)); s.sheet('glass/dark',lambda u,v:V3((math.cos(u*6.2832)*.040*v,.050+math.sin(u*6.2832)*.054*v,.200)),k,1,.4,span=(.3,.05))
            if s.pc:
                Z=[(.118,-.020,.030),(.137,-.013,.030),(.156,-.0095,.029),(.176,-.0085,.028),(.196,-.0085,.028),(.216,-.0085,.028)]      # laces, crossed, and one left undone
                for (z0,y0,w0),(z1,y1,w1) in zip(Z,Z[1:]): [pipe(s,[(e*w0*.62,y0-.0015,z0),(0,(y0+y1)/2-.008,(z0+z1)/2),(-e*w1*.62,y1-.0015,z1)],.0020,'cloth/cord',5,3) for e in(-1,1)]
                [pipe(s,[(e*.017,-.012,.214),(e*.032,-.030,.17),(e*.05,-.05,.09),(e*.06,-.07,.012),(e*.09,-.10,.005)],.0020,'cloth/cord',5,4) for e in(-1,1)]
def _letters(s,**o):
    for i in range(3): s.sheet('paper/white',lambda u,v,i=i:V3(((u-.5)*.13+.03*i-.02*(v-.5)*i,(v-.5)*.19+.02*i,.004+.008*i+.010*abs(u-.5)**2*4*(i==2)+.004*math.exp(-((v-.33)/.02)**2)+.004*math.exp(-((v-.66)/.02)**2))),14 if s.pc else 3,18 if s.pc else 2,.4)
    pipe(s,[(.02,-.09,.030),(.088,.022,.030)],.0035,'timber/shutter',6); pipe(s,[(.088,.022,.030),(.094,.032,.029)],lambda t:.0035*(1-t)+.0004,'timber/brown',6); soft(s,(.14,.05,.012),.055,.080,.018,'leather/boot',.003,0,0,.3); s.beam((.1135,.05,.012),(.1665,.05,.012),.076,.013,'paper/white',ch=0) if s.pc else None
def _cards(s,**o):
    for i,(x,y,a) in enumerate(((0,0,.2),(.10,.03,1.1),(-.09,.06,-.4),(.03,.13,.7),(-.06,-.08,2.),(.12,-.08,.1))): R=Matrix.Rotation(-a,3,'Z'); s.sheet('paper/white',lambda u,v:V3((x,y,.003+.0012*i+.006*(v-.5)**2*(i%3)))+R@V3(((u-.5)*.062,(v-.5)*.089,0)),3,6 if s.pc else 1,.4)
    soft(s,(.0,-.17,.011),.062,.090,.020,'paper/white',.0025,0,0,.3)
def _basin(s,**o): spun(s,[(0,-.002),(.040,.003),(.074,.020),(.098,.048),(.113,.082),(.121,.115),(.1245,.144),(.1275,.164),(.130,.170),(.1335,.166)],'iron/hat',15,(1,1.18),n=3,size=.45,inner='iron/tin',thick=.005,crease=(8,)); s.sheet('glass/ice',lambda u,v:V3((math.cos(u*6.2832)*.110*v,math.sin(u*6.2832)*.110*1.18*v,.10+.003*nz(math.cos(u*6.28)*v*5,math.sin(u*6.28)*v*5,1))),30 if s.pc else 12,5 if s.pc else 1,.5,span=(.6,.1))
def _stretcher(s,**o):
    [tube(s,(x,-1.12,.13),(x,1.12,.13),.019,TI,9) for x in(-.27,.27)]; g=lambda u,v:.146-.045*math.sin(math.pi*u)*(1+.3*nz(v*3,1,1))+.008*nz(u*7,v*16+s.off,2); n=(18,40) if s.pc else (5,8); f=lambda u,v:V3(((u-.5)*.56,-.92+1.84*v+.012*nz(u*6,v*2,4),g(u,v))); s.sheet(CA,f,*n,1.4); s.sheet(CA,lambda u,v:f(u,v)-V3((0,0,.005)),*n,1.4,flip=True)
    for y in(-.75,.75): [pipe(s,[(x,y-.05,.115),(x,y-.045,.012),(x,y,.002),(x,y+.045,.012),(x,y+.05,.115)],.0075,OL,6) for x in(-.27,.27)]; pipe(s,[(-.27,y,.110),(0,y,.095),(.27,y,.110)],.008,OL,6)
    s.sheet('cloth/blood',lambda u,v:(lambda x,y:V3((x,y,g(x/.56+.5,(y+.92)/1.84)+.0035)))(.03+math.cos(u*6.2832)*v*.155*(1+.45*nz(math.cos(u*6.28)*1.6,math.sin(u*6.28)*1.6,2)),.05+math.sin(u*6.2832)*v*.25*(1+.45*nz(math.cos(u*6.28)*1.6,math.sin(u*6.28)*1.6,7))),40 if s.pc else 12,8 if s.pc else 3,.6,span=(1.2,.2),flip=True); strap(s,[(-.29,.42,.15),(-.2,.44,.135),(.05,.40,.112),(.2,.5,.12),(.33,.47,.04)],.045,'cloth/cord',.003)
def _plasma(s,**o):
    pipe(s,[(0,0,-.3),(.012,.01,.4),(0,.02,1.18)],lambda t:.015-.004*t,'bark/fir',7,4); spun(s,[(0,.868),(.012,.868),(.016,.876),(.017,.892),(.034,.910),(.042,.926),(.043,1.030),(.040,1.042),(.020,1.048),(0,1.048)],'glass/plasma',11,c=(.055,0,0),n=2,size=.4,crease=(2,)); s.pc and [spun(s,[(.0445,z),(.0452,z+.012),(.0445,z+.024)],'cloth/cord',11,c=(.055,0,0),n=1) for z in(.94,1.00)]
    pipe(s,[(.0,.02,1.13),(.03,.0,1.10),(.055,0,1.05)],.003,'cloth/cord',5); pipe(s,[(.055,0,.868),(.062,-.01,.74),(.10,-.06,.52),(.13,-.12,.30),(.22,-.20,.18),(.31,-.25,.16)],.0038,'cloth/blood',5)
def _can(s,**o): spun(s,[(0,.002),(.035,.001),(.0375,.003),(.0365,.006),(.0365,.036),(.0358,.038),(.0365,.040),(.0365,.052),(.0358,.054),(.0365,.056),(.0365,.103),(.0378,.106),(.0370,.108),(.0352,.105),(.0350,.03),(0,.028)],'iron/tin',12,n=1,size=.3); s.sheet('iron/tin',lambda u,v:(lambda a:V3((math.cos(a)*.034*v,.036+(.034+math.sin(a)*.034*v)*.62,.108+(.034+math.sin(a)*.034*v)*.78)))(u*6.2832),20 if s.pc else 8,2,.3,span=(.2,.03)); s.sheet('iron/tin',lambda u,v:(lambda a:V3((math.cos(a)*.034*v,.0365+(.034+math.sin(a)*.034*v)*.62,.1075+(.034+math.sin(a)*.034*v)*.78)))(u*6.2832),20 if s.pc else 8,2,.3,span=(.2,.03),flip=True)
def _pack(s,**o):
    n=11 if s.pc else 4; soft(s,(0,0,.175),.30,.165,.35,CA,.045,.018,.013,.6,n); soft(s,(0,-.012,.315),.305,.185,.085,CA,.035,.006,.009,.6,n)      # the bag and its flap
    soft(s,(0,-.105,.125),.215,.075,.165,CA,.028,.012,.008,.6,n); soft(s,(0,-.112,.198),.222,.080,.032,CA,.014,.002,.004,.6,n)
    k,m_=(26,22) if s.pc else (10,6)      # the blanket, rolled and tied on top
    def f(u,v): a=u*6.2832; x=(v-.5)*.40; r=.062*(1+.09*nz(math.cos(a)*2,math.sin(a)*2,x*9+s.off)-.16*sum(math.exp(-((x-q)/.016)**2) for q in(-.09,.09))); return V3((x,.010+math.cos(a)*r*1.1,.400+math.sin(a)*r))
    s.sheet('cloth/wool',f,k,m_,.5,span=(.40,.40),flip=False)
    for e in(0,1):
        K=6.2832; V=[];F=[];U=[]; q=k
        for ring in range(4): V+=[V3(f(i/q,e)).lerp(V3(((e-.5)*.40+(.006 if ring%2 else -.004)*(1 if e else -1),.010,.400)),ring/4) for i in range(q)]
        V.append(V3(((e-.5)*.40,.010,.400)))
        for ring in range(3):
            for i in range(q): j=(i+1)%q; g_=(ring*q+i,ring*q+j,(ring+1)*q+j,(ring+1)*q+i); F.append(g_ if e else g_[::-1]); U+=[(ring*.02,i*.012),(ring*.02,j*.012),(ring*.02+.02,j*.012),(ring*.02+.02,i*.012)]
        for i in range(q): j=(i+1)%q; g_=(3*q+i,3*q+j,4*q); F.append(g_ if e else g_[::-1]); U+=[(0,0),(.01,0),(.01,.01)]
        s.add('cloth/wool',V,F,U,rnd=.3)
    for x in(-.09,.09): strap(s,[(x,-.100,.030),(x,-.108,.080),(x,-.108,.20),(x,-.106,.30),(x,-.085,.352),(x,-.068,.400),(x,-.03,.452),(x,.03,.460),(x,.080,.410),(x,.078,.33)],.022,'cloth/cord',.004,(0,-1,.2)); s.pc and s.beam((x-.016,-.113,.225),(x+.016,-.113,.225),.020,.005,'iron/forged',up=(0,1,0),ch=.001)
    [strap(s,[(sg*.10,.085,.33),(sg*.135,.125,.24),(sg*.14,.12,.12),(sg*.12,.085,.045)],.036,'cloth/cord',.005,(0,1,0)) for sg in(-1,1)]
def _crate(s,open=0,W=.47,D=.23,H=.20,**o):
    b=lambda a,c,w,h,up=(0,0,1),m=TI:s.beam(a,c,w,h,m,up=up,ch=.0025,segs=2,warp=.0015)
    for y in(-D/2,D/2): [b((-W/2,y,z),(W/2,y,z),.018,H*.47) for z in(H*.25,H*.75)]
    for x in(-W/2+.012,W/2-.012): [b((x,-D/2+.010,z),(x,D/2-.010,z),.018,H*.47) for z in(H*.25,H*.75)]; e=1 if x>0 else -1; b((x+e*.019,-D*.40,H*.70),(x+e*.019,D*.40,H*.70),.020,.040); b((x+e*.019,-D*.40,H*.18),(x+e*.019,D*.40,H*.18),.020,.040); pipe(s,[(x+e*.024,-.05,H*.66),(x+e*.036,-.045,H*.52),(x+e*.038,0,H*.46),(x+e*.036,.045,H*.52),(x+e*.024,.05,H*.66)],.0055,'cloth/cord',6)
    b((-W/2+.01,0,.012),(W/2-.01,0,.012),D-.03,.018)
    if s.pc: [tube(s,(x,sg*(D/2+.0085),z),(x,sg*(D/2+.0105),z),.0035,'iron/forged',6) for x in(-W/2+.016,W/2-.016) for sg in(-1,1) for z in(H*.14,H*.36,H*.64,H*.86)]
    if not open: [b((-W/2-.004,y,H+.009),(W/2+.004,y,H+.009),D*.325,.018) for y in(-D/3,0,D/3)]; [strap(s,[(x,-D/2-.011,.0),(x,-D/2-.011,H*.5),(x,-D/2-.010,H+.012),(x,-D/2+.02,H+.0205),(x,D/2-.02,H+.0205),(x,D/2+.010,H+.012),(x,D/2+.011,H*.5),(x,D/2+.011,0)],.018,'iron/forged',.0016,(0,-1,0) if 0 else (.01,0,1),2) for x in(-W*.28,W*.28)] if s.pc else None
    else:
        [b((-W/2+.1,D/2+.12+y*.4,.03+.02*(y>0)),(W/2+.13,D/2+.18+y*.6,.02),D*.32,.018) for y in(0,.16)]; [soft(s,(-W/2+.075+i*.080,(-.047 if j else .047),H*.50),.073,.086,H*.72,'paper/card',.003,.001,.001,.4,4 if s.pc else 2,turn=s.j(4)) for i in range(5) for j in(0,1) if (i,j) not in((1,0),(4,1))]
def _wicker(s,**o):
    for i in range(3):
        k=16 if s.pc else 8; f=lambda u,v,i=i:V3((i*.17+.01*i*v+math.cos(u*6.2832)*(.078+.0035*math.sin(u*6.2832*k/2)*math.sin(v*90)),-.36+.72*v,.085+math.sin(u*6.2832)*(.078+.0035*math.sin(u*6.2832*k/2)*math.sin(v*90)))); s.sheet('roof/thatch',f,k*2 if s.pc else 9,40 if s.pc else 1,.35,span=(.72,.5),flip=True)
        for k_ in(0,1): c=lambda y:(i*.17+.01*i*k_,y,.085); y=-.36+.72*k_; e=1 if k_ else -1; tube(s,c(y-e*.05),c(y+e*.012),.0845,TI,10,size=.6); pipe(s,[(c(0)[0]-.03,y+e*.012,.085),(c(0)[0],y+e*.045,.085),(c(0)[0]+.03,y+e*.012,.085)],.005,'cloth/cord',5)
def build(s,what='jeep',lod=1.,**o): s.lod=lod if s.t=='headset' else 1.; s.mo=0; s.bald=0; s.full=s.full or s.t=='hit'; eased(s); globals()['_'+what](s,**o); shelve(s)
