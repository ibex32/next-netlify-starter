"""A knocked-out M4A1, the round one: its upper hull is a single casting. Proportions read off photographs of Michael at Bovington and the tank at La Roche. December 1944. x: the tank's left is +x, y up, z forward. Parts: body, one road wheel, one track link; the game sets those two out."""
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
# ================= hull: one great casting, no flat on it anywhere =================
ext([(2.50,.47),(2.10,.43),(-2.30,.43),(-2.58,.58),(-2.62,1.12),(2.60,1.16)],1.64,O,bev=.012)
# level by level: height, half width, how far forward, how far back
HL=np.array([(1.065,1.300,2.600,-2.900),(1.085,1.312,2.600,-2.925),(1.18,1.316,2.540,-2.945),(1.30,1.310,2.420,-2.945),(1.42,1.286,2.270,-2.920),(1.52,1.246,2.120,-2.870),(1.61,1.186,1.955,-2.780),(1.68,1.110,1.795,-2.640),(1.735,1.010,1.625,-2.430),(1.78,.885,1.430,-2.130),(1.812,.740,1.200,-1.760),(1.835,.560,.900,-1.320),(1.848,.340,.540,-.800),(1.852,.080,.120,-.200)])
ZF,ZR,PF,PR=.95,-1.55,2.55,2.9
def lev(y): return [np.interp(y,HL[:,0],HL[:,k]) for k in(1,2,3)]
def outl(y,a):
    w,f,r=lev(y); zf=min(ZF,f*.40); zr=max(ZR,r*.55); c,s_=math.cos(a),math.sin(a); p=PF if s_>=0 else PR; return (w*math.copysign(abs(c)**(2/p),c), (zf+(f-zf)*abs(s_)**(2/p)) if s_>=0 else (zr+(r-zr)*abs(s_)**(2/p)))
def ins(x,z,y):
    w,f,r=lev(y); zf=min(ZF,f*.40); zr=max(ZR,r*.55)
    if z>zf: return (abs(x)/w)**PF+((z-zf)/(f-zf))**PF<1
    if z<zr: return (abs(x)/w)**PR+((zr-z)/(zr-r))**PR<1
    return abs(x)<w
def top_(x,z):
    a,b=1.065,1.852
    if not ins(x,z,a): return a
    for _ in range(22): m=(a+b)/2; a,b=(m,b) if ins(x,z,m) else (a,m)
    return a
def nrm(x,z,e=.02): return Vector((top_(x-e,z)-top_(x+e,z),2*e,top_(x,z-e)-top_(x,z+e))).normalized()
dk=lambda x,z,h=0:tuple(Vector((x,top_(x,z),z))+nrm(x,z)*h)
AN=np.r_[np.linspace(0,math.pi,45),np.linspace(math.pi,TAU,45)[1:-1]]; G=[]
ys=np.unique(np.r_[HL[:,0],(HL[1:,0]+HL[:-1,0])/2])
for y in ys:
    row=[(*outl(y,a),) for a in AN]; F=[k for k in range(len(row)) if AN[k]<=math.pi]; full=[]
    for k,(x,z) in enumerate(row): full.append((x,y,z))
    # straight sides between the curved ends
    full=full[:45]+[(-lev(y)[0],y,z) for z in np.linspace(min(ZF,lev(y)[1]*.40),max(ZR,lev(y)[2]*.55),9)[1:-1]]+full[44:45][:0]+full[45:]+[(lev(y)[0],y,z) for z in np.linspace(max(ZR,lev(y)[2]*.55),min(ZF,lev(y)[1]*.40),9)[1:-1]]
    G.append(full)
grid(G,'cast',70,closed=True)
def lay(T,x,z,h=0,yaw=0):      # set something down on the skin of the casting
    n=nrm(x,z); q=Vector((0,1,0)).rotation_difference(n).to_matrix().to_4x4(); since(T,Matrix.Translation(dk(x,z,h))@q@Matrix.Rotation(yaw,4,'Y'))
