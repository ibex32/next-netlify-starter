"""A knocked-out M4A3, December 1944. x: the tank's left is +x, y up, z forward. Parts: body, one road wheel, one track link; the game sets those two out."""
import sys; sys.path[:0]=['/home/claude/trench/guns']; from kit import *; import kit; from proplib import finish; import numpy as np, json
from shapely.geometry import MultiPoint
reset(); OBJ.clear(); S='steel'; O='od'; rng=np.random.default_rng(7); TAU=2*math.pi
def grid(P,mat,ang=50,thick=0,part='body',closed=False):
    P=np.asarray(P,float); m,n=P.shape[:2]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n if closed else n-1)]
    if closed: F+=[tuple(range(n))[::-1],tuple((m-1)*n+i for i in range(n))]
    o=new('grid',P.reshape(-1,3),F,mat,part,0,2,ang)
    if thick: q=o.modifiers.new('k','SOLIDIFY'); q.thickness=thick; q.offset=0; apply(o)
    return o
def since(n0,T): [o.data.transform(T) for o in OBJ[n0:]]
def bolts(L,r=.013,h=.010,ax='z',mat=O):
    for p in L: lathe([(-.002,r),(h,r),(h+.002,r*.8)],mat,at=p,axis=ax,n=6)
def weld(P,r=.007): sweep(P,r,O,n=5)
def tarp(x,y,z,L,r,ang=0,mat='canvas',straps=2,ax='x'):
    n0=len(OBJ); G=[]; m=15
    for j in range(m):
        t=j/(m-1)*2-1; row=[]; e=1-.45*max(0,abs(t)-.82)/.18; st=1-.13*max(math.exp(-((t-q)/.05)**2) for q in(-.5,.5))
        for i in range(18): a=i/18*TAU; rr=r*e*st*(1+.05*math.sin(a*3+t*4)+.035*math.sin(a*7-t*9)); row.append((t*L/2+.012*math.sin(a*2)*abs(t)**8,rr*math.sin(a)*.86,rr*math.cos(a)))
        G.append(row)
    grid(G,mat,60,closed=True)
    for q in(-.5,.5)[:straps]: sweep([(q*L/2,math.sin(a)*r*.80,math.cos(a)*r*.92) for a in np.linspace(0,TAU,17)[:-1]],.007,'strap',n=5,closed=True)
    since(n0,Matrix.Translation((x,y,z))@Matrix.Rotation(ang,4,'Y')); return n0
