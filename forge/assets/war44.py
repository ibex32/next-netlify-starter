"""What armies leave behind, December 1944. For Stand To, never for Aschehafen.
what=sherman | jeep | chute | canister | grave | marker | helmet | steelhelm | garand | kar | crate | tin | tubes | jerry | wicker | wire | enamel | board | tele | reel | stove | halfshelter | cover | sandbags | kbox | boots | letters | cards | basin | stretcher | plasma | can | pack | bough"""
from forge.structure import *
from forge.assets.ardennes import tube,turned,dressed,planks,nz,rubble,shelve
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
    c,ax=V3(c),V3(ax).normalized(); M_=ax.to_track_quat('Z','Y').to_matrix(); k=k if s.pc else (12 if s.lod<1.3 else 9) if s.full else 6; pr=[(R*.60,-w*.34),(R*.66,-w*.46),(R*.86,-w*.5),(R*.97,-w*.36),(R,0),(R*.97,w*.36),(R*.86,w*.5),(R*.66,w*.46),(R*.60,w*.34)]; hb=[(R*.61,-w*.30),(R*.5,-w*.12),(R*.22,-w*.10),(R*.20,-w*.26),(0,-w*.28)]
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
    k=8 if s.full else 4        # the round cast nose over the gearbox
    f=lambda u,v:V3((-.98+1.96*u,-2.42-.36*math.sin(v*math.pi*.92),.52+.72*(1-math.cos(v*math.pi*.92))/2+.0)); s.sheet(m,f,4,k,1.2,rnd=.5)
    for x in(-.45,.45): s.block((x,-1.72,1.77),.62,.42,.20,m=m,size=1.2,rough=.004,k=2); s.beam((x-.27,-1.40,1.92),(x+.27,-1.32,2.24 if x>0 else 1.93),.44,.05,m,up=(0,-1,.4) if x>0 else (0,0,1),ch=.01)
    turned(s,[(.16,0),(.15,.12),(.07,.17),(0,.17)],(.52,-1.90,1.52),m,10); tube(s,(.52,-1.98,1.62),(.55,-2.36,1.58),.018)      # bow gun
    # running gear
    for sg in(-1,1):
        x=sg*1.10
        for i,y in enumerate((-1.45,0.02,1.49)):
            s.block((x,y,.62),.30,.36,.42,m=b,size=1,rough=.01,k=2); s.beam((x+sg*.06,y-.36,.44),(x+sg*.06,y+.36,.44),.13,.12,b,ch=.02); tube(s,(x-.07,y+.12,.93),(x+.10,y+.12,.93),.075,b,8)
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
        def tur(u,v):
            a=u*2*math.pi; c,sn=math.cos(a),math.sin(a); w=1.0-.10*v-.38*max(0,v-.6)**1.5*2; R=.98*w; y=sn*R*(1.0 if sn<0 else 1.30-.12*v); x=c*R*(.96-.10*max(0,-sn)); return V3((x,y,.76*math.sin(min(1,v*1.02)*1.57)**.8))
        n=18 if s.full else 8; s.sheet(m,tur,n,5 if s.full else 3,1.2,span=(6,.9),rnd=.5); s.add(m,[tur(i/n,1) for i in range(n)],[tuple(range(n))],[(math.cos(i/n*6.28),math.sin(i/n*6.28)) for i in range(n)],rnd=.5)
        s.block((0,-1.00,.36),.95,.34,.50,m=m,size=1.2,rough=.012,k=3); g=lambda t:V3((0,-1.1-2.15*t,.36-.36*t)); tube(s,g(0),g(.16),.10,m,10,.085); tube(s,g(.16),g(1),.066,m,10,.055,ends=False); tube(s,g(.985),g(1.01),.060,'glass/dark',10,.03)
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
    if s.full: [s.beam((-.27+.09*i,-1.535,.56),(-.27+.09*i,-1.52,.86),.035,.015,'glass/dark',up=(0,-1,0),ch=0) for i in range(7)]; [tube(s,(x,-1.535,.80),(x,-1.50,.80),.085,'iron/tin',10) for x in(-.33,.33)]
    for sg in(-1,1): s.beam((sg*.60,-1.62,.74),(sg*.60,-1.30,.86),.34,.025,m,ch=0); s.beam((sg*.60,-1.30,.86),(sg*.60,-.72,.84),.34,.025,m,ch=0); s.beam((sg*.60,-.72,.84),(sg*.60,-.52,.52),.34,.025,m,ch=0)
    s.beam((-.72,-1.72,.50),(.72,-1.70,.52),.05,.14,m); [s.beam((x,-1.72,.50),(x,1.5,.50),.07,.10,m) for x in(-.3,.3)]
    tyre(s,(-.63,-1.13,.36),.36,.17); tyre(s,(-.63,.90,.36),.36,.17); tyre(s,(.63,.90,.36),.36,.17); tyre(s,(.10,1.50,.80),.36,.17,(0,1,0)); s.beam((-.6,-1.13,.36),(.66,-1.10,.33),.07,.07,RU); turned(s,[(.13,0),(.13,.05),(.05,.08),(0,.08)],(0,0,0),RU,10) if 0 else tube(s,(.60,-1.10,.33),(.69,-1.10,.33),.13,RU,10)
    for x in(-.30,.30): s.block((x,.02,.70),.44,.42,.10,m=CA,size=.8,rough=.012,k=2); s.beam((x,.22,.72),(x,.31,1.10),.42,.07,CA,up=(0,1,0),ch=.02)
    s.block((0,.98,.76),1.0,.34,.10,m=CA,size=.8,rough=.012,k=2)
    c=V3((-.30,-.30,.98)); k=12 if s.full else 6; P=[c+V3((math.cos(a)*.20,math.sin(a)*.12,math.sin(a)*.16)) for a in[i*2*math.pi/k for i in range(k)]]; [s.beam(P[i],P[(i+1)%k],.025,.025,'glass/dark',ch=0,ends=False) for i in range(k)]; tube(s,c,(-.30,-.62,.80),.018,m,5); [s.beam(c,P[int(k*q)],.018,.012,m,ch=0) for q in(.0,.33,.66)]
    for a,b in(((-.58,-.60,1.02),(.58,-.60,1.02)),((-.58,-1.16,1.06),(.58,-1.16,1.06)),((-.58,-.60,1.02),(-.58,-1.16,1.06)),((.58,-.60,1.02),(.58,-1.16,1.06)),((0,-.60,1.02),(0,-1.16,1.06))): s.beam(a,b,.035,.03,m,ch=0)
    soot(s,m,(((.65,-1.2,.7),.9),),1.2,.8)
    s.block((-.45,1.50,.72),.36,.16,.48,m=m,size=1,rough=.006,k=2); decal(s,(0,-1.02,1.052),(1,0,0),(0,1,.155),.62,(0,3)); decal(s,(W+.025,.98,.66),(0,1,0),(0,0,1),.42,(0,3)); decal(s,(-W-.025,.98,.66),(0,-1,0),(0,0,1),.42,(0,3))
