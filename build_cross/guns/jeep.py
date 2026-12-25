"""A Willys MB that found a mine with its left front wheel. x: its left is +x, y up, z forward, origin midway between the axles on the ground. Parts: body, one wheel."""
import sys; sys.path[:0]=['/home/claude/trench/guns']; from kit import *; import kit; from proplib import finish; import numpy as np, json
reset(); OBJ.clear(); S='steel'; O='od'; rng=np.random.default_rng(3); TAU=2*math.pi
def grid(P,mat,ang=50,thick=0,part='body',closed=False):
    P=np.asarray(P,float); m,n=P.shape[:2]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n if closed else n-1)]
    if closed: F+=[tuple(range(n))[::-1],tuple((m-1)*n+i for i in range(n))]
    o=new('grid',P.reshape(-1,3),F,mat,part,0,2,ang)
    if thick: q=o.modifiers.new('k','SOLIDIFY'); q.thickness=thick; q.offset=0; apply(o)
    return o
def since(n0,T): [o.data.transform(T) for o in OBJ[n0:]]
def bolts(L,r=.008,h=.006,ax='z',mat=O):
    for p in L: lathe([(-.002,r),(h,r),(h+.001,r*.8)],mat,at=p,axis=ax,n=6)
def extz(pts,d,mat,z=0,bev=.003,holes=()): o=ext(pts,d,mat,bev=bev,holes=holes); solidify(o); o.data.transform(Matrix.Translation((0,0,z))@Matrix.Rotation(math.pi/2,4,'Y')); return o
AX=1.015; TR=.622; WR=.36
# ---- frame, axles, springs
for s in(1,-1):
    box(.05,.10,3.05,s*.36,.47,.02,S,bev=.006); 
    for z in(AX,-AX): b=[(s*.40,.50-.13*(1-(t/.45)**2),z+t) for t in np.linspace(-.45,.45,11)]; strap(b,.045,.045,S); [box(.012,.13,.05,s*.40+q,.40,z,S,bev=.002) for q in(-.03,.03)]; lathe([(-.09,.022),(.09,.022)],S,at=(s*.33,.45,z+.06),axis=(0,1,.35),n=10)
for z in(AX,-AX): lathe([(-.56,.036),(.56,.036)],S,at=(0,.36,z),axis='x',n=14); lathe([(-.17,.05),(-.12,.11),(0,.135),(.12,.11),(.17,.05)],S,at=(-.14,.36,z),axis='x',n=18); [lathe([(0,.05),(.05,.12),(.075,.125),(.08,.05)],S,at=(s*.50,.36,z),axis=(s,0,0),n=18) for s in(1,-1)]
lathe([(-.95,.025),(.95,.025)],S,at=(-.12,.40,0),n=8); lathe([(-.35,.055),(-.33,.065),(.33,.065),(.35,.055)],S,at=(.30,.40,-.25),axis='x',n=14); box(.38,.20,.62,0,.44,.25,S,bev=.04)
# the bumper, its left end driven up and back by the blast
G=[]
for x in np.linspace(-.67,.67,21): b=max(0,(x-.25)/.42)**1.6; G.append([(x-.03*b,.545+u*.075+.17*b,1.60-.22*b+q) for u,q in((-1,-.02),(-1,.02),(1,.02),(1,-.02))])
grid(G,O,30,closed=True); [box(.05,.10,.22,s*.36,.52,1.52,O,bev=.006) for s in(1,-1)]
# ---- the tub
AR=[(-AX+.43*math.cos(a),.36+.43*math.sin(a)) for a in np.linspace(math.radians(20),math.radians(160),15)]
side=[(.46,.47),(.46,1.00),(.33,1.005),(.28,.955),(.245,.86),(.20,.735),(.13,.685),(.02,.672),(-.20,.672),(-.27,.69),(-.33,.75),(-.37,.86),(-.42,.905),(-1.42,.915),(-1.42,.50)]+[p for p in AR[::-1]]+[(-.60,.47)]
for s in(1,-1):
    ext(side,.016,O,x=s*.735,bev=.003); rim=[(s*.735,y,z) for z,y in side[2:14]]; sweep(rim,.011,O,n=7); 
    for z in(-.55,-.95,-1.33): box(.012,.36,.035,s*.747,.72 if z>-.9 else .845,z,O,bev=.003) if z>-.9 else None
    box(.235,.016,.94,s*.615,.815,-.95,O,bev=.003); box(.016,.32,.94,s*.505,.655,-.95,O,bev=.003); sweep([(s*.748,.80,-.62),(s*.79,.80,-.62),(s*.79,.80,-.88),(s*.748,.80,-.88)],.009,O,n=7)
    lathe([(0,.032),(.012,.032),(.016,.026)],'lamp',at=(s*.60,.70,-1.43),axis=(0,0,-1),n=14); lathe([(0,.030),(.008,.030)],'lamp',at=(s*.60,.60,-1.43),axis=(0,0,-1),n=14)