def can(x,y,z,r,rx=0):
    n0=len(OBJ); box(.16,.42,.34,0,.21,0,O,bev=.032)
    for s in(1,-1): [sweep([(s*.081,.06 if k else .33,-.11),(s*.081,.33 if k else .06,.11)],.007,O,n=5) for k in(0,1)]
    [box(.018,.028,.17,q,.455,0,O,bev=.006) for q in(-.045,0,.045)]; lathe([(0,.036),(.035,.036)],O,at=(0,.42,.125),axis='y',n=12); since(n0,Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Y')@Matrix.Rotation(rx,4,'X'))
# ================= hull =================
ext([(2.50,.47),(2.10,.43),(-2.30,.43),(-2.62,.60),(-2.80,1.10),(2.60,1.16)],1.64,O,bev=.012)
cutz=1.94; HP=[(2.64,1.13),(cutz,1.82),(-.95,1.82),(-2.86,1.70),(-2.93,1.52),(-2.93,1.07),(2.60,1.07)]
ext(HP,2.62,O,bev=.010)
for s in(1,-1):
    weld([(s*1.306,1.13,2.645),(s*1.306,1.823,cutz)]); weld([(s*1.306,1.823,cutz),(s*1.306,1.823,-.95),(s*1.306,1.703,-2.86)]); weld([(s*1.306,1.70,-2.862),(s*1.306,1.08,-2.932)])
    # the rail for the sand shields, bolted all along
    box(.030,.075,4.75,s*1.322,1.075,-.35,O,bev=.004); bolts([(s*1.337,1.075,z) for z in np.linspace(-2.6,1.9,27)],.011,.009,(s,0,0)); 
    # mudguards over the drive: pressed sheet, one of them bent
    b=1 if s<0 else 0; prof=[(2.02,1.115),(2.40,1.135),(2.66,1.13),(2.84,1.09),(2.97,1.00),(3.03,.89)]; G=[]
    for k,(z,y) in enumerate(prof):
        t=max(0,(z-2.66)/.37); G.append([(s*x,y+.012*math.sin((x-.83)/.48*math.pi)-b*t*.16*(x-.83)/.48+b*t*.05*math.sin(x*14),z-b*t*.07*(x-.83)/.48) for x in np.linspace(.83,1.30,7)]+[(s*1.312,y-.03-b*t*.17,z-b*t*.07)])
    grid(G,O,35,.007)
    # final drive housings
    lathe([(.76,.27),(.80,.33),(.86,.33),(.885,.30),(.90,.18)],O,at=(0,.715,2.47),axis=(s,0,0),n=32); a=np.linspace(0,TAU,17)[:-1]; bolts([(s*.862,.715+.305*math.sin(t),2.47+.305*math.cos(t)) for t in a],.012,.012,(s,0,0))
# the nose: one casting, bolted to the hull along its lip
NP=[(2.60,1.15),(2.70,1.145),(2.82,1.09),(2.905,.99),(2.945,.86),(2.93,.72),(2.86,.59),(2.74,.50),(2.56,.455),(2.40,.45)]
G=[]
for x in np.linspace(-1,1,25):
    e=max(0,(abs(x)-.80)/.20); G.append([(x*.845,y+(.80-y)*e*e*.16,z-(z-2.40)*e*e*.20-.03*(1-abs(x))**2*(1 if .6<y<1.05 else 0)) for z,y in NP])
grid(G,'cast',60); box(1.66,.055,.05,0,1.165,2.655,O,bev=.010,rot=(.5,0,0)); bolts([(x,1.185,2.672) for x in np.linspace(-.78,.78,21)],.014,.016,(0,.75,.66))
for s in(1,-1):
    for z0,y0,d in((2.90,.66,1),(-2.72,.72,-1)):
        ext([(z0-.05*d,y0-.06),(z0+.07*d,y0-.045),(z0+.10*d,y0),(z0+.07*d,y0+.045),(z0-.05*d,y0+.06)],.035,O,x=s*.55-.035,bev=.006); ext([(z0-.05*d,y0-.06),(z0+.07*d,y0-.045),(z0+.10*d,y0),(z0+.07*d,y0+.045),(z0-.05*d,y0+.06)],.035,O,x=s*.55+.035,bev=.006)
        sweep([(s*.55-.058,y0,z0+.055*d),(s*.55-.062,y0-.09,z0+.09*d),(s*.55-.03,y0-.15,z0+.105*d),(s*.55+.03,y0-.15,z0+.105*d),(s*.55+.062,y0-.09,z0+.09*d),(s*.55+.058,y0,z0+.055*d)],.017,S,n=8); lathe([(-.085,.016),(.085,.016)],S,at=(s*.55,y0,z0+.055*d),axis='x',n=8)
# the glacis: 47 degrees back
gn=(0,.713,.701); gy=lambda z:1.13+(2.64-z)*.985; on=lambda x,z,h=0:(x,gy(z)+gn[1]*h,z+gn[2]*h); GA=math.atan2(.70,.69)
lathe([(-.02,.17),(.012,.165),(.05,.135),(.075,.09)],'cast',at=on(-.62,2.27),axis=gn,n=26); lathe([(.03,.075),(.075,.066),(.10,.03)],S,at=on(-.62,2.27),axis=gn,n=18); lathe([(0,.022),(.20,.022),(.21,.013),(.30,.013)],S,at=on(-.62,2.27,.09),axis=(0,.12,1),n=10)   # bow gun in its ball
for s in(1,-1):
    x=s*1.03; p=on(x,2.42,.10); lathe([(-.09,.03),(-.05,.070),(.03,.082),(.045,.076)],O,at=p,axis=(0,.0,1),n=20); lathe([(.040,.074),(.056,.05),(.062,.01)],'glass',at=p,axis=(0,0,1),n=18); lathe([(0,.018),(.09,.018)],O,at=on(x,2.42,0),axis=gn,n=8)
    q=[on(x-.13,2.55,0),on(x-.13,2.55,.13),on(x-.12,2.47,.22),on(x-.10,2.33,.22),on(x-.10,2.26,.0)]; [sweep([(px+d,py,pz) for px,py,pz in q],.010,O,n=6,round_=12) for d in(0,.26)]; [sweep([on(x-.13,2.54,h),on(x+.13,2.54,h)],.009,O,n=6) for h in(.09,.17)]
    sweep([on(s*.98,2.02,0),on(s*.98,2.02,.05),on(s*.98,2.08,.075),on(s*.98,2.14,.05),on(s*.98,2.14,0)],.014,O,n=7)
LX=[-.24,-.075,.09,.255,.42,.585]     # spare links, wired on
def link(T,part='body',mat=S,mt=None):
    n0=len(OBJ); mt=mt or mat; box(.352,.046,.118,0,0,0,mt,part,bev=.007)
    for sx in(1,-1): ext([(-.052,-.022),(.020,-.022),(.052,.0),(.052,-.040),(.020,-.046),(-.052,-.046)],.012,mt,part,x=sx*.10) if 0 else None; box(.19,.018,.030,sx*.080,-.030,.006,mt,part,bev=.004,rot=(0,sx*.42,0)); box(.044,.052,.128,sx*.198,0,.076,mat,part,bev=.010); ext([(.030,.02),(.122,.02),(.095,.092),(.058,.092)],.018,mat,part,x=sx*.206,bev=.004); lathe([(-.016,.017),(.016,.017)],mat,part,at=(sx*.224,0,0),axis='x',n=8)
    if T is not None: since(n0,T)
for x in LX: link(Matrix.Translation(on(x,2.40+.0*x,.045))@Matrix.Rotation(-GA+math.pi,4,'X')@Matrix.Rotation(math.pi/2+rng.normal(0,.03),4,'Y'),mat=S)
sweep([on(-.36,2.40,.10),on(.10,2.40,.115),on(.70,2.40,.10)],.006,S,n=5)
# the roof: two drivers' hatches (one thrown open), periscopes, the ventilator
for s in(1,-1):
    X=s*.60; Z=1.50; T=Matrix.Translation((X,1.822,Z)); ov=[(.30*math.cos(a)*(1+.10*abs(math.sin(a))),.225*math.sin(a)) for a in np.linspace(0,TAU,29)[:-1]]
    n0=len(OBJ); V=[(a,h,b) for h,k in((0,1.0),(.030,1.0),(.045,.93)) for a,b in[(p*k,q*k) for p,q in ov]]; n=len(ov); F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[tuple(range(n))[::-1],tuple(2*n+i for i in range(n))]; new('hatch',V,F,'cast','body',.004,2,40); lathe([(.04,.075),(.075,.07),(.082,.05)],O,at=(0,0,.03),axis='y',n=16); box(.11,.05,.05,0,.095,.03,O,bev=.008); sweep([(-.10,.045,-.12),(-.10,.08,-.12),(.02,.08,-.12),(.02,.045,-.12)],.008,S,n=6)
    if s>0: since(n0,T)
    else: since(n0,Matrix.Translation((X-.36,1.98,Z-.02))@Matrix.Rotation(1.95,4,'Z')); lathe([(-.002,.27),(.006,.27)],'black',at=(X,1.822,Z),axis='y',n=28)
    sweep([(X+.33*math.cos(a),1.835,Z+.25*math.sin(a)) for a in np.linspace(0,TAU,29)[:-1]],.012,O,n=6,closed=True)
lathe([(0,.15),(.03,.15),(.05,.17),(.075,.165),(.10,.11),(.108,.02)],'cast',at=(0,1.82,1.70),axis='y',n=26)
# engine deck: two long grilles on hinges, fuel caps, lifting eyes
DA=math.atan2(.12,1.91); dk=lambda x,z,h=0:(x,1.82-(max(0,-.95-z))*.0628+h,z)
for s in(1,-1):
    z0,z1=-1.18,-2.52; zc=(z0+z1)/2; L=z0-z1; cx=s*.335
    for q in(-.29,.29): box(.05,.045,L,*dk(cx+q,zc,.014),O,bev=.006,rot=(DA*-1,0,0))
    for z in(z0-.025,zc,z1+.025): box(.60,.045,.05,*dk(cx,z,.014),O,bev=.006,rot=(-DA,0,0))
    for q in np.linspace(-.25,.25,13): box(.014,.030,L-.06,*dk(cx+q,zc,.008),O,bev=0,rot=(-DA,0,.35*s))
    [lathe([(-.05,.016),(.05,.016)],O,at=dk(s*.655,z,.030),axis='z',n=8) for z in(z0-.2,z1+.2)]; box(.56,.004,L-.08,*dk(cx,zc,-.001),'black',bev=0,rot=(-DA,0,0))
    for z,r in((-1.05,.085),(-1.35,.075)): lathe([(0,r),(.022,r),(.032,r*.8)],O,at=dk(s*.98,z),axis='y',n=20); box(r*1.5,.018,.02,*dk(s*.98,z,.036),O,bev=.004)
    for z in(-.80,-2.72): x=s*1.18; y=dk(x,z)[1]; sweep([(x,y,z-.05),(x,y+.06,z-.045),(x,y+.08,z),(x,y+.06,z+.045),(x,y,z+.05)],.013,O,n=7)
box(1.30,.03,.16,*dk(0,-1.08,.010),O,bev=.006)
# the stern: exhaust louvres, doors, a pintle, tail lamps in their cages
for k in range(6): box(1.18,.018,.10,0,1.02-k*.052,-2.83+k*.022,O,bev=.003,rot=(.75,0,0))
box(.52,.36,.02,-.29,1.36,-2.94,O,bev=.006); box(.52,.36,.02,.29,1.36,-2.94,O,bev=.006); [lathe([(-.05,.014),(.05,.014)],O,at=(s*.555,y,-2.955),axis='y',n=8) for s in(1,-1) for y in(1.24,1.48)]; [sweep([(s*.08,1.36,-2.95),(s*.08,1.36,-2.985),(s*.17,1.36,-2.985),(s*.17,1.36,-2.95)],.009,S,n=6) for s in(1,-1)]
lathe([(0,.05),(.05,.045),(.06,.03),(.16,.03)],S,at=(0,.70,-2.70),axis=(0,0,-1),n=14); sweep([(0,.76,-2.86),(0,.70,-2.92),(0,.64,-2.87),(0,.66,-2.82)],.018,S,n=8)
for s in(1,-1): lathe([(0,.038),(.05,.038),(.055,.03)],O,at=(s*1.12,1.52,-2.93),axis=(0,0,-1),n=14); lathe([(.05,.028),(.058,.02)],'lamp',at=(s*1.12,1.52,-2.93),axis=(0,0,-1),n=10); sweep([(s*1.03,1.46,-2.93),(s*1.03,1.46,-3.02),(s*1.21,1.46,-3.02),(s*1.21,1.46,-2.93)],.007,O,n=5); sweep([(s*1.12,1.44,-2.93),(s*1.12,1.44,-3.02),(s*1.12,1.60,-3.02),(s*1.12,1.60,-2.93)],.007,O,n=5)
# tools and a tow cable down the left side
z=np.linspace(-2.2,1.55,30); sweep([(1.324,1.665-.018*math.sin((q+2.2)/3.75*math.pi*3)**2,q) for q in z],.011,S,n=7); [box(.03,.05,.03,1.32,1.665,q,O,bev=.004) for q in(-.95,.30)]; [sweep([(1.33,1.67+.0+.055*math.cos(a)-.05,(1.62 if e>0 else -2.27)+.055*math.sin(a)) for a in np.linspace(0,TAU,13)[:-1]],.014,S,n=6,closed=True) for e in(1,-1)]
def rod(a,b,r,m): sweep([a,b],r,m,n=8)
rod(dk(.80,-1.65,.04),dk(.80,-2.62,.04),.016,'plank'); box(.17,.012,.26,*dk(.80,-1.52,.035),S,bev=.004); rod(dk(-.78,-1.5,.04),dk(-.78,-2.45,.04),.017,'plank'); ext([(-1.60,-.02),(-1.44,-.035),(-1.44,.035),(-1.60,.02)],.03,S,bev=.004) if 0 else None; box(.20,.03,.09,*dk(-.84,-1.52,.04),S,bev=.01); rod(dk(1.08,-1.65,.03),dk(1.10,-2.70,.03),.013,S)
# what the crew hung on it
tarp(*dk(-.22,-2.62,.13),1.25,.125,.06); tarp(*dk(.10,-2.66,.31),.80,.10,.03); tarp(*dk(.42,-2.50,.12),.70,.10,.12,'blanket')
can(*dk(-1.10,-2.30,.0),.04); can(*dk(-1.10,-1.88,.0),-.06); box(.36,.22,.48,*dk(-1.08,-1.36,.11),'plank',bev=.006); [box(.375,.035,.02,*dk(-1.08,-1.36+q,.11+h),'plank',bev=.003) for q in(-.245,.245) for h in(-.07,.07)]
# ================= running gear =================
def gear(cz,cy,r,s,teeth=13):
    for dx in(-.150,.150):
        pts=[]
        for k in range(teeth):
            for f,rr in((-.30,r-.055),(-.14,r-.048),(-.07,r+.012),(.07,r+.012),(.14,r-.048),(.30,r-.055)): a=(k+f)/teeth*TAU; pts.append((cz+rr*math.cos(a),cy+rr*math.sin(a)))
        hl=[[(cz+.155*math.cos(b)+.032*math.cos(a),cy+.155*math.sin(b)+.032*math.sin(a)) for a in np.linspace(0,TAU,9)[:-1]] for b in np.linspace(0,TAU,7)[:-1]]; ext(pts,.030,S,x=s*(1.055+dx),bev=.004,holes=hl if dx>0 else ())
    lathe([(.90,.17),(.93,.20),(1.17,.20),(1.19,.15),(1.24,.13),(1.255,.10),(1.262,.03)],S,at=(0,cy,cz),axis=(s,0,0),n=26); bolts([(s*1.222,cy+.215*math.sin(a),cz+.215*math.cos(a)) for a in np.linspace(0,TAU,14)[:-1]],.012,.012,(s,0,0),S)
SPR=(2.47,.715,.325); IDL=(-2.42,.60,.285); WZ=[c+d for c in(1.47,0,-1.47) for d in(.345,-.345)]; WR=.254
for s in(1,-1):
    gear(*SPR,s)
    for dx in(-.10,.10): lathe([(dx-.035,.235),(dx-.035,.275),(dx+.035,.275),(dx+.035,.235)],S,at=(s*1.055,IDL[1],IDL[0]),axis='x',n=30,cap=False)
    for a in np.linspace(0,TAU,7)[:-1]: box(.035,.19,.055,s*1.155,IDL[1]+.155*math.sin(a),IDL[0]+.155*math.cos(a),S,bev=.008,rot=(math.pi/2-a,0,0)); 
    lathe([(.84,.06),(1.12,.075),(1.19,.07),(1.205,.045)],S,at=(0,IDL[1],IDL[0]),axis=(s,0,0),n=18); box(.10,.16,.36,s*.86,IDL[1]+.02,IDL[0]+.14,S,bev=.02)
    for c in(1.47,0,-1.47):
        P=lambda L:[(c+a,b) for a,b in L]
        ext(P([(-.17,.90),(.17,.90),(.215,.80),(.225,.60),(.14,.47),(-.14,.47),(-.225,.60),(-.215,.80)]),.31,S,x=s*1.00,bev=.022); ext(P([(-.135,.855),(.135,.855),(.165,.62),(.10,.52),(-.10,.52),(-.165,.62)]),.02,S,x=s*1.163,bev=.008); bolts([(s*1.173,b,c+a) for a,b in((-.12,.82),(.12,.82),(-.14,.66),(.14,.66),(-.08,.54),(.08,.54))],.015,.014,(s,0,0),S)
        for d in(1,-1):
            for X in(1.205,.905): ext(P([(d*.03,.575),(d*.12,.585),(d*.35,.335),(d*.40,.29),(d*.40,.225),(d*.35,.195),(d*.29,.225),(d*.03,.485)]),.034,S,x=s*X,bev=.010)
            lathe([(-.02,.052),(.012,.052),(.028,.038),(.034,.012)],S,at=(s*1.222,.254,c+d*.345),axis=(s,0,0),n=16); box(.30,.10,.10,s*1.055,.44,c+d*.17,S,bev=.02)
        strap([(s*1.055,.955-.035*(abs(a)/.23)**2.5,c+a) for a in np.linspace(-.23,.23,9)],.17,.022,S); box(.10,.07,.12,s*1.05,.915,c,S,bev=.01)
        lathe([(-.10,.075),(-.095,.092),(.095,.092),(.10,.075)],S,at=(s*1.055,.845,c-.335),axis='x',n=20); ext(P([(-.17,.80),(-.36,.88),(-.38,.82),(-.33,.79),(-.17,.70)]),.03,S,x=s*1.185,bev=.008)
# one road wheel: pressed disc with ribs, its rubber scorched
lathe([(-.112,.205),(-.114,.238),(-.100,.252),(.100,.252),(.114,.238),(.112,.205)],'rubber','wheel',axis='x',n=36,cap=False); lathe([(.110,.206),(.098,.196),(.060,.186),(.040,.150),(.052,.085),(.088,.070),(.092,.048),(.115,.044),(.118,.010)],S,'wheel',axis='x',n=36,cap=False); lathe([(-.110,.206),(-.06,.18),(-.05,.05),(-.05,.005)],S,'wheel',axis='x',n=24,cap=False)
for k in range(6): a=(k+.5)/6*TAU; box(.040,.105,.020,.066,.133*math.sin(a),.133*math.cos(a),S,'wheel',bev=.004,rot=(math.pi/2-a,0,0)); a=k/6*TAU; lathe([(.05,.013),(.066,.013)],S,'wheel',at=(0,.108*math.sin(a),.108*math.cos(a)),axis='x',n=6)
lathe([(.118,.010),(.126,.008)],S,'wheel',axis='x',n=8)
link(None,'link',S,'pad')
# ---- where every link lies
def belt(sag=True):
    C_=[(z,WR,WR) for z in(WZ[0],WZ[-1])]+[SPR,IDL]; H=np.array(MultiPoint([(z+(r+.026)*math.cos(a),y+(r+.026)*math.sin(a)) for z,y,r in C_ for a in np.linspace(0,TAU,181)[:-1]]).convex_hull.exterior.coords); H=H[::-1] if MultiPoint(H).convex_hull.exterior.is_ccw!=True else H; return H
def resample(H,p,closed=True):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]; n=int(round(d[-1]/p)) if closed else int(d[-1]/p); t=np.linspace(0,d[-1],n+1)[:-1] if closed else np.arange(n)*p; return np.c_[np.interp(t,d,H[:,0]),np.interp(t,d,H[:,1])]
H=belt(); top=H[:,1]>.80; roll=[1.47-.335,-.335,-1.47-.335]
def droop(H):
    H=H.copy(); K=sorted([SPR[0]-.02]+roll+[c for c in(1.47,0,-1.47)]+[IDL[0]+.02])
    for k in range(len(H)):
        z,y=H[k]
        if y>.80 and IDL[0]<z<SPR[0]:
            yl=np.interp(z,[IDL[0],-1.8,-1.47,0,1.47,1.8,SPR[0]],[IDL[1]+IDL[2]+.02,.955,.985,.985,.985,.985,SPR[1]+SPR[2]+.02]); i=np.searchsorted(K,z); a,b=K[max(i-1,0)],K[min(i,len(K)-1)]; u=(z-a)/max(b-a,.01); H[k,1]=yl-.10*(b-a)*4*u*(1-u)*.35
    return H