def _chute(s,R=3.4,lie=1,**o):
    """a supply parachute that has collapsed: lie=1 across the ground, 0 hung over a tree, to be stood at its foot"""
    n,k=(26,12) if s.full else (12,6)
    if lie:
        def f(u,v):
            a=u*2*math.pi; r=R*v*(1+.20*nz(math.cos(a)*1.2+s.off,math.sin(a)*1.2,1))*(1-.10*abs(math.sin(a*6))*v); x,y=math.cos(a)*r*1.35,math.sin(a)*r*.72; h=1.05*max(0,nz(x*.55+s.off,y*.55,2)+.36)+.20*abs(nz(x*1.5,y*1.5+s.off,5)); g=abs(math.sin(a*12))*.07*v; return V3((x,y,.02+(h+g)*(1-v**5)+.02))
        s.sheet('cloth/chute',f,n*2,k,1.5,rnd=.55,span=(R*6,R))
        for i in range(10): a=i*.23-.9; s.beam(f((a/6.283)%1,1),(R*1.35+2.6+.1*i,(i-5)*.12,.05),.012,.012,'cloth/cord',ch=0,segs=1,ends=False)
    else:
        for w in(1,-1):
            def f(u,v,w=w):
                a=u*2*math.pi; hang=v**.8; r=.30+R*.52*math.sin(min(1,v*1.25)*1.57)*(1+.28*nz(math.cos(a)*1.6+s.off,math.sin(a)*1.6,v*2)); fo=1+.17*math.sin(a*9+3*v)*v; drop=5.4*hang**1.5*(1+.42*nz(math.cos(a)*1.1,math.sin(a)*1.1,s.off)); return V3((math.cos(a)*r*fo+.5*v,math.sin(a)*r*fo*.8,-drop))
            s.sheet('cloth/chute',f,n+6,k,1.5,rnd=.5,span=(R*5,R*1.6),flip=w<0)
        for i in range(12): a=i*.5236; p=V3((math.cos(a)*1.4+.4,math.sin(a)*1.1,-4.4-(i%3)*.7)); s.beam(p,(.9,.2,-8.2),.012,.012,'cloth/cord',ch=0,segs=1,ends=False)
