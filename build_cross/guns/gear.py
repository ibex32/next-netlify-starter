import sys; sys.path[:0]=['/home/claude/trench/guns']; from kit import *; from proplib import finish,fb; import numpy as np
reset(); OBJ.clear(); rng=np.random.default_rng(6); PN=('box','etool','can','blanket','mess','bough','band')
def grid(P,mat,part,thick,ang=60):
    P=np.asarray(P); m,n=P.shape[:2]; F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)]; o=new('grid',P.reshape(-1,3),F,mat,part,0,2,ang); q=o.modifiers.new('k','SOLIDIFY'); q.thickness=thick; q.offset=1; apply(o); return o
# ---- a wooden ration case, lid off to one side, two dinner boxes left in it
w,h,d=.44,.27,.30
box(w,.014,d,0,.007,0,'wood','box',.002); [box(w,h,.016,0,h/2,q*(d/2-.008),'wood','box',.003) for q in(1,-1)]; [box(.016,h,d-.034,q*(w/2-.008),h/2,0,'wood','box',.003) for q in(1,-1)]; [box(.03,h-.02,.03,q*(w/2-.031),h/2,r*(d/2-.031),'wood','box',.002) for q in(1,-1) for r in(1,-1)]
for a in(-.11,0,.11): box(.105,.012,d+.03,a+.09,h+.012+.03*(a>0),.03,'wood','box',.002,(0,.35,.12))
box(.165,.05,.10,-.08,.07,.04,'karton','box',.002,(0,.2,0)); box(.165,.05,.10,-.05,.12,-.03,'karton','box',.002,(.1,-.5,.05)); sweep([(-w/2-.001,.17,-.05),(-w/2-.03,.175,-.045),(-w/2-.03,.175,.045),(-w/2-.001,.17,.05)],.006,'rope','box',6)
# ---- M1943 entrenching tool, stood where it was last used: blade down
pts=[(-.075,.0),(-.078,-.09),(-.066,-.155),(-.036,-.200),(0,-.215),(.036,-.200),(.066,-.155),(.078,-.09),(.075,.0),(.03,.012),(-.03,.012)]
V=[];F=[]
for s_ in(0,1):
    for x,y in pts: V.append((x,y,(x*x*3.2+(y+.1)**2*.6)+(.0035 if s_ else 0)))
n=len(pts); F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]; new('blade',V,F,'od','etool',.0008,2,40); sweep([(0,-.10,.010),(0,.02,.012)],.009,'od','etool',8); lathe([(-.018,.019),(-.012,.023),(.022,.023),(.03,.018)],'od','etool',at=(0,.035,.012),axis='y',n=16); lathe([(.06,.0135),(.12,.0125),(.30,.0125),(.42,.0140),(.47,.0165),(.485,.012)],'handle','etool',at=(0,0,.012),axis='y',n=14)
# ---- .30 ammunition can
box(.095,.175,.255,0,.0875,0,'od','can',.006); box(.099,.022,.259,0,.182,0,'od','can',.005); box(.018,.05,.03,0,.165,.135,'od','can',.003); sweep([(0,.195,-.075),(0,.222,-.055),(0,.222,.055),(0,.195,.075)],.006,'od','can',6); [box(.099,.012,.010,0,y,z,'od','can',.002) for y in(.03,.14) for z in(-.128,.128)]
# ---- a wool blanket, pulled round somebody and let fall: heaped at the back, trailing forward
G=[]
for j,v in enumerate(np.linspace(0,1,30)):
    row=[]
    for i,u in enumerate(np.linspace(0,1,36)):
        x=(u-.5)*1.15*(1-.22*math.sin(v*2.6))+.05*math.sin(v*9+u*3); z=(v-.5)*.85+.05*math.sin(u*8+v*2); p=np.array([[u*1.9,v*1.7,.3]]); e=(1-(abs(u-.5)*2)**6)*(1-(abs(v-.5)*2)**8); y=e*(.030+.17*fb(p,1.9,2)[0]**1.6*1.8+.10*max(0,1-v*2.2)**1.2)+e*.085*(1-abs(2*fb(p+3,3.1,2)[0]-1))**7+e*.030*(1-abs(2*fb(p+5,7,2)[0]-1))**4; row.append((x,.006+y,z))
    G.append(row)