dense=resample(H,.02); dense=droop(np.r_[dense,dense[:1]]); L1=resample(dense,.1524)
LK=[]
def put_links(L,s,closed=True,x=1.055,wig=None):
    n=len(L)
    for i in range(n if closed else n-1):
        a,b=L[i],L[(i+1)%n]; t=math.atan2(b[1]-a[1],b[0]-a[0]); LK.append([round(s*x+(wig[i] if wig is not None else 0),4),round(float(a[1]),4),round(float(a[0]),4),round(t,4)])
put_links(L1,1)
# the right-hand track let go: it runs out on the ground ahead, and its top end has fallen off the rollers
i0=int(np.argmin(np.abs(dense[:,0]-1.9)+np.abs(dense[:,1]-.03)*4)); D=np.roll(dense[:-1],-i0,axis=0)
if D[8,0]>D[0,0]: D=np.roll(D[::-1],1,axis=0)       # backwards along the ground, round the idler, forwards over the top
k=np.argmax((D[:,1]>.8)&(D[:,0]>.95)&(np.arange(len(D))>200)); D=D[:k]; e=D[-1]; fall=[(e[0]+.10,e[1]-.02),(e[0]+.19,e[1]-.09),(e[0]+.235,e[1]-.20),(e[0]+.25,e[1]-.34)]; lead=[(z,.026+.012*math.sin(z*5)) for z in np.arange(4.15,D[0,0]+.02,-.03)]
L2=resample(np.r_[np.array(lead),D,np.array(fall)],.1524,False); put_links(L2,-1,False,wig=np.array([-.16*max(0,(p[0]-2.1)/2)**1.6 if p[1]<.1 else 0 for p in L2]))
print('links',len(LK),'wheels',len(WZ)*2)
json.dump(dict(links=LK,wheels=[[s*1.055,WR,z,s] for s in(1,-1) for z in WZ]),open('/tmp/sherman_parts.json','w'))
# ================= turret: a casting, turned a little, the gun fallen =================
n0=len(OBJ); G=[]; LV=[(1.835,.80,.86,-.84,2.2),(1.89,.86,.93,-.93,2.3),(1.955,.945,1.03,-1.16,2.45),(2.06,.985,1.06,-1.42,2.6),(2.20,.975,1.03,-1.47,2.6),(2.34,.925,.955,-1.42,2.55),(2.45,.875,.88,-1.34,2.5),(2.53,.80,.77,-1.22,2.45),(2.575,.70,.62,-1.06,2.4),(2.592,.50,.40,-.76,2.3),(2.590,.12,.0,-.30,2)]; nn=56
for y,w,f,r,p in LV:
    row=[]
    for i in range(nn):
        a=i/nn*TAU; c,s_=math.cos(a),math.sin(a); X=w*math.copysign(abs(c)**(2/p),c); u=math.copysign(abs(s_)**(2/p),s_); Z=u*(f if u>0 else -r); X*=1-.20*max(0,-u)**2-.10*max(0,u)**2.5; row.append((X,y,Z))
    G.append(row)