box(1.47,.016,1.80,0,.475,-.54,O,bev=0); box(1.46,.44,.018,0,.695,-1.415,O,bev=.004); sweep([(-.735,.915,-1.42),(.735,.915,-1.42)],.011,O,n=7); box(1.44,.018,.42,0,.60,.30,O,bev=.003,rot=(-.62,0,0)); box(.30,.16,.95,0,.55,.02,O,bev=.05)
box(1.45,.52,.02,0,.74,.455,O,bev=.004); G=[[(x,1.005-.0*abs(x)+.012*(1-(x/.73)**2),z) for x in np.linspace(-.735,.735,13)] for z in(.33,.40,.46)]; grid(G,O,40,.012); box(1.44,.20,.016,0,.90,.325,O,bev=.004)
[lathe([(0,.040),(.012,.038),(.014,.030)],'dial',at=(x,.92,.316),axis=(0,0,-1),n=16) for x in(-.09,.0,.09,.17)]; box(.12,.055,.03,-.45,.93,.31,O,bev=.004)
sweep([(.33+.20*math.cos(a),1.035+.20*math.sin(a)*.72,.06-.20*math.sin(a)*.69) for a in np.linspace(0,TAU,29)[:-1]],.0125,'black',n=7,closed=True); [sweep([(.33,1.035,.06),(.33+.195*math.cos(a),1.035+.195*math.sin(a)*.72,.06-.195*math.sin(a)*.69)],.006,S,n=5) for a in(.52,2.62,4.71)]; sweep([(.33,1.035,.06),(.33,.62,.46)],.017,'black',n=8); lathe([(0,.03),(.02,.022)],'black',at=(.33,1.035,.06),axis=(0,.69,-.72),n=12)
for x,h,l in((.03,.34,.05),(-.05,.24,-.04),(-.10,.24,-.05)): sweep([(x,.60,.05),(x+l*.2,.60+h*.6,.04),(x+l*.4,.60+h,-.03)],.007,S,n=6); lathe([(0,.012),(.018,.018),(.036,.010)],'black',at=(x+l*.4,.60+h-.01,-.03),axis='y',n=10)
[box(.075,.012,.07,x,.62,.36,S,bev=.004,rot=(-.8,0,0)) for x in(.25,.42)]
# seats: canvas on tube, one slashed by the blast
for x,b in((.36,-.16),(-.36,-.30)):
    sweep([(x-.20,.50,-.35),(x-.20,.66,-.36),(x-.20,.66,.06),(x+.20,.66,.06),(x+.20,.66,-.36),(x+.20,.50,-.35)],.012,O,n=7); sweep([(x-.20,.64,-.36),(x-.20,1.02,-.40+b*.3),(x-.15,1.075,-.41+b*.3),(x+.15,1.075,-.41+b*.3),(x+.20,1.02,-.40+b*.3),(x+.20,.64,-.36)],.012,O,n=7)
    for (cy,cz,rx,h) in((.695,-.15,0,.40),(.87,-.405+b*.15,math.pi/2-b*.6,.36)):
        n0=len(OBJ); G=[]
        for t in np.linspace(-1,1,11): G.append([(.205*u*(1-.06*abs(t)**6),.042*(1-abs(u)**6)*(1-abs(t)**6)*(1 if k else -.5)+.010*math.sin(u*5+t*7)*(1 if k else 0),t*h/2*(1-.05*abs(u)**6)) for k,uu in((1,np.linspace(-1,1,9)),(0,np.linspace(1,-1,9)[1:-1])) for u in uu])
        grid(G,'seat',60,closed=True); since(n0,Matrix.Translation((x,cy,cz))@Matrix.Rotation(rx,4,'X'))
