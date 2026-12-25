"""What a farm leaves lying about: pump and trough, milestone, plough, pram on its side, suitcase, chair, churn. Seven parts, one painted surface. y up, z towards whoever is looking."""
import sys; sys.path[:0]=['/home/claude/trench/guns']; from kit import *; import kit; from proplib import finish; import numpy as np, json
from cnoise import fbm as fb_
reset(); OBJ.clear(); S='iron'; W='wood'; TAU=2*math.pi; rng=np.random.default_rng(2); PN=('pump','kmstone','plough','pram','case','chair','churn')
def grid(P,mat,part,ang=50,thick=0,closed=False,cap=True):
    P=np.asarray(P,float); m,n=P.shape[:2]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n if closed else n-1)]
    if closed and cap: F+=[tuple(range(n))[::-1],tuple((m-1)*n+i for i in range(n))]
    o=new('grid',P.reshape(-1,3),F,mat,part,0,2,ang)
    if thick: q=o.modifiers.new('k','SOLIDIFY'); q.thickness=thick; q.offset=0; apply(o)
    return o
def since(n0,T): [o.data.transform(T) for o in OBJ[n0:]]
def rough(o,a,f=6):      # hand-dressed stone: subdivide and push about
    m=o.modifiers.new('s','SUBSURF'); m.subdivision_type='SIMPLE'; m.levels=3; apply(o); me=o.data; P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); q=np.stack([fb_(P[None]*f+k*7.3,1.,3)[0] for k in range(3)],-1)-.5; P+=q*a*2; me.vertices.foreach_set('co',P.ravel()); return o
def wheel(R,rim,sp,hub,x,y,z,ax,part,mat=S,n=28,tyre=None,rs=.006,rw=.03):
    lathe([(-rw,R-rim),(-rw,R),(rw,R),(rw,R-rim)],mat,part,(x,y,z),ax,n,cap=False); lathe([(rw,R-rim),(-rw,R-rim)],mat,part,(x,y,z),ax,n,cap=False)
    if tyre: lathe([(-tyre,R-.002),(-tyre*.7,R+tyre*.8),(0,R+tyre*1.2),(tyre*.7,R+tyre*.8),(tyre,R-.002)],'rubber',part,(x,y,z),ax,n,cap=False)
    a=Vector(ax).normalized(); u=a.orthogonal().normalized(); v=a.cross(u); c=Vector((x,y,z)); lathe([(-rw*1.5,hub*.8),(-rw*1.4,hub),(rw*1.4,hub),(rw*1.6,hub*.6)],mat,part,(x,y,z),ax,12)
    for k in range(sp): t=k/sp*TAU+.2; d=u*math.cos(t)+v*math.sin(t); sweep([c+d*hub*.8,c+d*(R-rim*.5)],rs,mat,part,n=5)
# ================= pump and trough
p='pump'; L,D_,H_=1.62,.70,.50

def ring(hx,hz,y,r=.03,n=22):
    P=[]
    for (ax,az),(bx,bz) in zip(((-1,-1),(1,-1),(1,1),(-1,1)),((1,-1),(1,1),(-1,1),(-1,-1))):
        for t in np.linspace(0,1,n)[:-1]: P.append((hx*(ax+(bx-ax)*t),y,.42+hz*(az+(bz-az)*t)))
    P=np.array(P); q=np.stack([fb_(P[None].astype(np.float32)*5+k*7.3,1.,3)[0] for k in range(3)],-1)-.5; return P+q*.022