grid(G,'cast',60,closed=True); lathe([(1.80,.90),(1.845,.90),(1.850,.84)],O,axis='y',n=48)
# gun shield, rotor, the 75 with its nose down
G=[]
for v in np.linspace(-1,1,11):
    y=2.215+v*.275; z=1.215-.11*abs(v)**2.2; row=[(q*.64,y,z-.20*max(0,abs(q)-.55)**1.5) for q in np.linspace(-1,1,17)]; row=[(-.655,y,z-.20)]+row+[(.655,y,z-.20)]; G.append(row)
grid(G,'cast',50,.05); box(1.18,.46,.20,0,2.215,1.03,'cast',bev=.05); bolts([(x,y,1.19) for x in(-.52,.52) for y in(2.06,2.37)],.018,.02,(0,0,1))
DR=.115; T=Matrix.Translation((0,2.215,1.12))@Matrix.Rotation(DR,4,'X'); n1=len(OBJ); lathe([(-.05,.185),(.10,.185),(.17,.165),(.23,.125),(.30,.108),(.46,.102),(.48,.086)],'cast',n=30); lathe([(.44,.086),(.90,.079),(1.88,.0605),(1.98,.0605),(1.99,.057)],O,n=26); lathe([(1.99,.057),(1.985,.0385),(1.70,.037)],'black',n=20,cap=False); lathe([(.05,.03),(.16,.03),(.165,.016),(.30,.016)],S,at=(-.30,.03,0),n=12); lathe([(.05,.035),(.12,.035)],'black',at=(.33,.05,0),n=12); since(n1,T)
# cupola with split doors, the big machine gun behind it
cx,cz=-.40,-.22; lathe([(0,.40),(.05,.395),(.10,.37),(.105,.31),(.02,.30)],'cast',at=(cx,2.565,cz),axis='y',n=36,cap=False); lathe([(0,.30),(.004,.30)],'black',at=(cx,2.572,cz),axis='y',n=30)
def half(sg,T):
    n2=len(OBJ); pts=[(.30*math.cos(a),.30*math.sin(a)*sg) for a in np.linspace(0,math.pi,17)]; ext([(a,b) for a,b in pts],.028,O,bev=.005); sweep([(.02,.10*sg,-.06),(.05,.10*sg,-.06),(.05,.10*sg,.06),(.02,.10*sg,.06)],.008,S,n=6); since(n2,T)