def _canister(s,**o):
    turned(s,[(0,-.72),(.20,-.72),(.23,-.68),(.235,.68),(.20,.72),(0,.72)],(0,0,0),CA,12,.8); [turned(s,[(.243,z),(.243,z+.05)],(0,0,0),'cloth/cord',12) for z in(-.45,-.02,.42)]; s.warp(lambda v:V3((v.x*(1+.06*nz(v.z*3,v.x*4,1)),v.z,v.y+.225+.0)))
def _grave(s,**o):
    f=lambda u,v:V3(((u-.5)*.95*(1-.1*nz(v*4,u*3,2)),(v-.5)*2.15,-.1+.40*math.sin(math.pi*u)**.7*math.sin(math.pi*min(1,max(0,v)))**.45*(1+.35*nz(u*3+s.off,v*7,3)))); s.sheet('mud/churned',f,8 if s.full else 4,14 if s.full else 6,1.4,flip=False,rnd=.5)
    h=lambda t:V3((.03*t,1.18+.05*t,-.3+1.30*t)); s.beam(h(0),h(1),.06,.035,TI,up=(0,1,0),ch=.004); s.beam(h(.78)+V3((-.30,-.03,.02)),h(.78)+V3((.30,-.03,-.02)),.07,.025,TI,up=(0,1,0),ch=.004); s.beam(h(.78)+V3((-.05,-.05,0)),h(.78)+V3((.05,-.05,0)),.04,.004,'iron/tin',up=(0,1,0),ch=0)
    with s.at((.03,1.225,.97),20): _helmet(s,sit=0)
def dome(s,prof,m,k,ov=(1,1.18),c=(0,0,0),inner=None):
    """a helmet: a turned shape drawn longer than it is wide, with a lining"""
    c=V3(c); k=k if s.full else 7
    for sg,mt in((1,m),(-1,inner or 'glass/dark')):
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            V=[];F=[];U=[]
            for i in range(k): a=2*math.pi*i/k; e=0 if sg>0 else .008; V+=[c+V3((math.cos(a)*(r0-e)*ov[0],math.sin(a)*(r0-e)*ov[1],z0-e)),c+V3((math.cos(a)*max(0,r1-e)*ov[0],math.sin(a)*max(0,r1-e)*ov[1],z1-e))]
            for i in range(k): j=(i+1)%k; f=(2*i,2*j,2*j+1,2*i+1); F.append(f if sg>0 else f[::-1]); u=[(i*.09,z0*2),((i+1)*.09,z0*2),((i+1)*.09,z1*2),(i*.09,z1*2)]; U+=u if sg>0 else u[::-1]
            s.add(mt,V,F,U,rnd=.45,N=None)
def _helmet(s,sit=1,**o): dome(s,[(.128,0),(.122,.012),(.117,.05),(.105,.10),(.078,.145),(.040,.166),(0,.172)],'iron/hat',16); s.full and s.beam((-.115,-.04,.0),(-.17,.06,-.05 if not sit else .006),.018,.003,'cloth/cord',ch=0)
def _steelhelm(s,**o): dome(s,[(.168,.0),(.138,.045),(.127,.066),(.123,.105),(.107,.155),(.079,.195),(.04,.216),(0,.221)],'iron/feld',16)
def rifle(s,L,stock,mag,m='timber/walnut'):
    """lying along y, butt at the back, right way up"""
    s.beam((0,.42,-.055),(0,.14,-.01),.042,.115,m,ch=.012,up=(0,0,1),taper=.62,segs=1); s.beam((0,.16,-.005),(0,-L*stock,.005),.042,.050,m,ch=.012,taper=.82,segs=1); tube(s,(0,.02,.030),(0,-L+.42,.034),.0105,'iron/gun',7); s.beam((0,.12,.030),(0,-.12,.032),.032,.034,'iron/gun',ch=.006); s.beam((0,.06,-.04),(0,.0,-.045),.012,.03,'iron/gun',ch=0)
    if mag: s.beam((.0,.10,.035),(.055,.10,.02),.012,.012,'iron/gun',ch=0); s.beam((0,-.02,-.035),(0,-.09,-.035),.022,.028,'iron/gun',ch=0)
    s.beam((0,-L+.50,.050),(0,-L+.48,.066),.006,.012,'iron/gun',ch=0)
