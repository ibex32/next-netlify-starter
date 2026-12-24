import sys; sys.path[:0]=['/home/claude/trench/guns']; from kit import *; from proplib import finish,fb; import numpy as np
reset(); OBJ.clear(); rng=np.random.default_rng(2)
# hull sides lean in above .95 and out below: a point on them, by height and which side
def side(y,z,s,off=0):
    t=(y-.95)/.57 if y>.95 else (.86-y)/.48; hw=(.97-.31*t if y>.95 else .97-.47*max(0,t)); f=1-.10*max(0,abs(z)-.6); return s*(hw*f+off)
def slab_(pts,z,s,th,mat='panzer',bev=.004):   # a plate lying on the leaning upper side
    V=[];F=[]
    for o_ in(.0,th):
        for y,dz in pts: V.append((side(y,z+dz,s,o_*.88),y+o_*.48,z+dz))
    n=len(pts); F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]; o=new('plate',V,F,mat,'body',bev,2,30); return o
for s in(1,-1):
    slab_([(1.01,-.02),(1.01,.52),(1.44,.44),(1.44,.04)],.06,s,.018); [slab_([(y,.0),(y,.10),(y+.045,.10),(y+.045,.0)],.52,s,.034,bev=.006) for y in(1.08,1.32)]; sweep([(side(1.22,.16,s,.03),1.24,.13),(side(1.22,.16,s,.065),1.27,.13),(side(1.22,.16,s,.065),1.27,.22),(side(1.22,.16,s,.03),1.24,.22)],.008,'dark','body',6)
    slab_([(1.02,-.30),(1.02,.30),(1.36,.24),(1.36,-.24)],-.62,s,.016); [slab_([(1.06+.055*k,-.24),(1.06+.055*k,.24),(1.085+.055*k,.24),(1.085+.055*k,-.24)],-.62,s,.034,bev=.003) for k in range(5)]
    # cans in a strap rack over the step
    for k,z in enumerate((-.16,.02,.20)):
        x=s*1.06; box(.155,.44,.165,x,1.10-.22,z,'can' if not(s<0 and k==1) else 'panzer','body',.030); [box(.09,.026,.016,x,1.125,z+q,'can','body',.005) for q in(-.04,0,.04)]; lathe([(0,.030),(.028,.026)],'can','body',at=(x+s*.03,1.095,z+.055),axis='y',n=9); [box(.004,.30,.012,x+s*.078,.88,z,'can','body',.001,(q,0,0)) for q in(.42,-.42)]
    strap([(s*1.152,.80,-.30),(s*1.155,.80,0),(s*1.152,.80,.34)],.012,.03,'dark','body'); strap([(s*1.152,1.0,-.30),(s*1.155,1.0,0),(s*1.152,1.0,.34)],.012,.03,'dark','body')
    lathe([(-.03,.075),(.0,.088),(.075,.086),(.080,.078)],'panzer','body',at=(s*.60,1.12,1.80),n=20); box(.09,.014,.02,s*.60,1.12,1.885,'dark','body',.003); sweep([(s*.60,1.10,1.70),(s*.60,1.0,1.62)],.02,'panzer','body',8)
    sweep([(s*.44,1.42,1.02),(s*.62,1.56,1.0),(s*.80,1.60,.99)],.008,'dark','body',6); box(.10,.075,.012,s*.86,1.62,.99,'glass','body',.004)
    sweep([(s*.98,.90,1.98),(s*.99,1.16,2.0)],.009,'dark','body',6); lathe([(-.02,.004),(0,.022),(.02,.004)],'white','body',at=(s*.99,1.17,2.0),axis='y',n=10)
# tow cable looped along the left flank, tools on the right
P=[(side(.99,z,1,.030),.985+.030*math.sin(z*7),z) for z in np.linspace(-1.35,1.15,16)]; sweep(P,.013,'cable','body',8); [sweep([(P[k][0],P[k][1]+.055*math.sin(a),P[k][2]+q*(.06-.06*math.cos(a))) for a in np.linspace(0,2*math.pi,12)[:-1]],.012,'cable','body',7,closed=True) for k,q in((0,-1),(-1,1))]
lathe([(-.42,.013),(.36,.014)],'wood','body',at=(side(.99,.75,-1,.035),.99,.62),n=10); loft([(.98,.99,.012,.09,3),(1.14,.99,.010,.105,3),(1.26,.99,.006,.05,2.5)],'dark','body',n=16); OBJ[-1].data.transform(Matrix.Translation((side(.99,.95,-1,.04),0,0))@Matrix.Rotation(1.25,4,'Z')@Matrix.Translation((0,-.99,0))); OBJ[-1].data.transform(Matrix.Translation((0,.99,0)))
# rear deck: a rolled sheet, a crate, bedrolls, the exhaust
def roll(x0,x1,y,z,r,mat):
    G=[];
    for x in np.linspace(x0,x1,15): e=min(1,(min(x-x0,x1-x)+.02)/.06)**.5; G.append((x,r*(e*(1+.09*math.sin(x*21)+.05*math.sin(x*47)))))
    lathe([(a,b) for a,b in G],mat,'body',at=(0,y,z),axis='x',n=18); [lathe([(q-.012,r*1.07),(q+.012,r*1.07)],'strap','body',at=(0,y,z),axis='x',n=18) for q in(x0+.22*(x1-x0),x1-.22*(x1-x0))]
roll(-.50,.50,1.50,-1.60,.105,'canvas'); roll(-.42,.30,1.55,-1.36,.080,'wool'); box(.34,.20,.26,.30,1.62,-1.12,'wood','body',.005); box(.35,.022,.27,.30,1.72,-1.12,'wood','body',.003)
# hatches and lids on top and front
box(.52,.016,.34,0,1.30,1.12,'panzer','body',.005,(.36,0,0)); [box(.05,.03,.07,q,1.345,1.02,'panzer','body',.005,(.36,0,0)) for q in(-.18,.18)]; box(.50,.016,.52,0,1.525,-.95,'panzer','body',.005,(-.0,0,0)); [box(.44,.014,.03,0,1.545,-1.13+.07*k,'dark','body',.003) for k in range(6)]
sweep([(-.52,1.52,-.72),(-.54,2.1,-.75),(-.60,3.3,-.90)],.006,'dark','body',5); lathe([(0,.03),(.10,.024)],'dark','body',at=(-.52,1.50,-.72),axis='y',n=10); box(.42,.11,.012,0,.735,2.275,'plate','body',.003)
finish('carkit',['panzer','can','dark','glass','white','cable','wood','canvas','wool','strap','plate'],1024,aodist=.25,rays=40,ground=0.0,margin=.004,cull=60,keep=('canvas','wool'))
