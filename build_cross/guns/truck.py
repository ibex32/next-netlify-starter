import sys; sys.path[:0]=['/home/claude/trench/guns']; from kit import *; import kit; from proplib import finish; import numpy as np
reset(); OBJ.clear(); S='steel'; O='od'; rng=np.random.default_rng(4)
def grid(P,mat,ang=50,thick=0):
    P=np.asarray(P); m,n=P.shape[:2]; V=P.reshape(-1,3); F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)]; o=new('grid',V,F,mat,'body',0,2,ang)
    if thick: q=o.modifiers.new('k','SOLIDIFY'); q.thickness=thick; q.offset=0; apply(o)
    return o
# ---- frame, bumper, underneath
for s in(1,-1):
    box(.07,.19,6.05,s*.40,.80,-.18,S,bev=.008); ext([(2.93,.60),(3.02,.60),(3.02,.86),(2.93,.86)],1.04,O,x=s*.52,bev=.012); sweep([(s*.42,.80,3.02),(s*.42,.78,3.12),(s*.42,.70,3.13),(s*.42,.68,3.05)],.018,S,n=8)
    for z0,z1 in((1.45,2.70),(-3.0,-1.25)): strap([(s*.50,.70+.10*((2*(z-z0)/(z1-z0)-1)**2-.6),z) for z in np.linspace(z0,z1,9)],.07,.075,S)
for z in(2.05,-1.55,-2.67): lathe([(-.80,.055),(.80,.055)],S,at=(0,.47,z),axis='x',n=12); lathe([(-.17,.05),(-.13,.13),(0,.17),(.13,.13),(.17,.05)],S,at=(.12,.47,z),axis='x',n=14)
lathe([(-1.5,.035),(1.9,.035)],S,at=(.12,.62,0),n=10); lathe([(-.42,.20),(-.40,.215),(.40,.215),(.42,.20)],O,at=(.80,.74,-.30),n=18); box(.40,.34,.55,-.80,.76,-.30,O,bev=.03)
# ---- nose: radiator behind its brush guard, lamps, bonnet
def hull(secs,mat=O,bev=.02,ang=22):
    V=[];F=[]
    for z,pts in secs: V+=[(x,y,z) for x,y in pts]+[(-x,y,z) for x,y in pts[::-1]]
    n=len(secs[0][1])*2
    for j in range(len(secs)-1):
        for i in range(n): k=(i+1)%n; F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    F+=[tuple(range(n))[::-1],tuple((len(secs)-1)*n+i for i in range(n))]; return new('hull',V,F,mat,'body',bev,2,ang)
def bon(z,w,h): return (z,[(w,.98),(w,h-.20),(w*.93,h-.09),(w*.76,h-.025),(w*.40,h),(0.02,h+.006)])
hull([bon(2.62,.40,1.44),bon(2.20,.43,1.47),bon(1.70,.50,1.52),bon(1.20,.60,1.58)],bev=.006,ang=12); box(.012,.014,1.42,0,1.505,1.90,S,bev=.003,rot=(-.096,0,0))
hull([(2.71,[(.43,.93),(.43,1.36),(.36,1.47),(.02,1.48)]),(2.62,[(.43,.93),(.43,1.36),(.36,1.47),(.02,1.48)])],bev=.012); box(.72,.44,.01,0,1.17,2.712,'black',bev=0)
for x in np.linspace(-.34,.34,11): box(.020,.50,.022,x,1.17,2.735,O,bev=.005)
for s in(1,-1):
    sweep([(s*.50,.86,2.80),(s*.50,1.42,2.80),(s*.44,1.50,2.80),(0,1.50,2.80)],.017,O,n=8); [sweep([(s*x,.86,2.80),(s*x,1.50,2.80)],.010,O,n=6) for x in(.125,.25,.375)]
    for y in(1.05,1.28): sweep([(0,y,2.80),(s*.50,y,2.80)],.012,O,n=6)
    for k in range(9): box(.012,.24,.045,s*(.452+.011*k),1.20,2.34-k*.105,O,bev=.004,rot=(0,s*-.30,0))
    lathe([(-.11,.03),(-.08,.085),(.02,.110),(.035,.112),(.045,.104)],O,at=(s*.70,1.27,2.50),n=20); lathe([(.030,.100),(.052,.060),(.058,.012)],'glass',at=(s*.70,1.27,2.50),n=20,cap=True); lathe([(-.05,.012),(.03,.030),(.05,.028)],O,at=(s*.86,1.24,2.52),n=10); sweep([(s*.70,1.16,2.44),(s*.70,1.10,2.40)],.02,O,n=8)
    # front wing: pressed sheet, flat on top, turned down at its outer edge, running back into the step
    pr=[(2.86,.88),(2.80,1.03),(2.66,1.13),(2.45,1.165),(2.10,1.17),(1.75,1.165),(1.52,1.11),(1.38,.98),(1.28,.80),(1.17,.64),(1.02,.615)]
    G=[]
    for z,y in pr:
        row=[(s*.44,y+.015,z)]+[(s*x,y+.02*math.sin((x-.44)/.62*math.pi),z) for x in(.62,.80,.96)]+[(s*1.05,y-.008,z),(s*1.085,y-.035,z),(s*1.09,y-.075,z)]; G.append(row)
    grid(G,O,40,.012); box(.012,.34,1.10,s*.47,1.00,2.05,O,bev=0); box(.36,.035,1.22,s*.91,.60,.42,O,bev=.008); [box(.34,.008,.02,s*.91,.620,z,S,bev=.002) for z in np.linspace(-.1,.95,8)]