G=[ring(L/2,D_/2,y) for y in(-.04,.10,.22,.34,.44,.475)]+[ring(L/2-.012,D_/2-.012,.492),ring(L/2-.035,D_/2-.035,.50),ring(L/2-.075,D_/2-.075,.501),ring(L/2-.105,D_/2-.105,.494),ring(L/2-.12,D_/2-.12,.47),ring(L/2-.13,D_/2-.13,.40),ring(L/2-.14,D_/2-.14,.33)]; grid(G,'stone',p,50,closed=True,cap=False)
G=[[(x,.385+.006*math.sin(x*9+z*13),z) for x in np.linspace(-L/2+.115,L/2-.115,15)] for z in np.linspace(.42+D_/2-.105,.42-D_/2+.105,8)]; grid(G,'ice',p)
o=box(.225,1.34,.225,0,.66,-.12,W,p,bev=.012); [box(.245,.03,.245,0,y,-.12,S,p,bev=.004) for y in(.30,.98)]; box(.30,.05,.30,0,1.345,-.12,W,p,bev=.012); V=[(-.15,1.37,-.27),(.15,1.37,-.27),(.15,1.37,.03),(-.15,1.37,.03),(0,1.50,-.12)]; new('cap',V,[(0,1,2,3),(0,4,1),(1,4,2),(2,4,3),(3,4,0)],W,p,.004)
sweep([(0,.80,-.02),(0,.80,.10),(0,.79,.20),(0,.755,.27),(0,.69,.295)],.032,S,p,n=12,round_=12); lathe([(-.02,.055),(.012,.055),(.02,.04)],S,p,(0,.80,-.005),n=16); lathe([(-.012,.040),(.012,.042)],S,p,(0,.70,.294),axis=(0,-1,.25),n=14); sweep([(0,.815,.235),(0,.835,.245),(0,.83,.262)],.007,S,p,n=6)      # spout with a hook for the pail
sweep([(.10,1.17,-.12),(.17,1.17,-.12)],.018,S,p,n=8); [box(.012,.14,.05,.125+q,1.15,-.12,S,p,bev=.004) for q in(0,.045)]; sweep([(.148,1.23,.06),(.148,1.20,-.05),(.148,1.165,-.12),(.150,1.05,-.24),(.155,.86,-.33),(.158,.66,-.355),(.158,.55,-.34),(.158,.50,-.30)],.0155,S,p,n=9,round_=20); lathe([(0,.012),(.02,.024),(.04,.012)],S,p,(.158,.485,-.285),axis=(0,-.5,.6),n=12); sweep([(.148,1.225,.055),(.10,1.30,.03),(0,1.33,-.05)],.008,S,p,n=6)
# an iron pail, frozen to the ground
n0=len(OBJ); lathe([(0,.105),(.005,.108),(.25,.140),(.255,.146),(.26,.140),(.25,.134),(.10,.115)],'zinc',p,axis='y',n=28,cap=False); lathe([(.10,.115),(.10,.002)],'ice',p,axis='y',n=20,cap=False); sweep([(.142*math.cos(a),.235+.02-.10*math.sin(a),.142*math.sin(a)*.9) for a in np.linspace(0,math.pi,13)],.0045,S,p,n=6); since(n0,Matrix.Translation((.62,.0,.95))@Matrix.Rotation(.10,4,'X'))
# ================= the milestone
p='kmstone'; pts=[(-.19,-.30),(.19,-.30),(.185,.50)]+[(.185*math.cos(a),.52+.20*math.sin(a)) for a in np.linspace(.12,math.pi-.12,13)]+[(-.185,.50)]
o=ext(pts,.215,'milestone',p,bev=.016); solidify(o); o.data.transform(Matrix.Rotation(math.pi/2,4,'Y')); m=o.modifiers.new('t','TRIANGULATE'); apply(o); rough(o,.0055,9)
# ================= a wheeled plough
p='plough'
sweep([(0,.62,1.10),(0,.64,.60),(0,.62,.10),(0,.54,-.35),(0,.44,-.62)],.034,S,p,n=8,flat=.55); box(.030,.42,.09,0,.36,-.02,S,p,bev=.006,rot=(.12,0,0)); box(.030,.36,.08,0,.34,-.42,S,p,bev=.006,rot=(-.1,0,0)); box(.05,.035,.92,-.02,.045,-.12,S,p,bev=.008)
G=[]
for u in np.linspace(0,1,17):      # the mouldboard: a twist from flat share to a turned-over top
    row=[]
    for v in np.linspace(0,1,9): tw=u*1.25; h=.02+v*(.20+.17*u)*math.cos(tw*.35); row.append((.02+.035*math.sin(v*2.2)*(1-u)+v*.30*u*math.sin(tw)+.02*u,h+.03*u,.42-u*.98+v*.10*(1-u)))
    G.append(row)