# the lip the sand shields bolt to, and mudguards that run round the front corners
for s in(1,-1):
    box(.026,.070,4.05,s*1.318,1.072,-.60,O,bev=.004); bolts([(s*1.331,1.072,z) for z in np.linspace(-2.5,1.3,23)],.011,.009,(s,0,0)); b=1 if s<0 else 0; G=[]
    for z,y in((1.30,1.085),(1.90,1.100),(2.40,1.115),(2.66,1.110),(2.86,1.07),(2.99,.99),(3.05,.88)):
        t=max(0,(z-2.66)/.39); G.append([(s*x,y+.012*math.sin((x-.80)/.51*math.pi)-b*t*.20*(x-.80)/.51+b*t*.05*math.sin(x*14),z-b*t*.08*(x-.80)/.51) for x in np.linspace(.80,1.31,7)]+[(s*1.322,y-.035-b*t*.20,z-b*t*.08)])
    grid(G,O,35,.007); lathe([(.76,.27),(.80,.33),(.86,.33),(.885,.30),(.90,.18)],'cast',at=(0,.715,2.47),axis=(s,0,0),n=32); a=np.linspace(0,TAU,17)[:-1]; bolts([(s*.862,.715+.305*math.sin(t),2.47+.305*math.cos(t)) for t in a],.012,.012,(s,0,0))
# the nose: a rounded casting, bolted to the hull along its lip
NP=[(2.56,1.165),(2.68,1.160),(2.80,1.115),(2.895,1.02),(2.945,.89),(2.945,.75),(2.89,.62),(2.78,.52),(2.60,.46),(2.40,.445)]; G=[]
for x in np.linspace(-1,1,29):
    e=max(0,(abs(x)-.72)/.28); bul=.035*(math.exp(-((x-.0)/.32)**2)); G.append([(x*.845,y+(.80-y)*e*e*.20,z-(z-2.40)*e*e*.26+bul*(1 if .55<y<1.08 else 0)) for z,y in NP])
grid(G,'cast',70); box(1.62,.060,.055,0,1.180,2.625,'cast',bev=.018,rot=(.45,0,0)); bolts([(x,1.202,2.642) for x in np.linspace(-.76,.76,19)],.016,.018,(0,.75,.66))
for s in(1,-1):
    for z0,y0,d in((2.90,.66,1),(-2.60,.72,-1)):
        for q in(-.035,.035): ext([(z0-.05*d,y0-.06),(z0+.07*d,y0-.045),(z0+.10*d,y0),(z0+.07*d,y0+.045),(z0-.05*d,y0+.06)],.035,O,x=s*.55+q,bev=.008)
        sweep([(s*.55-.058,y0,z0+.055*d),(s*.55-.062,y0-.09,z0+.09*d),(s*.55-.03,y0-.15,z0+.105*d),(s*.55+.03,y0-.15,z0+.105*d),(s*.55+.062,y0-.09,z0+.09*d),(s*.55+.058,y0,z0+.055*d)],.017,S,n=8); lathe([(-.085,.016),(.085,.016)],S,at=(s*.55,y0,z0+.055*d),axis='x',n=8)
# the drivers' hoods, humped out of the front of the casting, each with its hatch
for s in(1,-1):
    X,Z=s*.545,1.46; G=[]
    for t in np.linspace(0,1,12):
        e=(1-t**2.6)**(1/2.2) if t<1 else 0.; row=[]
        for a in np.linspace(0,TAU,33)[:-1]: c,s_=math.cos(a),math.sin(a); row.append((X+.355*e*math.copysign(abs(c)**(2/2.7),c),1.50+.445*t,Z-.02+(.47 if s_>0 else .55)*e*math.copysign(abs(s_)**(2/2.6),s_)*(1-.10*t)))
        G.append(row)
    grid(G,'cast',70,closed=True); ov=[(.235*math.cos(a),.265*math.sin(a)) for a in np.linspace(0,TAU,29)[:-1]]; n0=len(OBJ); n=len(ov); V=[(a*k,h,b*k) for h,k in((0,1.0),(.026,1.0),(.040,.93)) for a,b in ov]; new('hatch',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[tuple(range(n))[::-1],tuple(2*n+i for i in range(n))],O,'body',.004,2,40); lathe([(.035,.068),(.066,.063),(.074,.045)],O,at=(0,0,.05),axis='y',n=16); box(.10,.055,.05,0,.088,.06,O,bev=.010); box(.08,.03,.004,0,.092,.087,'glass',bev=0); sweep([(-.09,.040,-.13),(-.09,.075,-.13),(.02,.075,-.13),(.02,.040,-.13)],.008,S,n=6)
    since(n0,Matrix.Translation((X,1.925,Z-.10)) if s>0 else Matrix.Translation((X-.27,2.05,Z-.12))@Matrix.Rotation(1.95,4,'Z'))
    if s<0: lathe([(-.03,.215),(.004,.215)],'black',at=(X,1.930,Z-.10),axis='y',n=28)
    sweep([(X+.262*math.cos(a),1.925-.004*abs(math.sin(a)),Z-.10+.292*math.sin(a)) for a in np.linspace(0,TAU,29)[:-1]],.013,'cast',n=6,closed=True)