def _garand(s,**o): rifle(s,1.10,.42,0)
def _kar(s,**o): rifle(s,1.11,.50,1)
def _marker(s,**o):
    """a rifle stuck in the ground by its muzzle, his helmet on the butt"""
    with s.at((0,0,0)): 
        q=S(s.t,3); q.lod=1; rifle(q,1.10,.42,0); R=Matrix.Rotation(math.radians(-86),3,'X')@Matrix.Rotation(math.radians(8),3,'Y')
        for m,G in q.g.items(): s.add(m,[R@V3(v)*1.0+V3((0,0,.58)) for v in G['V']],G['F'],G['U'],rnd=.5)
    with s.at((-.02,.06,.93),35): _helmet(s,sit=0)
    s.sheet('mud/churned',lambda u,v:V3((math.cos(u*6.283)*.26*v,math.sin(u*6.283)*.26*v,.07*(1-v**2)-.02)),8,3,1.4,flip=True,span=(1.6,.26))
def _crate(s,open=0,W=.47,D=.23,H=.20,**o):
    b=lambda a,c,w,h,up=(0,0,1):s.beam(a,c,w,h,TI,up=up,ch=.002 if s.pc else 0,segs=1)
    for y in(-D/2,D/2): [b((-W/2,y,z),(W/2,y,z),.018,H*.47,(0,0,1)) for z in(H*.25,H*.75)]
    for x in(-W/2+.01,W/2-.01): b((x,-D/2,H/2),(x,D/2,H/2),.02,H); b((x*1.05,-D*.35,H*.62),(x*1.05,D*.35,H*.62),.02,.04)
    b((-W/2,0,.012),(W/2,0,.012),D,.02); 
    if not open: [b((-W/2-.005,y,H+.008),(W/2+.005,y,H+.008),D*.32,.018) for y in(-D/3,0,D/3)]
    else: [b((-W/2+.1,D/2+.12+y*.4,.03+.02*(y>0)),(W/2+.13,D/2+.18+y*.6,.02),D*.32,.018) for y in(0,.16)]; [s.block((-W/2+.07+i*.085,(-.05 if j else .05),H*.55),.075,.09,H*.7,m='paper/card',size=.4,rough=0,k=1) for i in range(5) for j in(0,1) if (i,j) not in((1,0),(4,1))]
def _tin(s,open=0,**o):
    W,D,H=.095,.28,.175; s.block((0,0,H/2),W,D,H,m=OL,size=.5,rough=0,k=2); s.block((0,0,H+.004) if not open else (.085,0,H*.62),W*1.06 if not open else .018,D*1.03,.022 if not open else H*.6,m=OL,size=.5,rough=0,k=1); s.beam((0,-.06,H+.03),(0,.06,H+.03),.02,.006,OL,ch=0); open and s.block((0,0,H-.012),W*.8,D*.92,.02,m='cloth/belt',size=.12,rough=.002,k=1)
def _tubes(s,n=5,**o):
    q=s.p.random((n,3))
    for i in range(int(n)): x,z=((i*.105,.05) if i<3 else ((i-2.5)*.105,.14)); a=(q[i,0]-.5)*.25; tube(s,(x,-.29,z),(x+a*.3,.29,z),.047,'paper/card',9,size=.5); [tube(s,(x+a*.3*k,(-.29 if k<.5 else .25),z),(x+a*.3*k,(-.25 if k<.5 else .29),z),.050,OL,9,size=.5) for k in(0,1)]