half(1,Matrix.Translation((cx+.31,2.665,cz))@Matrix.Rotation(-.25,4,'Z')); half(-1,Matrix.Translation((cx-.31,2.665,cz))@Matrix.Rotation(math.pi/2-1.15,4,'Z'))
ov=[(.27*math.cos(a),.19*math.sin(a)) for a in np.linspace(0,TAU,25)[:-1]]; V=[(a*k,h,b*k) for h,k in((0,1),(.030,1),(.042,.9)) for a,b in ov]; n=24; o=new('lh',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[tuple(range(n))[::-1],tuple(2*n+i for i in range(n))],O,'body',0,2,40); o.data.transform(Matrix.Translation((.42,2.572,-.12)))
for x,z in((.38,.30),(-.38,.36)): lathe([(0,.075),(.03,.072),(.036,.05)],O,at=(x,2.565,z),axis='y',n=16); box(.12,.055,.055,x,2.62,z,O,bev=.008); box(.10,.034,.004,x,2.622,z+.029,'glass',bev=0)
lathe([(0,.14),(.03,.14),(.05,.16),(.075,.155),(.10,.10),(.107,.02)],'cast',at=(.10,2.55,-.88),axis='y',n=24)
for x,z,yy in((.60,.55,2.50),(-.60,.55,2.50),(0,-1.36,2.40)): sweep([(x-.05,yy,z),(x-.045,yy+.07,z),(x,yy+.09,z),(x+.045,yy+.07,z),(x+.05,yy,z)],.014,O,n=7)
lathe([(0,.045),(.05,.04),(.07,.022),(.12,.014)],O,at=(.42,2.50,-1.02),axis='y',n=12); sweep([(.42,2.6,-1.02),(.43,3.1,-1.08),(.47,3.6,-1.22),(.53,4.05,-1.44)],.0055,S,n=5)
G=[[(.985+.0-.012*abs(b)**4+t,2.17+b*.10,-.62+a*.13) for a in np.linspace(-1,1,7)] for t in(.0,) for b in np.linspace(-1,1,7)]; grid(G,'cast',50,.05); lathe([(-.09,.014),(.09,.014)],O,at=(1.01,2.285,-.62),axis='z',n=8)
# the fifty on its post
n1=len(OBJ); lathe([(0,.03),(.16,.026),(.18,.035),(.21,.035)],S,axis='y',n=12); box(.075,.13,.40,0,.275,-.05,'gun',bev=.006); box(.055,.055,.12,0,.30,-.29,'gun',bev=.008); [sweep([(q,.31,-.33),(q,.31,-.40),(q*1.1,.24,-.41)],.010,'gun',n=6) for q in(-.035,.035)]; lathe([(.15,.031),(.45,.031),(.455,.020),(1.12,.017),(1.13,.022),(1.18,.022),(1.185,.012)],'gun',at=(0,.285,0),axis='z',n=14)
for k in range(5): [lathe([(0,.009),(.033,.009)],'black',at=(0,.285,.19+k*.055),axis=(math.cos(a),math.sin(a),0),n=6) for a in np.linspace(0,TAU,7)[:-1]]
box(.13,.19,.29,.125,.26,-.02,O,bev=.008); box(.04,.05,.05,-.05,.30,-.10,'gun',bev=.006); since(n1,Matrix.Translation((-.02,2.60,-.55))@Matrix.Rotation(2.5,4,'Y')@Matrix.Rotation(-.16,4,'X'))
# packs and a net hung on the bustle
for x,z,r_,sz,mt in((-.42,-1.50,.05,1,'canvas'),(-.05,-1.56,-.04,.92,'pack'),(.33,-1.52,-.10,1.05,'canvas')):
    n1=len(OBJ); G=[]
    for t in np.linspace(-1,1,9): k=1-.25*abs(t)**6; G.append([(.155*sz*k*math.copysign(abs(math.cos(a))**.55,math.cos(a)),t*.17*sz-.02*abs(math.sin(a))*(t<0),.075*sz*k*(1+.12*math.sin(a*3+t*3))*math.copysign(abs(math.sin(a))**.6,math.sin(a))) for a in np.linspace(0,TAU,21)[:-1]])
    grid(G,mt,60,closed=True); box(.27*sz,.18*sz,.018,0,.07*sz,-.082*sz,mt,bev=.008); [box(.022,.20,.008,q,.03,-.095*sz,'strap',bev=0) for q in(-.07,.07)]; sweep([(-.06,.17*sz,.0),(-.03,.30,.05),(.03,.30,.05),(.06,.17*sz,.0)],.008,'strap',n=5); since(n1,Matrix.Translation((x,2.10,z))@Matrix.Rotation(r_*2,4,'Y')@Matrix.Rotation(r_,4,'Z'))
tarp(1.03,2.36,.10,1.0,.105,math.pi/2-.12,'net',2); sweep([(1.02,2.52,.42),(1.12,2.36,.42),(1.02,2.24,.42)],.007,'strap',n=5)
since(n0,Matrix.Translation((0,0,.30))@Matrix.Rotation(.30,4,'Y'))
# a door blown off and a helmet lie by it: nothing more, the game adds the rest
MT=['od','steel','black','canvas','plank','strap','cast','glass','lamp','blanket','rubber','pad','gun','pack','net']
print('pieces',len(OBJ),'tris',sum(len(o.data.polygons) for o in OBJ)); 
if __name__=='__main__': finish('sherman',MT,2048,aodist=.7,rays=40,ground=0.0,margin=.0014,keep=('canvas','net','rubber'),estep=.012,partn=('body','wheel','link'),dens=dict(wheel=1.25,link=1.5,steel=.72,cast=1.1,strap=.7))