# bow gun in its ball, headlamps in their guards, lifting eyes, a ventilator
x,z=-.62,2.22; n=nrm(x,z); p=Vector(dk(x,z)); lathe([(-.05,.185),(.012,.175),(.05,.145),(.080,.095)],'cast',at=p,axis=n,n=28); lathe([(.03,.080),(.078,.070),(.104,.03)],S,at=p,axis=n,n=18); q=p+n*.09; lathe([(0,.022),(.20,.022),(.21,.013),(.32,.013)],S,at=q,axis=(0,.10,1),n=10)
for s in(1,-1):
    x,z=s*.98,2.02; n=nrm(x,z); p=Vector(dk(x,z)); lathe([(-.03,.02),(.09,.018)],O,at=p,axis=n,n=8); c=p+n*.10; lathe([(-.09,.03),(-.05,.070),(.03,.082),(.045,.076)],O,at=c,axis=(0,.05,1),n=20); lathe([(.040,.074),(.056,.05),(.062,.01)],'glass',at=c,axis=(0,.05,1),n=18)
    for d in(-.13,.13): sweep([Vector(dk(x+d*.8,2.20)),Vector(dk(x+d*.8,2.18))+Vector((0,.12,.06)),Vector(dk(x+d*.8,2.06))+Vector((0,.20,.04)),Vector(dk(x+d*.8,1.90))+Vector((0,.15,0)),Vector(dk(x+d*.8,1.84))],.010,O,n=6,round_=14)
    sweep([Vector(dk(x-.104,2.16))+Vector((0,.14,.05)),Vector(dk(x+.104,2.16))+Vector((0,.14,.05))],.009,O,n=6)
    for x_,z_ in((s*1.06,1.50),(s*1.03,-2.36)): n=nrm(x_,z_); p=Vector(dk(x_,z_)); sweep([p+Vector((0,0,-.07)),p+n*.09+Vector((0,0,-.06)),p+n*.13,p+n*.09+Vector((0,0,.06)),p+Vector((0,0,.07))],.020,'cast',n=8,round_=14)
n0=len(OBJ); lathe([(0,.15),(.03,.15),(.05,.17),(.075,.165),(.10,.11),(.108,.02)],'cast',axis='y',n=26); lay(n0,0,1.42,-.005)
# plates welded over the shell racks: two on the right, one on the left
def patch(s,z0,z1,y0,y1):
    G=[]
    for y in np.linspace(y0,y1,8): w=lev(y)[0]; G.append([(s*(w+.018),y,z) for z in np.linspace(z0,z1,9)])
    grid(G,'cast',50,.034); weld([(s*(lev(y0)[0]+.012),y0-.012,z0),(s*(lev(y0)[0]+.012),y0-.012,z1)],.011); weld([(s*(lev(y)[0]+.012),y,z1+.012) for y in np.linspace(y0,y1,7)],.011); weld([(s*(lev(y)[0]+.012),y,z0-.012) for y in np.linspace(y0,y1,7)],.011)