# ---- cab: open sides, folding screen, canvas over the top
hull([(1.24,[(.62,.98),(.80,1.02),(.80,1.46),(.66,1.58),(.02,1.61)]),(1.02,[(.62,.98),(.86,1.02),(.86,1.50),(.70,1.60),(.02,1.63)])],bev=.01)
for s in(1,-1):
    ext([(1.03,.62),(1.03,1.52),(.93,1.50),(.88,1.20),(.80,1.02),(.30,1.00),(.16,1.10),(.10,1.32),(.02,1.40),(.02,.62)],.022,O,x=s*.86,bev=.004); sweep([(s*.86,1.50,.94),(s*.86,1.22,.88),(s*.86,1.03,.80),(s*.86,1.01,.32),(s*.86,1.10,.17),(s*.86,1.32,.10)],.013,O,n=6)
box(1.72,.03,1.02,0,.98,.52,O,bev=0); box(1.72,.78,.025,0,1.37,.02,O,bev=.004); box(1.36,.13,.44,0,1.15,.28,'seat',bev=.03); box(1.36,.42,.11,0,1.42,.10,'seat',bev=.03,rot=(.13,0,0)); box(1.46,.20,.05,0,1.46,.99,O,bev=.01); [lathe([(0,.045),(.012,.043)],'dial',at=(x,1.47,.962),axis=(0,0,-1),n=14) for x in(-.10,.02,.14)]
o=lathe([(0,.0)],S) if 0 else None; sweep([(-.40+.205*math.cos(a),1.50+.205*math.sin(a)*.86,.60-.205*math.sin(a)*.5) for a in np.linspace(0,2*math.pi,25)[:-1]],.013,'black',n=6,closed=True); sweep([(-.40,1.50,.60),(-.40,1.20,.98)],.02,'black',n=8); [sweep([(-.40,1.50,.61),(-.40+.2*math.cos(a),1.50+.17*math.sin(a),.60-.1*math.sin(a))],.008,'black',n=5) for a in(.5,2.6,4.7)]; sweep([(.05,1.0,.72),(.06,1.30,.62)],.010,S,n=6); lathe([(-.02,.008),(0,.022),(.02,.008)],'black',at=(.06,1.31,.615),n=8)
for (a,b) in(((-.80,1.60),(.80,1.60)),((-.80,2.10),(.80,2.10)),((-.80,1.60),(-.80,2.10)),((0,1.60),(0,2.10)),((.80,1.60),(.80,2.10))): sweep([(a[0],a[1],1.06-.10*(a[1]-1.6)),(b[0],b[1],1.06-.10*(b[1]-1.6))],.018,O,n=6)
ext([(1.057,1.62),(1.063,1.62),(1.012,2.09),(1.006,2.09)],.76,'glass',x=.40,bev=0); new('shard',[(-.78,1.62,1.056),(-.42,1.62,1.056),(-.52,1.71,1.047),(-.55,1.90,1.028),(-.66,1.84,1.034),(-.78,2.05,1.012)],[(0,1,2),(0,2,4),(2,3,4),(0,4,5)],'glass'); new('shard',[(-.02,2.09,1.01),(-.02,1.93,1.026),(-.16,2.0,1.018),(-.25,2.09,1.01)],[(0,1,2),(0,2,3)],'glass')
G=[]
for z in np.linspace(1.07,-.04,9):
    u=(1.07-z)/1.11; G.append([(x,(2.13+.07*math.sin(u*math.pi)-.10*u*0)-.05*math.sin(u*math.pi)*(1-abs(x)/.9)-.02*abs(x)**3+.008*math.sin(x*11+z*9) if abs(x)<.86 else 2.10-.16*(abs(x)-.86)/.03-.04*(math.sin(z*9+x)+1)*.5,z) for x in(-.89,-.875,-.80,-.6,-.4,-.2,0,.2,.4,.6,.80,.875,.89)])