grid(G,'wool','blanket',.006,70)
# ---- mess tin and a canteen cup
lathe([(.0,.060),(.004,.066),(.055,.069),(.057,.072),(.057,.067),(.006,.063),(.005,.002)],'tin','mess',at=(0,0,0),axis='y',n=24); sweep([(.066,.045,0),(.10,.050,.0),(.16,.040,.004),(.20,.035,.004)],.006,'tin','mess',6,.5); lathe([(0,.044),(.004,.048),(.085,.050),(.087,.053),(.087,.048),(.006,.046),(.005,.002)],'tin','mess',at=(-.17,0,.04),axis='y',n=20); sweep([(-.122,.07,.04),(-.092,.066,.04),(-.090,.03,.04),(-.122,.02,.04)],.005,'tin','mess',6,.5)
# ---- a dropped bandolier and loose clips
for k in range(6): a=k*.42; x,z=.17*math.sin(a),.17*math.cos(a)-.05; box(.082,.026,.060,x,.014,z,'web','band',.008,(0,a+math.pi/2,rng.normal(0,.12)))
sweep([(-.05,.006,.12),(-.16,.005,.16),(-.22,.006,.08),(-.20,.005,-.03),(-.10,.006,-.08)],.013,'web','band',6,.25); [ [lathe([(0,.0060),(.049,.0055),(.055,.0036),(.063,.0036),(.078,.0008)],'brass','band',at=(.02+j*.0115,.007+.011*(j%2),-.22-.0),axis=(0,0,-1),n=8) for j in range(4)] for _ in(0,)]
# ---- cut spruce to lie on: twigs, each a spine with its needles as two crossed vanes
TW=[]
def twig(p,a,L,up,part='bough'):
    n=7; path=[]; x,y,z=p
    for i in range(n): t=i/(n-1); path.append((x+math.sin(a+.25*t)*L*t,y+up*math.sin(t*2.6)*L*.35+.004,z+math.cos(a+.25*t)*L*t))
    sweep(path,.0026,'handle',part,4); [TW.append((*(np.array(path[i])*(1-t)+np.array(path[i+1])*t),(i+t)/(n-1)*L,.026*(1-.55*(i+t)/(n-1)))) for i in range(n-1) for t in np.linspace(0,.9,10)]
    for q in(0,1.1,-1.1):
        V=[];F=[]
        for i,(X,Y,Z) in enumerate(path): wd=.027*(1-.55*i/(n-1)); s_=math.cos(a)*math.cos(q),math.sin(q),-math.sin(a)*math.cos(q); V+=[(X-s_[0]*wd,Y-s_[1]*wd,Z-s_[2]*wd),(X+s_[0]*wd,Y+s_[1]*wd,Z+s_[2]*wd)]
        for i in range(n-1): F.append((i*2,i*2+1,i*2+3,i*2+2))
        new('vane',V,F,'needle',part,0,2,60)
for k in range(11):
    a=rng.uniform(-.7,.7)+(math.pi if k%2 else 0); x,z=rng.uniform(-.38,.38),rng.uniform(-.25,.25)-.3*math.cos(a); L=rng.uniform(.45,.65); twig((x,.012+.006*k,z),a,L,.12)
    for j in range(5): t=.18+.16*j; s_=1 if j%2 else -1; twig((x+math.sin(a+.12)*L*t,.016+.006*k,z+math.cos(a+.12)*L*t),a+s_*.75,L*.42*(1-t*.6),.10)
np.save('/tmp/twigs.npy',np.array(TW)); print('pieces',len(OBJ)); finish('gear',['wood','karton','rope','od','handle','wool','tin','web','brass','needle'],2048,aodist=.18,rays=36,ground=None,margin=.0022,cull=40,keep=('needle','wool'),partn=PN,dens=dict(blanket=.42,bough=.8,needle=1.7,etool=1.1,can=1.1,mess=1.2,band=1.3))