patch(-1,-.55,.10,1.14,1.55); patch(-1,.28,.88,1.14,1.55); patch(1,-.05,.62,1.14,1.55)
# the engine deck: an armoured cowl over the air intake, two doors behind, fuel caps
n0=len(OBJ); box(1.02,.05,.50,0,.075,0,O,bev=.020); box(.92,.05,.40,0,.035,0,'black',bev=0); [box(.05,.06,.05,sx*.42,.03,sz*.17,O,bev=.006) for sx in(1,-1) for sz in(1,-1)]; lay(n0,0,-1.36,.0)
for s in(1,-1):
    G=[[tuple(Vector(dk(s*x,z,.016))) for x in np.linspace(.03,.56,8)] for z in np.linspace(-1.70,-2.42,9)]; grid(G,O,40,.020); 
    for z in(-1.80,-2.30): n0=len(OBJ); lathe([(-.05,.016),(.05,.016)],O,axis='z',n=8); lay(n0,s*.585,z,.026)
    n0=len(OBJ); sweep([(-.05,0,0),(-.05,.04,0),(.05,.04,0),(.05,0,0)],.008,S,n=6); lay(n0,s*.14,-2.06,.022)
    for x,z,r in((.93,-1.05,.085),(.90,-1.42,.075)): n0=len(OBJ); lathe([(0,r),(.022,r),(.034,r*.8)],O,axis='y',n=20); box(r*1.5,.018,.02,0,.040,0,O,bev=.004); lay(n0,s*x,z)
# the stern: lower plate with its doors, an air cleaner either side, tail lamps, a pintle
box(.50,.44,.02,-.27,.80,-2.625,O,bev=.006); box(.50,.44,.02,.27,.80,-2.625,O,bev=.006); [lathe([(-.05,.014),(.05,.014)],O,at=(s*.53,y,-2.64),axis='y',n=8) for s in(1,-1) for y in(.67,.93)]; [sweep([(s*.08,.80,-2.63),(s*.08,.80,-2.665),(s*.16,.80,-2.665),(s*.16,.80,-2.63)],.009,S,n=6) for s in(1,-1)]
for s in(1,-1): lathe([(-.17,.10),(-.15,.125),(.17,.125),(.19,.10)],O,at=(s*.70,.90,-2.74),axis='y',n=20); [lathe([(q,.128),(q+.025,.128)],S,at=(s*.70,.90,-2.74),axis='y',n=20,cap=False) for q in(-.10,.09)]; sweep([(s*.70,1.08,-2.74),(s*.62,1.10,-2.70),(s*.50,1.06,-2.62)],.035,O,n=8)
lathe([(0,.05),(.05,.045),(.06,.03),(.16,.03)],S,at=(0,.56,-2.60),axis=(0,0,-1),n=14); sweep([(0,.62,-2.76),(0,.56,-2.82),(0,.50,-2.77),(0,.52,-2.72)],.018,S,n=8)
for s in(1,-1):
    x=s*.98; z=-2.80; y=1.36; lathe([(0,.038),(.07,.038),(.075,.03)],O,at=(x,y,z),axis=(0,0,-1),n=14); lathe([(.07,.028),(.078,.02)],'lamp',at=(x,y,z),axis=(0,0,-1),n=10); sweep([(x-s*.09,y-.05,z+.02),(x-s*.09,y-.05,z-.12),(x+s*.09,y-.05,z-.12),(x+s*.09,y-.05,z+.10)],.007,O,n=5); sweep([(x,y-.08,z),(x,y-.08,z-.12),(x,y+.08,z-.12),(x,y+.08,z)],.007,O,n=5)
# spare links wired to the front, tools, a tow cable looped over the shoulder
LX=[-.24,-.075,.09,.255,.42]
def link(T,part='body',mat=S,mt=None):
    n0=len(OBJ); mt=mt or mat; box(.352,.046,.118,0,0,0,mt,part,bev=.007)
    for sx in(1,-1): box(.19,.018,.030,sx*.080,-.030,.006,mt,part,bev=.004,rot=(0,sx*.42,0)); box(.044,.052,.128,sx*.198,0,.076,mat,part,bev=.010); ext([(.030,.02),(.122,.02),(.095,.092),(.058,.092)],.018,mat,part,x=sx*.206,bev=.004); lathe([(-.016,.017),(.016,.017)],mat,part,at=(sx*.224,0,0),axis='x',n=8)
    if T is not None: since(n0,T)