grid(G,'share',p,50,.011); new('point',[(.0,.0,.62),(.17,.02,.24),(.015,.12,.30),(0,.0,.24)],[(0,1,2),(0,2,3),(0,3,1),(1,3,2)],'share',p,.003); ext([(.52,.66),(.60,.66),(.56,.10),(.50,.02)],.016,S,p,x=0,bev=.003); box(.07,.07,.05,0,.64,.565,S,p,bev=.008)
for s in(1,-1): sweep([(s*.03,.42,-.40),(s*.10,.60,-.68),(s*.21,.82,-1.02),(s*.28,.94,-1.32),(s*.29,.955,-1.50)],.021,W,p,n=9,round_=18); lathe([(-.09,.021),(-.06,.026),(.05,.025),(.07,.018)],W,p,(s*.291,.957,-1.50),axis=(0,.05,-1),n=10)
sweep([(.155,.71,-.85),(-.155,.71,-.85)],.012,S,p,n=7); sweep([(-.36,.30,1.12),(.38,.30,1.12)],.018,S,p,n=8); wheel(.30,.012,8,.045,-.34,.30,1.12,(1,0,0),p,n=30,rs=.009,rw=.032); wheel(.225,.012,7,.042,.36,.225,1.16,(1,0,0),p,n=28,rs=.009,rw=.032); sweep([(.36,.225,1.16),(.30,.30,1.12)],.016,S,p,n=6)
for s in(1,-1): box(.022,.46,.035,s*.10,.50,1.12,S,p,bev=.004)
box(.26,.035,.05,0,.72,1.12,S,p,bev=.006); sweep([(.0,.60,1.12),(0,.80,1.12)],.012,S,p,n=8); lathe([(0,.012),(.01,.028),(.02,.012)],S,p,(0,.80,1.12),axis='y',n=10); sweep([(0,.33,1.14),(0,.31,1.30),(.02,.10,1.42),(.10,.02,1.52),(.02,.015,1.60),(-.06,.02,1.52)],.009,S,p,n=6,round_=20)
# ================= the pram, gone over on its side
p='pram'; n0=len(OBJ); G=[]
for t in np.linspace(-1,1,21):
    e=(1-abs(t)**3.2)**.5 if abs(t)<1 else 0.02; top_=.0+.05*abs(t)**2; bot=-.27*max(e,.05); w=.195*max(e,.12)**.45; row=[]
    for a in np.linspace(0,math.pi,15): row.append((w*math.copysign(abs(math.cos(a))**.55,math.cos(a)),top_+(bot-top_)*abs(math.sin(a))**.7,t*.42))
    G.append(row)
grid(G,'coach',p,60,.010); rim=[(r[0][0]*1.02,r[0][1]+.004,r[0][2]) for r in G]+[(r[-1][0]*1.02,r[-1][1]+.004,r[-1][2]) for r in G[::-1]]; sweep(rim,.010,'coach',p,n=6,closed=True)
G=[]
for k,b in enumerate(np.linspace(.12,1.62,13)):      # the hood, half up, its cloth sagging between the hoops
    sg=.020*(1-abs(math.cos(k/12*math.pi*4))); R=.36-sg; row=[]
    for a in np.linspace(0,math.pi,15): x=.200*math.copysign(abs(math.cos(a))**.45,math.cos(a)); h=abs(math.sin(a))**.6*R; row.append((x*(1-sg),.02+h*math.sin(b),-.14-h*math.cos(b)))
    G.append(row)
grid(G,'hide',p,60,.006); 
for b in(.12,.62,1.12,1.62): sweep([(.198*math.copysign(abs(math.cos(a))**.45,math.cos(a)),.02+abs(math.sin(a))**.6*.352*math.sin(b),-.14-abs(math.sin(a))**.6*.352*math.cos(b)) for a in np.linspace(0,math.pi,15)],.006,S,p,n=5)
for s in(1,-1):
    sweep([(s*.17,-.40,.36),(s*.17,-.41,-.36)],.009,'chrome',p,n=7)
    for z,d in((.36,1),(-.36,-1)): sweep([(s*.17,-.40,z),(s*.17,-.385,z+d*.12),(s*.175,-.27,z+d*.175),(s*.18,-.15,z+d*.14),(s*.185,-.09,z+d*.04)],.008,'chrome',p,n=6,round_=16)
    sweep([(s*.17,-.06,-.36),(s*.175,.06,-.56),(s*.175,.17,-.74)],.009,'chrome',p,n=7,round_=8)