grid(G,'canvas',60,.008); G=[[(x,y,.0-.012*math.sin(x*7+y*3)-.02*(1.75-y)) for x in np.linspace(-.87,.87,9)] for y in(2.10,1.95,1.78,1.66)]; grid(G,'canvas',60,.008)
# ---- the body: steel floor and sills, wooden rails, tailgate hanging
Z0,Z1=-.12,-3.36; ZL=Z0-Z1; box(2.10,.05,ZL,0,1.12,(Z0+Z1)/2,O,bev=.004); [box(2.06,.09,.06,0,1.05,z,S,bev=.004) for z in np.linspace(Z0-.2,Z1+.2,8)]; box(2.02,.022,ZL-.02,0,1.156,(Z0+Z1)/2,'plank',bev=0); box(2.14,.62,.03,0,1.44,Z0-.0,O,bev=.004)
for x in np.linspace(-.9,.9,7): box(.05,.60,.02,x,1.44,Z0+.022,O,bev=.004)
for s in(1,-1):
    ext([(Z0,1.10),(Z0,1.47),(Z1,1.47),(Z1,1.10)],.022,O,x=s*1.05,bev=.003); box(.05,.05,ZL,s*1.06,1.47,(Z0+Z1)/2,O,bev=.010); box(.04,.07,ZL,s*1.065,1.10,(Z0+Z1)/2,O,bev=.006)
    for k,z in enumerate(np.linspace(Z0-.12,Z1+.12,6)):
        box(.05,.40,.075,s*1.075,1.28,z,O,bev=.006); lean=.0 if not(s>0 and k==5) else .10; box(.035,.62,.065,s*1.045,1.74,z,'plank',bev=.004,rot=(lean,0,0))
    for j in range(4):
        y=1.60+j*.142; a,b=Z0-.05,Z1+.05
        if s>0 and j==2: a,b=Z0-.05,-1.95
        if s<0 and j==3: a=-.95
        box(.024,.118,a-b,s*1.015,y,(a+b)/2,'plank',bev=.004,rot=(0 if not(s>0 and j==2) else -.035,0,0))
    if s>0: box(.024,.118,1.15,s*1.12,1.05,-2.75,'plank',bev=.004,rot=(.55,.1,.2))
    sweep([(s*1.0,1.45,Z1-.0),(s*1.0,1.20,Z1-.10),(s*.98,.96,Z1-.09),(s*.96,.80,Z1-.05)],.009,S,n=5); box(.10,.09,.05,s*.88,1.00,Z1-.02,'lamp',bev=.01)
o=box(2.02,.46,.028,0,.86,Z1-.055,O,bev=.004,rot=(.10,0,0)); [box(.05,.44,.022,x,.86,Z1-.085,O,bev=.004,rot=(.10,0,0)) for x in(-.9,-.45,0,.45,.9)]
for s in(1,-1): box(.52,.02,1.9,s*.82,1.02,-2.1,O,bev=0); box(.50,.42,.012,s*.80,.78,Z1+.14,'rubber',bev=0,rot=(.06,0,0))
# ---- hoops, and what the wind has left of the tilt
HZ=np.linspace(Z0-.10,Z1+.10,5); bow=lambda u,h=.0:(lambda x,y:(x,y+h))(1.02*math.copysign(min(1,abs(math.cos(u))**.42),math.cos(u)),1.98+.74*math.sin(u)**.55 if math.sin(u)>0 else 1.98)
for k,z in enumerate(HZ): t=.0 if k!=3 else .16; sweep([(x*1.0,y,z-t*(y-1.98)) for x,y in(bow(u) for u in np.linspace(0,math.pi,21))],.016,S,n=6); [sweep([(s*1.03,1.45,z),(s*1.02,1.98,z)],.016,S,n=6) for s in(1,-1)]
G=[]; zs=np.linspace(Z0+.03,HZ[3]-.45,34); us=np.linspace(-.02,math.pi+.02,39); keep=[]
for z in zs:
    q=(Z0-.10-z)/(HZ[0]-HZ[1]); w=abs(math.sin(q*math.pi)); row=[]
    for u in us:
        x,y=bow(min(max(u,0),math.pi)); up=max(0,math.sin(u)); sag=w*(.085*up**1.5+.0); x*=1+.014+.088*min(1,max(0,(.62-up)/.40))-(w*.05*(1-up**4))*(up>.5); y+=.022-sag+.010*math.sin(z*17+u*5)*up
        if up<.18: y-=(.18-up)*(2.6+.5*math.sin(z*5.3)+.35*math.sin(z*13+x)); x+=math.copysign(.028*math.sin(z*8)+.016*math.sin(z*19+1)+.02,x)
        row.append((x,y,z+.012*math.sin(u*9)))
    G.append(row)