for x in LX: n=nrm(x,2.24); link(Matrix.Translation(dk(x,2.24,.045))@Vector((0,1,0)).rotation_difference(n).to_matrix().to_4x4()@Matrix.Rotation(math.pi,4,'X')@Matrix.Rotation(math.pi/2+rng.normal(0,.03),4,'Y'),mat=S)
sweep([Vector(dk(x,2.24,.10)) for x in(-.36,-.1,.15,.5)],.006,S,n=5)
cab=[Vector(dk(x,z,.014)) for x,z in((.98,1.70),(1.03,1.30),(1.07,.80),(1.06,.20),(1.09,-.40),(1.05,-1.0),(1.08,-1.6),(1.00,-2.1))]; sweep(cab,.013,S,n=7,round_=40); [sweep([Vector(dk(x+.055*math.cos(a),z+.055*math.sin(a),.014)) for a in np.linspace(0,TAU,13)[:-1]],.013,S,n=6,closed=True) for x,z in((.97,1.76),(.99,-2.16))]
def rod(x0,z0,x1,z1,r,m,h=.03): sweep([Vector(dk(x0+(x1-x0)*t,z0+(z1-z0)*t,h)) for t in np.linspace(0,1,5)],r,m,n=8)
rod(-.74,-1.62,-.72,-2.35,.017,'plank'); n0=len(OBJ); box(.18,.012,.26,0,0,0,S,bev=.004); lay(n0,-.74,-1.50,.03); rod(.72,-1.62,.70,-2.30,.016,'plank'); n0=len(OBJ); box(.20,.035,.09,0,0,0,S,bev=.010); lay(n0,.72,-1.56,.035)
# what the crew hung on it
tarp(*dk(-.20,-2.52,.12),1.20,.125,.05); tarp(*dk(.12,-2.50,.32),.80,.10,.03); tarp(*dk(.44,-2.34,.12),.66,.10,.10,'blanket')
n0=len(OBJ); can(0,0,0,.04); lay(n0,-.93,-1.98,.0); n0=len(OBJ); can(0,0,0,-.06); lay(n0,-.95,-1.56,.0); n0=len(OBJ); box(.36,.22,.48,0,.11,0,'plank',bev=.006); [box(.375,.035,.02,0,.11+h,q,'plank',bev=.003) for q in(-.245,.245) for h in(-.07,.07)]; lay(n0,-.98,-1.02,.0)
# ================= running gear =================
def gear(cz,cy,r,s,teeth=13):
    for dx in(-.150,.150):
        pts=[]
        for k in range(teeth):
            for f,rr in((-.30,r-.055),(-.14,r-.048),(-.07,r+.012),(.07,r+.012),(.14,r-.048),(.30,r-.055)): a=(k+f)/teeth*TAU; pts.append((cz+rr*math.cos(a),cy+rr*math.sin(a)))
        hl=[[(cz+.155*math.cos(b)+.032*math.cos(a),cy+.155*math.sin(b)+.032*math.sin(a)) for a in np.linspace(0,TAU,9)[:-1]] for b in np.linspace(0,TAU,7)[:-1]]; ext(pts,.030,S,x=s*(1.055+dx),bev=.004,holes=hl if dx>0 else ())
    lathe([(.90,.17),(.93,.20),(1.17,.20),(1.19,.15),(1.24,.13),(1.255,.10),(1.262,.03)],S,at=(0,cy,cz),axis=(s,0,0),n=26); bolts([(s*1.222,cy+.215*math.sin(a),cz+.215*math.cos(a)) for a in np.linspace(0,TAU,14)[:-1]],.012,.012,(s,0,0),S)