lathe([(-.18,.013),(-.17,.017),(.17,.017),(.18,.013)],'bone',p,(0,.17,-.745),axis='x',n=12)
for z in(.33,-.33):
    sweep([(-.235,-.42,z),(.235,-.42,z)],.008,'chrome',p,n=7)
    for s in(1,-1):
        if not(s>0 and z>0): wheel(.175,.010,16,.018,s*.225,-.42,z,(1,0,0),p,'chrome',30,.009,.0018,.008)
G=[[(.17*u*(1-.3*abs(v)**6),-.13+.035*(1-u*u)*(1-v*v)+.012*math.sin(u*6+v*9),-.05+v*.30) for u in np.linspace(-1,1,9)] for v in np.linspace(-1,1,13)]; grid(G,'linen',p,60,.02)
since(n0,Matrix.Translation((.10,.21,0))@Matrix.Rotation(.10,4,'X')@Matrix.Rotation(-1.42,4,'Z')); n1=len(OBJ); wheel(.175,.010,16,.018,0,0,0,(0,1,0),p,'chrome',30,.009,.0018,.008); since(n1,Matrix.Translation((.80,.035,.42))@Matrix.Rotation(.12,4,'X'))
G=[[(-.30+u*.26+.02*math.sin(v*7),.012+.028*max(0,math.sin(u*7+v*3))*max(0,1-u*u*v*v),.36+v*.22+.03*math.sin(u*5)) for u in np.linspace(-1,1,15)] for v in np.linspace(-1,1,13)]; grid(G,'linen',p,60,.008)
# ================= the suitcase, burst
p='case'; 
def tray(T,h=.085):
    n0=len(OBJ); box(.60,.008,.38,0,.004,0,'card',p,bev=.002); [box(.60,h,.008,0,h/2,s*.186,'card',p,bev=.002) for s in(1,-1)]; [box(.008,h,.38,s*.296,h/2,0,'card',p,bev=.002) for s in(1,-1)]
    for sx in(1,-1):
        for sz in(1,-1): box(.055,h+.004,.055,sx*.276,h/2,sz*.166,'hide',p,bev=.012)
    sweep([(-.30,h,-.19),(.30,h,-.19),(.30,h,.19),(-.30,h,.19)],.0035,'hide',p,n=5,closed=True); since(n0,T)