P=np.array(G); m,n=P.shape[:2]; F=[]
for j in range(m-1):
    for i in range(n-1):
        z=zs[j]; e=(HZ[2]-z)/.9+.55*math.sin(us[i]*3.1+.6)+.30*math.sin(us[i]*7.3)+.22*math.sin(us[i]*15+2)   # torn back from the rear
        hole=(us[i]>2.05 and us[i]<2.5 and -1.0>z>-1.35 and (us[i]*7+z*5)%1>.1)
        if e<.62 and not hole: F.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i))
o=new('tilt',P.reshape(-1,3),F,'canvas','body',0,2,60); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); q=o.modifiers.new('k','SOLIDIFY'); q.thickness=.014; q.offset=0; apply(o)
# ---- what it was carrying
def crate(x,y,z,r,open_=0,sc=1):
    w,h,d=.46*sc,.24*sc,.32*sc; n0=len(OBJ)
    if open_: box(w,.015,d,0,.008,0,'crate',bev=.002); [box(w,h,.018,0,h/2,q*(d/2-.009),'crate',bev=.003) for q in(1,-1)]; [box(.018,h,d-.04,q*(w/2-.009),h/2,0,'crate',bev=.003) for q in(1,-1)]; box(w,.016,d,.10,.03,d*.86,'crate',bev=.003,rot=(1.1,.2,0))
    else: box(w,h,d,0,h/2,0,'crate',bev=.004); [box(w+.012,.05,.016,0,h*v,q*(d/2+.006),'crate',bev=.003) for q in(1,-1) for v in(.14,.86)]; [box(.016,h,.045,q*(w/2+.007),h/2,v,'crate',bev=.003) for q in(1,-1) for v in(-d*.36,d*.36)]
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Y'); [ob.data.transform(T) for ob in OBJ[n0:]]
crate(-.62,1.17,-.42,.05); crate(-.60,1.17,-.80,-.08); crate(-.62,1.41,-.55,.22); crate(.10,1.17,-.45,1.5); crate(.55,1.17,-1.35,.7,1); crate(-.35,1.17,-2.35,.4,0)
def can(x,y,z,r): n0=len(OBJ); box(.16,.44,.34,0,.22,0,O,bev=.035); [box(.018,.03,.17,q,.475,0,O,bev=.006) for q in(-.045,0,.045)]; lathe([(0,.035),(.03,.03)],O,at=(0,.45,.12),axis='y',n=10); T=Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Y'); [ob.data.transform(T) for ob in OBJ[n0:]]
can(-.95,.62,.66,.02); can(.95,.62,.0,0)
# ---- one wheel, the game sets out ten
lathe([(-.075,.27),(-.10,.33),(-.105,.42),(-.085,.458),(-.045,.468),(.045,.468),(.085,.458),(.105,.42),(.10,.33),(.075,.27)],'rubber','wheel',axis='x',n=40,cap=False); lathe([(.085,.012),(.085,.055),(.05,.075),(.045,.12),(.060,.17),(.045,.225),(.070,.262),(.085,.275),(.078,.283),(-.078,.283),(-.085,.275),(-.070,.258),(.020,.225),(.030,.17),(.018,.11),(.018,.02)],O,'wheel',axis='x',n=30); [pin(.045,.066,.10*math.cos(a),.10*math.sin(a),.012,S,'wheel',6) for a in np.linspace(0,2*math.pi,7)[:-1]]
print('pieces',len(OBJ)); finish('truck',['od','steel','black','glass','canvas','plank','seat','dial','rubber','lamp','crate'],2048,aodist=.7,rays=36,ground=0.0,margin=.0016,keep=('canvas','rubber'),estep=.010,dens=dict(wheel=1.6,steel=.55,crate=1.25,rubber=.9))