n0=len(OBJ); G=[]
for t in np.linspace(-1,1,13): G.append([(.45*t,.05*(1-abs(u)**6)*(1-abs(t)**8)*(1 if k else -.4)+.008*math.sin(t*11+u*4),u*.19) for k,uu in((1,np.linspace(-1,1,9)),(0,np.linspace(1,-1,9)[1:-1])) for u in uu])
grid(G,'seat',60,closed=True); since(n0,Matrix.Translation((0,.70,-1.10)))
# ---- the bonnet, sprung on its left hinge; behind the grille an engine
n0=len(OBJ); G=[]
for z,w,h in((0,.455,1.012),(.12,.45,1.012),(.5,.425,1.000),(.85,.405,.985),(.965,.40,.970),(.975,.40,.955)): G.append([(-w,h-.26,z),(-w-.002,h-.05,z),(-w+.010,h-.018,z),(-w+.035,h-.004,z)]+[(q*w,h+.010*(1-q*q),z) for q in(-.7,-.35,0,.35,.7)]+[(w-.035,h-.004,z),(w-.010,h-.018,z),(w+.002,h-.05,z),(w,h-.26,z)])
grid(G,O,35,.006); [sweep([(s*.14,1.016,.10),(s*.135,.998,.90)],.006,O,n=5) for s in(1,-1)]; [box(.03,.012,.10,s*.30,1.022,z,'plank',bev=.003) for s in(1,-1) for z in(.12,.72)]; since(n0,Matrix.Translation((0,.0,.465))@Matrix.Translation((-.42,.98,0))@Matrix.Rotation(.13,4,'Z')@Matrix.Rotation(-.05,4,'X')@Matrix.Translation((.42,-.98,0)))
box(.30,.30,.62,0,.72,.95,'black',bev=.03); box(.16,.10,.52,0,.90,.95,'black',bev=.02); lathe([(-.09,.055),(.09,.055)],'black',at=(.22,.88,.90),axis='y',n=14); lathe([(-.02,.13),(.02,.13)],S,at=(0,.74,1.31),n=8); sweep([(-.1,.85,.8),(-.24,.92,.95),(-.2,.94,1.25)],.025,'black',n=7); box(.62,.42,.05,0,.73,1.385,'black',bev=.008)
# the grille: one stamping, nine slots, lamps set back in it
hs=[[(x-.013,.575),(x+.013,.575),(x+.013,.885),(x-.013,.885)] for x in np.linspace(-.204,.204,9)]+[[(s*.345+.086*math.cos(a),.80+.086*math.sin(a)) for a in np.linspace(0,TAU,21)[:-1]] for s in(1,-1)]+[[(s*.345+.030*math.cos(a),.655+.030*math.sin(a)) for a in np.linspace(0,TAU,13)[:-1]] for s in(1,-1)]
extz([(-.47,.50),(.47,.50),(.485,.62),(.485,.86),(.46,.93),(.40,.962),(-.40,.962),(-.46,.93),(-.485,.86),(-.485,.62)],.018,O,z=1.435,bev=.004,holes=hs); sweep([(-.485,.50,1.425),(-.492,.86,1.425),(-.46,.94,1.425),(-.40,.97,1.425),(.40,.97,1.425),(.46,.94,1.425),(.492,.86,1.425),(.485,.50,1.425)],.012,O,n=6)
for s in(1,-1): lathe([(-.05,.03),(0,.080),(.004,.080)],O,at=(s*.345,.80,1.40),n=20); lathe([(.002,.076),(.018,.052),(.024,.012)],'glass',at=(s*.345,.80,1.40),n=20); lathe([(0,.027),(.01,.018)],'glass',at=(s*.345,.655,1.42),n=12)
# wings: the right one whole, the left one peeled up and torn
for s in(1,-1):
    pr=[(.36,.50),(.42,.60),(.52,.745),(.62,.815),(.80,.838),(1.10,.842),(1.34,.838),(1.46,.822),(1.515,.785),(1.525,.735)]; G=[]
    for z,y in pr:
        row=[]
        for x in(.43,.50,.58,.66,.72,.745,.752):
            b=0 if s<0 else max(0,(z-.55)/.95)**1.2*max(0,(x-.43)/.32); dy=.36*b+.05*math.sin(x*22+z*9)*b; row.append((s*(x-.10*b),y-(.028 if x>.75 else .006 if x>.74 else 0)*(1-b)+dy,z-.20*b))
        G.append(row)
    grid(G,O,40,.007); box(.012,.20,.80,s*.44,.74,.98,O,bev=0)