tray(Matrix.Translation((0,.0,.12))); tray(Matrix.Translation((0,.10,-.085))@Matrix.Rotation(-1.88,4,'X')); [box(.035,.03,.012,q,.085,.312,'chrome',p,bev=.003) for q in(-.18,.18)]; sweep([(-.07,.05,.312),(-.065,.05,.345),(.065,.05,.345),(.07,.05,.312)],.010,'hide',p,n=7,round_=10)
def cloth(x,y,z,w,d,h,sd,r,mat='linen'): n0=len(OBJ); q=np.random.default_rng(sd).uniform(2,8,6); grid([[(u*w+.03*math.sin(v*q[0]+q[1]),h*(1-(u*u+v*v)*.45)*(.55+.45*math.sin(u*q[2]+v*q[3]))+.012,v*d+.03*math.sin(u*q[4]+q[5])) for u in np.linspace(-1,1,15)] for v in np.linspace(-1,1,13)],mat,p,60,.007); since(n0,Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Y'))
cloth(-.10,.03,.12,.17,.14,.09,1,.3); cloth(.13,.03,.13,.13,.15,.08,2,-.4,'wool'); cloth(.33,.0,.32,.22,.16,.05,3,.8); cloth(-.42,.0,.40,.16,.20,.04,4,.2,'wool')
n0=len(OBJ); [box(a,.016,b,x,.008,z,W,p,bev=.003) for a,b,x,z in((.17,.018,0,-.10),(.17,.018,0,.10),(.018,.22,-.085,0),(.018,.22,.085,0))]; box(.15,.004,.19,0,.006,0,'photo',p,bev=0); since(n0,Matrix.Translation((.06,.02,.48))@Matrix.Rotation(.5,4,'Y')@Matrix.Rotation(.12,4,'X'))
# ================= a rush-seated chair on its back
p='chair'; n0=len(OBJ)
for s in(1,-1):
    lathe([(0,.013),(.05,.017),(.44,.018),(.445,.012)],W,p,(s*.19,0,.17),axis='y',n=12); sweep([(s*.17,0,-.18),(s*.17,.42,-.17),(s*.175,.70,-.20),(s*.18,.92,-.245)],.0165,W,p,n=9,round_=14); lathe([(0,.012),(.012,.019),(.03,.016),(.04,.004)],W,p,(s*.18,.915,-.245),axis=(0,1,-.18),n=10)
    [sweep([(s*.19,y,.17),(s*.17,y,-.18)],.0095,W,p,n=7) for y in(.13,.27)]; sweep([(s*.19,.425,.17),(s*.17,.425,-.17)],.014,W,p,n=7)
[sweep([(-.19,y,.17),(.19,y,.17)],.0095,W,p,n=7) for y in(.16,.30)]; sweep([(-.17,.20,-.18),(.17,.20,-.18)],.0095,W,p,n=7); [sweep([(-.19,.425,.17),(.19,.425,.17)],.014,W,p,n=7),sweep([(-.17,.425,-.17),(.17,.425,-.17)],.014,W,p,n=7)]
for y,h in((.60,.055),(.72,.055),(.85,.075)): G=[[(x,y+v*h/2+(.012*(1-(x/.17)**2) if v>0 else 0),-.18-(y-.42)*.11-.028*(1-(x/.17)**2)) for x in np.linspace(-.172,.172,11)] for v in(-1,1)]; grid(G,W,p,40,.009)
G=[[(u*(.20-.01*(1-v)),.436+.006-.022*(1-max(abs(u),abs(v))**2),v*.185) for u in np.linspace(-1,1,13)] for v in np.linspace(-1,1,13)]; grid(G,'rush',p,60,.028)
since(n0,Matrix.Translation((0,.225,-.10))@Matrix.Rotation(.0,4,'Y')@Matrix.Rotation(-math.pi/2+.09,4,'X')@Matrix.Translation((0,-.45,0)))
# ================= a milk churn
p='churn'; lathe([(0,.150),(.004,.172),(.03,.178),(.035,.170),(.07,.170),(.42,.170),(.45,.160),(.50,.125),(.545,.108),(.60,.104),(.66,.118),(.675,.122),(.68,.116)],'zinc',p,axis='y',n=40); [lathe([(y,.171),(y+.006,.1765),(y+.016,.1765),(y+.022,.171)],'zinc',p,axis='y',n=40,cap=False) for y in(.09,.38)]
lathe([(.665,.112),(.69,.126),(.70,.126),(.71,.112),(.735,.06),(.74,.004)],'zinc',p,axis='y',n=32); sweep([(-.05,.735,0),(-.048,.775,0),(.048,.775,0),(.05,.735,0)],.007,'zinc',p,n=7,round_=12)
for s in(1,-1): sweep([(s*.118,.545,0),(s*.175,.56,0),(s*.195,.50,0),(s*.168,.44,0)],.010,'zinc',p,n=8,round_=14)
for o in OBJ[-12:]:      # knocked about
    if o['part']=='churn':
        P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)
        for c,r,k in(((.17,.26,.03),.10,.028),((-.10,.36,.14),.08,.018),((-.12,.15,-.12),.09,.02)): c=np.array(c); d=np.linalg.norm(P-c,axis=1); P-=((c*[1,0,1])/np.linalg.norm(c*[1,0,1]))[None]*(k*np.exp(-(d/r)**2))[:,None]
        o.data.vertices.foreach_set('co',P.astype(np.float32).ravel())
MT=['stone','milestone','iron','wood','ice','zinc','share','rubber','coach','hide','chrome','bone','linen','wool','card','photo','rush']
OBJ[:]=[o for o in OBJ if len(o.data.polygons)]
print('pieces',len(OBJ),{q:sum(len(o.data.polygons) for o in OBJ if o['part']==q) for q in PN})
if __name__=='__main__': finish('yard',MT,2048,aodist=.35,rays=40,ground=0.0,margin=.0014,keep=('linen','wool','hide','coach'),estep=.006,partn=PN,dens=dict(kmstone=1.5,case=1.25,pump=.8,chair=1.1))