SPR=(2.47,.715,.325); IDL=(-2.42,.60,.285); BG=(1.43,0,-1.43); WS=.435; WZ=[c+d for c in BG for d in(WS,-WS)]; WR=.254
for s in(1,-1):
    gear(*SPR,s)
    for dx in(-.10,.10): lathe([(dx-.035,.235),(dx-.035,.275),(dx+.035,.275),(dx+.035,.235)],S,at=(s*1.055,IDL[1],IDL[0]),axis='x',n=30,cap=False)
    for a in np.linspace(0,TAU,7)[:-1]: box(.035,.19,.055,s*1.155,IDL[1]+.155*math.sin(a),IDL[0]+.155*math.cos(a),S,bev=.008,rot=(math.pi/2-a,0,0)); 
    lathe([(.84,.06),(1.12,.075),(1.19,.07),(1.205,.045)],S,at=(0,IDL[1],IDL[0]),axis=(s,0,0),n=18); box(.10,.16,.36,s*.86,IDL[1]+.02,IDL[0]+.14,S,bev=.02)
    for c in BG:
        P=lambda L:[(c+a,b) for a,b in L]
        ext(P([(-.150,.93),(.150,.93),(.185,.86),(.190,.70),(.165,.52),(.140,.385),(-.140,.385),(-.165,.52),(-.190,.70),(-.185,.86)]),.33,S,x=s*1.02,bev=.022)
        for d in(1,-1): ext(P([(d*.045,.90),(d*.125,.90),(d*.150,.82),(d*.135,.60),(d*.110,.41),(d*.050,.41)]),.045,S,x=s*1.200,bev=.012); bolts([(s*1.222,b,c+d*a) for a,b in((.09,.85),(.10,.70),(.085,.50))],.015,.014,(s,0,0),S)
        box(.30,.075,.86,s*1.03,.735,c,S,bev=.020)      # the seat the springs push up against
        for d in(1,-1):
            [lathe([(q,.100-.012*k),(q+.030,.100-.012*k)],S,at=(s*1.05,.565,c+d*.275),axis='y',n=18) for k,q in enumerate((.105,.070,.035,.0))]; box(.26,.05,.24,s*1.04,.545,c+d*.275,S,bev=.014)
            for X in(1.225,.905): ext(P([(d*.06,.515),(d*.20,.500),(d*(WS-.05),.330),(d*(WS+.055),.300),(d*(WS+.060),.225),(d*(WS+.01),.190),(d*(WS-.07),.215),(d*.18,.400),(d*.05,.415)]),.042,S,x=s*X,bev=.012)
            lathe([(-.02,.055),(.012,.055),(.030,.040),(.036,.012)],S,at=(s*1.246,.254,c+d*WS),axis=(s,0,0),n=16)
        strap([(s*1.055,.968-.035*(abs(a)/.23)**2.5,c+a) for a in np.linspace(-.23,.23,9)],.17,.022,S); box(.10,.07,.12,s*1.05,.930,c,S,bev=.01)
        lathe([(-.10,.075),(-.095,.092),(.095,.092),(.10,.075)],S,at=(s*1.055,.862,c-.335),axis='x',n=20); ext(P([(-.15,.86),(-.35,.895),(-.375,.84),(-.33,.80),(-.15,.75)]),.035,S,x=s*1.195,bev=.010)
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
H=belt(); top=H[:,1]>.80; roll=[c-.335 for c in BG]
def droop(H):
    H=H.copy(); K=sorted([SPR[0]-.02]+roll+list(BG)+[IDL[0]+.02])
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
n0=len(OBJ); G=[]; LV=[(1.850,.925,.850,-.920,2.25),(1.900,.958,.880,-1.00,2.35),(1.960,.975,.892,-1.180,2.45),(2.03,.982,.890,-1.280,2.5),(2.13,.982,.872,-1.300,2.55),(2.23,.968,.842,-1.292,2.5),(2.32,.938,.795,-1.260,2.45),(2.40,.888,.730,-1.200,2.4),(2.47,.812,.640,-1.105,2.35),(2.525,.710,.525,-.970,2.3),(2.565,.580,.390,-.790,2.25),(2.592,.410,.230,-.560,2.2),(2.604,.190,.05,-.28,2)]; nn=56
for y,w,f,r,p in LV:
    row=[]
    for i in range(nn):
        a=i/nn*TAU; c,s_=math.cos(a),math.sin(a); X=w*math.copysign(abs(c)**(2/p),c); u=math.copysign(abs(s_)**(2/p),s_); Z=u*(f if u>0 else -r); X*=1-.20*max(0,-u)**2-.10*max(0,u)**2.5; row.append((X,y,Z))
    G.append(row)