# ---- windscreen folded flat on the bonnet: frame, a star of cracks, half its glass gone
n0=len(OBJ); fr=[(-.66,0),(-.66,.44),(-.62,.485),(.62,.485),(.66,.44),(.66,0)]; sweep([(x,0,z) for x,z in fr]+[],.017,O,n=8,closed=True); sweep([(0,0,0),(0,0,.485)],.013,O,n=7); sweep([(-.66,0,.04),(.66,0,.04)],.016,O,n=7); extz([(-.63,.06),(-.02,.06),(-.02,.46),(-.63,.46)],.005,'glass',bev=0).data.transform(Matrix.Rotation(math.pi/2,4,'X')); new('sh',[(.02,0,.06),(.30,0,.06),(.22,0,.17),(.12,0,.24),(.06,0,.40),(.02,0,.46)],[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],'glass'); new('sh',[(.64,0,.45),(.63,0,.20),(.55,0,.33),(.42,0,.45)],[(0,1,2),(0,2,3)],'glass')
since(n0,Matrix.Translation((0,1.075,.44))@Matrix.Rotation(.035,4,'X')); [box(.05,.07,.05,s*.66,1.03,.42,O,bev=.008) for s in(1,-1)]
# ---- behind: the spare, a can, a mount with no gun, what they were carrying
box(.16,.46,.34,0,0,0,O,bev=.030); o=OBJ[-1]; o.data.transform(Matrix.Translation((.42,.70,-1.53))@Matrix.Rotation(math.pi/2,4,'Y')); [box(.17,.018,.028,.42,.955,-1.53+q,O,bev=.005) for q in(-.045,0,.045)]; sweep([(.255,.80,-1.44),(.255,.80,-1.62),(.585,.80,-1.62),(.585,.80,-1.44)],.010,O,n=6); box(.36,.03,.20,.42,.465,-1.53,O,bev=.004)
lathe([(0,.04),(.55,.028),(.57,.045),(.60,.045)],S,at=(0,.48,-.62),axis='y',n=14); [sweep([(0,.80,-.62),(q*.20,.49,-.62+w*.16)],.013,S,n=6) for q,w in((1,1),(-1,1),(0,-1.2))]
def crate(x,y,z,r,w=.46,h=.24,d=.32,m='plank'): n0=len(OBJ); box(w,h,d,0,h/2,0,m,bev=.004); [box(w+.012,.045,.014,0,h*v,q*(d/2+.005),m,bev=.003) for q in(1,-1) for v in(.15,.85)]; since(n0,Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Y'))
crate(-.28,.485,-.78,.08); box(.15,.19,.28,.30,.58,-.80,O,bev=.008); box(.15,.19,.28,.12,.58,-.82,O,bev=.008)
G=[]
for t in np.linspace(-1,1,13): e=1-.4*max(0,abs(t)-.8)/.2; G.append([(t*.46,.098*e*(1+.05*math.sin(a*3+t*5))*math.sin(a)*.88,.105*e*math.cos(a)*(1+.04*math.sin(a*5))) for a in np.linspace(0,TAU,17)[:-1]])
n0=len(OBJ); grid(G,'canvas',60,closed=True); [sweep([(q,math.sin(a)*.092,math.cos(a)*.108) for a in np.linspace(0,TAU,15)[:-1]],.006,'strap',n=5,closed=True) for q in(-.22,.22)]; since(n0,Matrix.Translation((-.05,.86,-1.20))@Matrix.Rotation(.1,4,'Y'))
G=[]
for t in np.linspace(-1,1,9): k=1-.25*abs(t)**6; G.append([(.15*k*math.copysign(abs(math.cos(a))**.55,math.cos(a)),t*.17,.08*k*math.copysign(abs(math.sin(a))**.6,math.sin(a))*(1+.1*math.sin(a*3+t*3))) for a in np.linspace(0,TAU,19)[:-1]])
n0=len(OBJ); grid(G,'canvas',60,closed=True); box(.25,.16,.018,0,.07,.085,'canvas',bev=.008); since(n0,Matrix.Translation((-.60,.97,-1.0))@Matrix.Rotation(1.4,4,'Y')@Matrix.Rotation(-.25,4,'X'))
# spade and axe strapped along the left side
sweep([(.765,.60,-.52),(.765,.62,.25)],.016,'plank',n=8); box(.012,.17,.24,.765,.625,.36,S,bev=.004); sweep([(.77,.54,-.45),(.77,.55,.30)],.014,'plank',n=8); box(.03,.13,.06,.77,.55,.33,S,bev=.006); [box(.05,.03,.02,.76,.58,z,'strap',bev=.003) for z in(-.35,.12)]
# rifle scabbard, wire-cutter post on the bumper
sweep([(-.30,.55,1.60),(-.30,1.55,1.62),(-.30,1.66,1.70)],.016,S,n=8); sweep([(-.30,1.20,1.61),(-.30,.98,1.40)],.010,S,n=6)
# ---- one wheel, the game sets out five
lathe([(-.055,.205),(-.072,.235),(-.080,.300),(-.070,.340),(-.045,.358),(.045,.358),(.070,.340),(.080,.300),(.072,.235),(.055,.205)],'rubber','wheel',axis='x',n=40,cap=False)
for k in range(20):
    for s in(1,-1): a=(k+(.25 if s>0 else .75))/20*TAU; box(.055,.016,.030,s*.036,.3585*math.sin(a),.3585*math.cos(a),'rubber','wheel',bev=.003,rot=(-a+math.pi/2,0,0)) if 0 else None; o=box(.062,.013,.034,s*.036,.360,0,'rubber','wheel',bev=0); o.data.transform(Matrix.Rotation(a,4,'X'))
lathe([(.056,.207),(.050,.196),(.026,.186),(.018,.160),(.030,.110),(.052,.092),(.054,.045),(.075,.042),(.080,.030),(.082,.006)],O,'wheel',axis='x',n=36,cap=False); lathe([(-.056,.207),(-.045,.19),(-.02,.12),(-.02,.01)],O,'wheel',axis='x',n=24,cap=False); 
for k in range(5): a=k/5*TAU; lathe([(.050,.010),(.066,.010),(.070,.006)],S,'wheel',at=(0,.070*math.sin(a),.070*math.cos(a)),axis='x',n=6)
MT=['od','steel','black','canvas','plank','strap','glass','lamp','rubber','seat','dial']
json.dump(dict(wheels=[[-TR,WR,AX,-1,0],[TR,WR,-AX,1,0],[-TR,WR,-AX,-1,0],[-.30,.72,-1.53,-1,1],[1.75,.10,1.55,1,2]]),open('/tmp/jeep_parts.json','w'))
print('pieces',len(OBJ))
if __name__=='__main__': finish('jeep',MT,2048,aodist=.45,rays=40,ground=0.0,margin=.0014,keep=('canvas','rubber','seat'),estep=.008,partn=('body','wheel'),dens=dict(wheel=1.2,steel=.6,black=.5))