def _jerry(s,**o): s.block((0,0,.235),.345,.165,.45,m=OL,size=.7,rough=.004,k=2); [s.beam((-.09,y,.485),(.11,y,.485),.016,.016,OL,ch=0) for y in(-.045,0,.045)]; tube(s,(-.13,0,.44),(-.155,0,.50),.028,OL,8); [s.beam((-.11,sg*.085,.09),(.11,sg*.085,.38),.02,.006,OL,up=(0,1,0),ch=0) for sg in(-1,1)]; [s.beam((.11,sg*.085,.09),(-.11,sg*.085,.38),.02,.006,OL,up=(0,1,0),ch=0) for sg in(-1,1)]
def _wicker(s,**o): 
    for i in range(3): tube(s,(i*.17,-.36,.085),(i*.17+.01*i,.36,.085),.080,'roof/thatch',9,size=.35); [tube(s,(i*.17+.01*i*k,-.37+.72*k,.085),(i*.17+.01*i*k,-.35+.72*k,.085),.086,'timber/brown',9,size=.6) for k in(0,1)]
def _wire(s,L=3.2,**o):
    """a stretched coil of barbed wire on two stakes"""
    n=int(L/.24)*8 if s.full else int(L/.3)*5; per=8 if s.full else 5; P=[]
    for i in range(n+1): a=i/per*2*math.pi; t=i/n; R=.36*(1+.10*nz(t*9+s.off,1,1)); P.append(V3((-L/2+L*t+.05*math.sin(a),math.cos(a)*R,max(.01,.36+math.sin(a)*R-.05*math.sin(t*math.pi)))))
    for a,b in zip(P,P[1:]): s.beam(a,b,.010,.010,'iron/wire',ch=0,segs=1,ends=False)
    if s.full:
        for i in range(2,len(P)-1,4): p=P[i]; s.beam(p-V3((.022,.0,.018)),p+V3((.022,.0,.018)),.006,.006,'iron/wire',ch=0,ends=False)
    for x in(-L*.36,L*.33): s.beam((x,0,-.3),(x+.05,.04,1.02),.05,.05,'timber/weathered',ch=.008)
def _enamel(s,cell=0,**o): s.beam((0,0,-.4),(0.05,.0,2.25),.075,.075,'timber/weathered',ch=.01); s.block((.05,-.05,1.95),.92,.012,.46,m='iron/tin',size=1,rough=0,k=1); decal(s,(.05,-.058,1.95),(1,0,0),(0,0,1),.90,(int(cell),0))
def _board(s,c=0,r=1,**o): [s.beam((x,0,-.35),(x*1.02,.02,1.22),.05,.04,TI,ch=0) for x in(-.30,.30)]; [s.beam((-.46,-.03,.86+.155*i),(.46,-.03,.86+.155*i),.15,.018,TI,up=(0,-1,0),ch=0) for i in range(3)]; decal(s,(0,-.042,1.015),(1,0,.02),(0,0,1),.90,(int(c),int(r)))
def _tele(s,**o): s.block((0,0,.11),.10,.19,.22,m='cloth/tilt',size=.5,rough=.004,k=2); s.beam((0,-.09,.245),(0,.09,.245),.045,.035,'glass/dark',ch=.01); [tube(s,(0,y,.255),(0,y,.215),.032,'glass/dark',8) for y in(-.09,.09)]; s.beam((.05,.03,.12),(.085,.03,.12),.012,.012,'iron/tin',ch=0); s.beam((-.05,-.08,.20),(-.10,.10,.02),.03,.004,'cloth/cord',ch=0)
def _reel(s,**o): [tube(s,(x,0,.19),(x+.012,0,.19),.19,OL,14,size=.6) for x in(-.13,.118)]; tube(s,(-.12,0,.19),(.12,0,.19),.135,'glass/dark',12,size=.2); [s.beam((x,0,.19),(x,.0,.40),.02,.02,OL,ch=0) for x in(-.16,.16)]; s.beam((-.16,0,.40),(.16,0,.40),.022,.022,OL,ch=0); P=[V3((.05,-.14,.12)),V3((.10,-.4,.012)),V3((.02,-.8,.012)),V3((.2,-1.3,.012))]; [s.beam(a,b,.007,.007,'glass/dark',ch=0,ends=False) for a,b in zip(P,P[1:])]
def _stove(s,**o): turned(s,[(0,.005),(.078,.005),(.078,.18),(.072,.18),(.070,.05),(0,.05)],(0,0,0),'iron/burnt',12,.4); [s.beam((math.cos(a)*.079,math.sin(a)*.079,.03),(math.cos(a)*.0795,math.sin(a)*.0795,.055),.022,.004,'glow/ember',up=(math.cos(a),math.sin(a),0),ch=0) for a in[i*1.047 for i in range(6)]]; turned(s,[(.068,.055),(0,.062)],(0,0,0),'glow/ember',10); turned(s,[(0,.185),(.055,.185),(.060,.27),(.054,.27),(.05,.20),(0,.20)],(0,0,0),'iron/tin',10,.4); s.beam((.058,0,.24),(.15,.02,.235),.018,.004,'iron/tin',ch=0)
def _halfshelter(s,W=2.3,**o):
    """a shelter half rigged low on two sticks, sagging under snow"""
    f=lambda u,v:V3(((u-.5)*W*(1+.06*math.sin(v*3)),-.75+1.65*v,(.98-.78*v**1.15)-.16*math.sin(math.pi*u)*math.sin(math.pi*min(1,v*1.05))-.035*abs(nz(u*5+s.off,v*4,2)))); n=(16,10) if s.pc else (8,5); s.sheet(CA,f,*n,1.6,rnd=.5); s.sheet(CA,lambda u,v:f(u,v)-V3((0,0,.006)),*n,1.6,rnd=.3,flip=True)
    for sg in(-1,1): s.beam((sg*(W/2-.03),-.75,-.3),(sg*(W/2),-.77,1.04),.035,.035,TI,ch=.006); s.beam((sg*W/2,-.77,1.0),(sg*(W/2+.45),-1.35,.0),.009,.009,'cloth/cord',ch=0,ends=False); s.beam((sg*(W/2),.90,.2),(sg*(W/2+.12),1.1,-.05),.03,.03,TI,ch=0)