grid(G,'cast',60,closed=True); lathe([(1.80,.93),(1.862,.93),(1.868,.86)],O,axis='y',n=48)
# gun shield, rotor, the 75 with its nose down
G=[]
for v in np.linspace(-1,1,11):
    y=2.215+v*.275; z=1.060-.13*abs(v)**2.2; row=[(q*.64,y,z-.20*max(0,abs(q)-.55)**1.5) for q in np.linspace(-1,1,17)]; row=[(-.655,y,z-.20)]+row+[(.655,y,z-.20)]; G.append(row)
grid(G,'cast',50,.05); box(1.16,.46,.22,0,2.215,.87,'cast',bev=.06); bolts([(x,y,1.035) for x in(-.52,.52) for y in(2.06,2.37)],.018,.02,(0,0,1))
DR=.115; T=Matrix.Translation((0,2.215,.965))@Matrix.Rotation(DR,4,'X'); n1=len(OBJ); lathe([(-.05,.185),(.10,.185),(.17,.165),(.23,.125),(.30,.108),(.46,.102),(.48,.086)],'cast',n=30); lathe([(.44,.086),(.90,.079),(1.88,.0605),(1.98,.0605),(1.99,.057)],O,n=26); lathe([(1.99,.057),(1.985,.0385),(1.70,.037)],'black',n=20,cap=False); lathe([(.05,.03),(.16,.03),(.165,.016),(.30,.016)],S,at=(-.30,.03,0),n=12); lathe([(.05,.035),(.12,.035)],'black',at=(.33,.05,0),n=12); since(n1,T)
# cupola with split doors, the big machine gun behind it
cx,cz=-.40,-.22; lathe([(0,.40),(.05,.395),(.10,.37),(.105,.31),(.02,.30)],'cast',at=(cx,2.580,cz),axis='y',n=36,cap=False); lathe([(0,.30),(.004,.30)],'black',at=(cx,2.592,cz),axis='y',n=30)
def half(sg,T):
    n2=len(OBJ); pts=[(.30*math.cos(a),.30*math.sin(a)*sg) for a in np.linspace(0,math.pi,17)]; ext([(a,b) for a,b in pts],.028,O,bev=.005); sweep([(.02,.10*sg,-.06),(.05,.10*sg,-.06),(.05,.10*sg,.06),(.02,.10*sg,.06)],.008,S,n=6); since(n2,T)
half(1,Matrix.Translation((cx+.31,2.682,cz))@Matrix.Rotation(-.25,4,'Z')); half(-1,Matrix.Translation((cx-.31,2.682,cz))@Matrix.Rotation(math.pi/2-1.15,4,'Z'))
ov=[(.27*math.cos(a),.19*math.sin(a)) for a in np.linspace(0,TAU,25)[:-1]]; V=[(a*k,h,b*k) for h,k in((0,1),(.030,1),(.042,.9)) for a,b in ov]; n=24; o=new('lh',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[tuple(range(n))[::-1],tuple(2*n+i for i in range(n))],O,'body',0,2,40); o.data.transform(Matrix.Translation((.42,2.592,-.14)))
for x,z in((.38,.22),(-.38,.28)): lathe([(0,.075),(.03,.072),(.036,.05)],O,at=(x,2.578,z),axis='y',n=16); box(.12,.055,.055,x,2.62,z,O,bev=.008); box(.10,.034,.004,x,2.622,z+.029,'glass',bev=0)
lathe([(0,.14),(.03,.14),(.05,.16),(.075,.155),(.10,.10),(.107,.02)],'cast',at=(.10,2.565,-.80),axis='y',n=24)
for x,z,yy in((.62,.48,2.49),(-.62,.48,2.49),(0,-1.23,2.42)): sweep([(x-.05,yy,z),(x-.045,yy+.07,z),(x,yy+.09,z),(x+.045,yy+.07,z),(x+.05,yy,z)],.014,O,n=7)
lathe([(0,.045),(.05,.04),(.07,.022),(.12,.014)],O,at=(.42,2.53,-.92),axis='y',n=12); sweep([(.42,2.6,-.92),(.43,3.1,-.98),(.47,3.6,-1.12),(.53,4.05,-1.34)],.0055,S,n=5)
G=[[(.985+.0-.012*abs(b)**4+t,2.17+b*.10,-.62+a*.13) for a in np.linspace(-1,1,7)] for t in(.0,) for b in np.linspace(-1,1,7)]; grid(G,'cast',50,.05); lathe([(-.09,.014),(.09,.014)],O,at=(1.01,2.285,-.62),axis='z',n=8)
# the fifty on its post
n1=len(OBJ); lathe([(0,.03),(.16,.026),(.18,.035),(.21,.035)],S,axis='y',n=12); box(.075,.13,.40,0,.275,-.05,'gun',bev=.006); box(.055,.055,.12,0,.30,-.29,'gun',bev=.008); [sweep([(q,.31,-.33),(q,.31,-.40),(q*1.1,.24,-.41)],.010,'gun',n=6) for q in(-.035,.035)]; lathe([(.15,.031),(.45,.031),(.455,.020),(1.12,.017),(1.13,.022),(1.18,.022),(1.185,.012)],'gun',at=(0,.285,0),axis='z',n=14)
for k in range(5): [lathe([(0,.009),(.033,.009)],'black',at=(0,.285,.19+k*.055),axis=(math.cos(a),math.sin(a),0),n=6) for a in np.linspace(0,TAU,7)[:-1]]
box(.13,.19,.29,.125,.26,-.02,O,bev=.008); box(.04,.05,.05,-.05,.30,-.10,'gun',bev=.006); since(n1,Matrix.Translation((-.02,2.60,-.55))@Matrix.Rotation(2.5,4,'Y')@Matrix.Rotation(-.16,4,'X'))
# packs and a net hung on the bustle
for x,z,r_,sz,mt in((-.42,-1.50,.05,1,'canvas'),(-.05,-1.56,-.04,.92,'pack'),(.33,-1.52,-.10,1.05,'canvas')):
    n1=len(OBJ); G=[]
    for t in np.linspace(-1,1,9): k=1-.25*abs(t)**6; G.append([(.155*sz*k*math.copysign(abs(math.cos(a))**.55,math.cos(a)),t*.17*sz-.02*abs(math.sin(a))*(t<0),.075*sz*k*(1+.12*math.sin(a*3+t*3))*math.copysign(abs(math.sin(a))**.6,math.sin(a))) for a in np.linspace(0,TAU,21)[:-1]])
    grid(G,mt,60,closed=True); box(.27*sz,.18*sz,.018,0,.07*sz,-.082*sz,mt,bev=.008); [box(.022,.20,.008,q,.03,-.095*sz,'strap',bev=0) for q in(-.07,.07)]; sweep([(-.06,.17*sz,.0),(-.03,.30,.05),(.03,.30,.05),(.06,.17*sz,.0)],.008,'strap',n=5); since(n1,Matrix.Translation((x,2.16,z+.16))@Matrix.Rotation(r_*2,4,'Y')@Matrix.Rotation(r_,4,'Z'))
tarp(1.03,2.36,.10,1.0,.105,math.pi/2-.12,'net',2); sweep([(1.02,2.52,.42),(1.12,2.36,.42),(1.02,2.24,.42)],.007,'strap',n=5)
since(n0,Matrix.Translation((0,0,.02))@Matrix.Rotation(.30,4,'Y'))
# a door blown off and a helmet lie by it: nothing more, the game adds the rest
MT=['od','steel','black','canvas','plank','strap','cast','glass','lamp','blanket','rubber','pad','gun','pack','net']
print('pieces',len(OBJ),'tris',sum(len(o.data.polygons) for o in OBJ)); 
if __name__=='__main__': finish('sherman',MT,2048,aodist=.7,rays=40,ground=0.0,margin=.0014,keep=('canvas','net','rubber'),estep=.012,partn=('body','wheel','link'),dens=dict(wheel=1.25,link=1.5,steel=.72,cast=1.1,strap=.7))