def _cover(s,L=2.3,n=6,**o):
    """logs laid side by side with earth and boughs on top: half a roof for a hole"""
    from forge.assets.yard import log
    s.mo=0; q=s.p.random((int(n),3))
    for i in range(int(n)): R=.070+.022*q[i,0]; y=(i-(n-1)/2)*.165; log(s,(-L/2-.12*q[i,1],y+.02*q[i,2],R+.01),(L/2+.14*q[i,2],y,R+.015),R,q[i,1]*3,8 if s.pc else 6,bark='bark/fir')
    w=n*.165; f=lambda u,v:V3(((u-.5)*L*.86*(1-.12*nz(v*3,u*2,s.off)),(v-.5)*w*1.12,.13+.20*(math.sin(math.pi*u)*math.sin(math.pi*v))**.45*(1+.4*nz(u*6+s.off,v*4,3)))); s.sheet('mud/churned',f,12 if s.pc else 7,8 if s.pc else 5,1.4,rnd=.5)
def _kbox(s,**o): s.block((0,0,.024),.17,.09,.046,m='paper/card',size=.35,rough=.001,k=3)
def shoe(u,v):
    a=u*6.283; k=min(1,max(0,(v-.16)/.30)); k=k*k*(3-2*k); L=.142*(1-k)+.057*k; y=-.02*(1-k)+.050*k; toe=max(0,-math.sin(a))*(1-k); wr=.004*math.sin(v*38)*k; return V3((math.cos(a)*(.049-.006*k+wr),y+math.sin(a)*(L+wr),.022+.235*v*(1-.34*toe*min(1,v*6))))
def _boots(s,**o):
    for sg in(-1,1):
        with s.at((sg*.075,.03*sg,0),sg*9+4):
            s.block((0,-.02,.012),.095,.29,.024,m='glass/dark',size=.4,rough=.001,k=2); s.sheet('leather/boot',shoe,14,8,.4,span=(.5,.25)); s.sheet('leather/boot',lambda u,v:V3((math.cos(u*6.283)*(.043)*(1-.05*v),(.050+math.sin(u*6.283)*.056),.255-.05*v)),12,1,.4,flip=True,span=(.3,.05)); s.sheet('glass/dark',lambda u,v:V3((math.cos(u*6.283)*.040*v,.050+math.sin(u*6.283)*.05*v,.205)),10,1,.4,flip=True,span=(.3,.05))
def _letters(s,**o): [s.sheet('paper/white',lambda u,v,i=i:V3(((u-.5)*.13+.03*i,(v-.5)*.19+.02*i,.004+.004*i+.012*abs(u-.5)*(i==2))),3,2,.4) for i in range(3)]; s.beam((.02,-.09,.014),(.09,.03,.014),.006,.006,'timber/shutter',ch=0); s.block((.14,.05,.012),.05,.075,.02,m='leather/boot',size=.3,rough=0,k=1)
def _cards(s,**o): [s.beam((x,y-.04*math.cos(a),.003+.0012*i),(x+.04*math.sin(a),y+.045*math.cos(a),.003+.0012*i),.062,.0010,'paper/white',ch=0) for i,(x,y,a) in enumerate(((0,0,.2),(.10,.03,1.1),(-.09,.06,-.4),(.03,.13,.7),(-.06,-.08,2.),(.12,-.08,.1)))]; s.block((.0,-.17,.011),.06,.088,.020,m='paper/white',size=.3,rough=0,k=1)
def _basin(s,**o): dome(s,[(.128,.17),(.122,.158),(.117,.12),(.105,.07),(.078,.025),(.040,.004),(0,-.002)][::-1],OL,16,inner='iron/tin'); s.sheet('glass/ice',lambda u,v:V3((math.cos(u*6.283)*.108*v,math.sin(u*6.283)*.108*1.18*v,.10)),12,2,.5,flip=True,span=(.6,.1))
def _stretcher(s,**o): [s.beam((x,-1.12,.13),(x,1.12,.13),.035,.035,TI,ch=.004) for x in(-.27,.27)]; s.sheet(CA,lambda u,v:V3(((u-.5)*.54,-.92+1.84*v,.145-.035*math.sin(math.pi*u))),5,8,1.4); s.sheet(CA,lambda u,v:V3(((u-.5)*.54,-.92+1.84*v,.140-.035*math.sin(math.pi*u))),3,4,1.4,flip=True); [s.beam((x,y,.0),(x,y,.12),.03,.03,OL,ch=0) for x in(-.27,.27) for y in(-.75,.75)]; s.sheet('cloth/blood',lambda u,v:V3(((u-.45)*.34*math.sin(math.pi*min(.97,max(.03,v)))**.6*(1+.5*nz(v*5,1,1)),-.25+.5*v,.150-.035*math.sin(math.pi*(.5+(u-.45)*.55)))),4,4,.6)
def _plasma(s,**o): s.beam((0,0,-.3),(0,.02,1.15),.022,.022,TI,ch=0); turned(s,[(0,.86),(.022,.86),(.04,.90),(.04,1.05),(0,1.06)],(.05,0,0),'glass/plasma',10,.4); P=[V3((.05,0,.86)),V3((.09,-.05,.55)),V3((.16,-.14,.25)),V3((.3,-.25,.16))]; [s.beam(a,b,.007,.007,'cloth/blood',ch=0,ends=False) for a,b in zip(P,P[1:])]
def _can(s,**o): turned(s,[(0,.001),(.037,.001),(.037,.108),(.034,.108),(.033,.03),(0,.03)],(0,0,0),'iron/tin',10,.3); s.beam((-.03,.035,.108),(.0,.085,.13),.066,.002,'iron/tin',ch=0)
def _pack(s,**o): s.block((0,0,.17),.30,.17,.36,m=CA,size=.6,rough=.018,k=3); s.block((0,-.10,.15),.22,.07,.18,m=CA,size=.6,rough=.01,k=2); s.beam((-.16,0,.37),(.16,0,.37),.17,.12,'cloth/wool',ch=.03); [s.beam((x,-.12,.02),(x,-.10,.37),.022,.006,'cloth/cord',up=(0,1,0),ch=0) for x in(-.08,.08)]
def _sandbags(s,n=5,**o):
    for i in range(int(n)):
        r=i%3+(0 if i<3 else .5); x,z=(r-1)*.47,.075+(.14 if i>=3 else 0); a=(s.p.random()-.5)*.3; R=Matrix.Rotation(a,3,'Z'); c=V3((x,.05*(i%2),z)); f=lambda u,v,c=c,R=R,i=i:c+R@V3(((v-.5)*.50,math.cos(u*6.283)*.145*math.sin(math.pi*min(.97,max(.03,v)))**.32,math.sin(u*6.283)*.080*math.sin(math.pi*min(.97,max(.03,v)))**.32+.012*nz(u*3,v*5+i,2))); s.sheet('cloth/sack',f,10,7,.7,flip=False,span=(.7,.5))
def build(s,what='jeep',lod=1.,**o): s.lod=lod if s.t=='headset' else 1.; s.mo=0; s.bald=0; s.full=s.full or s.t=='hit'; globals()['_'+what](s,**o); shelve(s)
