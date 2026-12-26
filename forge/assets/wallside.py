"""What gets leaned against a wall and forgotten there. The wall is the back, y=0 here (z=0 in the page), and everything comes out from it towards the yard, so stand it with its back to something. Tops rest about 3 cm off the wall. what=planks | poles | stones | wheel | ladder | hurdle | pots"""
from forge.bench import *; from forge.bench.growth import log,hurdle; from forge.bench.wright import wheel as spoked,crock,trunk; from forge.bench.stone import stone; from forge.bench.bent import pipe
KINDS=('planks','poles','stones','wheel','ladder','hurdle','pots'); GRIME=0
def life(r,what='',**k):
    what=what or pick(r,KINDS); L=dict(what=what,wood=pick(r,['timber/weathered','timber/silver','timber/brown']),lean=u(r,.14,.40),moss=u(r,.1,.9),old=u(r,.1,1),spare=int(r.random()*3.4),pot=int(r.random()<.3))
    L.update({'planks':lambda:dict(n=2+int(r.random()*5),H=u(r,1.1,2.2)),'poles':lambda:dict(n=4+int(r.random()*7),H=u(r,1.5,2.4)),'stones':lambda:dict(n=4+int(r.random()*7),H=u(r,.35,.7)),'wheel':lambda:dict(H=u(r,.8,1.25)),'ladder':lambda:dict(H=u(r,1.6,2.5)),'hurdle':lambda:dict(H=u(r,.85,1.2),n=1+int(r.random()*2)),'pots':lambda:dict(n=2+int(r.random()*3),H=u(r,.24,.36))}[what]()); return L
STONE=('stone/face','stone/hewn','stone/face-dark','stone/face-warm')
def heavy(s,c,X,Y,Z,l,w,h,m,moss=0,damp=0):
    """a stone, or from far off a plain block the same size"""
    s.block(c,l,w,h,m,rot=math.atan2(X.y,X.x)) if s.t=='far' else stone(s,c,X,Y,Z,l,w,h,m,moss=moss*.5,damp=damp)
def lying(s,x,y,q,big,m,mo):
    """one spare stone on the ground, sunk a little where it has stood for years"""
    l,w,h=big*(.75+.6*q[0]),big*(.5+.35*q[1]),big*(.32+.34*q[2]); a=q[3]*3.14; t=(q[4]-.5)*.35; X=V3((math.cos(a),math.sin(a),t)).normalized(); Y=V3((-math.sin(a),math.cos(a),(q[5]-.5)*.3)); Z=X.cross(Y).normalized(); Y=Z.cross(X); heavy(s,(x,y,h*.30),X,Y,Z,l,w,h,m,moss=mo*q[6],damp=.5); return max(l,w)/2,h
def build(s,what='planks',wood='timber/weathered',lean=.25,moss=.4,old=.5,spare=1,pot=0,n=4,H=1.6):
    s.wood=s.board=wood; s.mo=moss; n=int(n); q=s.p.random((14,8)); m=STONE[int(q[13,7]*4)%4]; foot=lambda L:L*math.sin(lean); globals()['_'+what](s,q,n,H,lean,old,m,moss); k=s.p.random((6,8)); W=dict(planks=.75,poles=.6,stones=1.02,wheel=H*.62,ladder=.45,hurdle=.75,pots=.55)[what]
    for i in range(int(spare)): e=1 if (i+(k[5,0]<.5))%2 else -1; lying(s,e*(W+.05+.16*k[i,6]+.13*(i//2)),-.17-.20*k[i,7],k[i],.20+.12*k[i,0],m,moss)
    if pot and what!='pots': e=1 if k[5,1]<.5 else -1; e=-e if spare==1 and e==(1 if k[5,0]<.5 else -1) else e; crock(s,(e*(W+.20+.22*(spare>1)),-.24-.12*k[5,2],-.01),.11+.05*k[5,2],.22+.10*k[5,3],pick(s.p,['clay/earthen','clay/glazed']),.35+.5*k[5,4],3+int(k[5,5]*4),tip=88 if k[5,6]<.45 else 0,turn=(k[5,7]-.5)*70)
def _planks(s,q,n,H,lean,old,m,moss):
    x=-.36
    for i in range(n):
        a=q[i]; w=.13+.13*a[0]; L=H*(1-.55*a[1]*a[1]); t=lean*(.8+.5*a[2]); th=.026+.012*a[3]; sw=(a[4]-.5)*(.22+.7*(a[5]<.18)); y0=-.04-L*math.sin(t)-.04*(i%2); z1=L*math.cos(t); s.beam((x,y0,-.05),(x+sw*L,-.045-.036*(i%2),z1),w,th,s.wood if a[6]<.8 else 'timber/brown',up=(0,-math.cos(t),-math.sin(t)),segs=3,warp=.008,damp=.55,moss=.3*moss*(a[7]<.5)); x+=w*(.75+.65*a[3])
    for j in range(1+(q[12,0]<.6)):      # one or two have slid down and lie along the foot
        a=q[10+j]; L=H*(.55+.4*a[0]); y=-.10-H*math.sin(lean)-.14-.17*j; d=(a[1]-.5)*.26; s.beam((-L/2+a[2]*.3,y-d*L/2,.012),(L/2+a[2]*.3,y+d*L/2,.022+.02*a[3]),.14+.09*a[4],.030,s.wood,up=(0,.06,1),segs=3,warp=.010,damp=.8,moss=.4*moss)
def _poles(s,q,n,H,lean,old,m,moss):
    c=(q[13,0]-.5)*.3
    for i in range(n):
        a=q[i%14]; b=s.p.random(4); L=H*(.72+.45*b[0]); t=lean*(.75+.6*a[1]); R=.024+.022*a[2]; x=(i-(n-1)/2)*.075+(a[3]-.5)*.05; f=x*1.7+c; P0=V3((f,-.05-L*math.sin(t)-.05*(i%3),-.06)); P1=V3((x*.8+c*.3+(b[1]-.5)*.24,-.05-.055*(i%3),L*math.cos(t))); bow=(b[2]-.5)*.10
        trunk(s,P0,P1,R,'bark/fir' if b[3]<.6 else 'timber/oak-silver',cut='timber/oak-worn',bow=bow,taper=.70,knots=.7,damp=.35,moss=.25*moss*b[3],k=10)
def _stones(s,q,n,H,lean,old,m,moss):
    a=q[0]; w=.30+.35*a[1]; th=.07+.06*a[2]; t=lean*.8; X=V3((1,(a[3]-.5)*.12,(a[4]-.5)*.16)).normalized(); Z=V3((0,math.sin(t),math.cos(t))); Y=Z.cross(X).normalized(); Z=X.cross(Y); c=V3(((a[5]-.5)*.5,-.03-th/2-H*math.sin(t)/2-.02,H*math.cos(t)/2-.05)); heavy(s,c,X,Y,Z,w,th,H,m,moss=.6*moss,damp=.4)      # one good slab, kept for a step
    if n>7: X2=(X+V3((0,.05,.10))).normalized(); Z2=X2.cross(Y).normalized(); heavy(s,c+V3((w*.7*(1 if a[6]<.5 else -1),-.03,-.10*H)),X2,Y,Z2,w*.8,th,H*.72,m,moss=.5*moss,damp=.4)
    side=-1 if c.x>0 else 1; at=[]
    for i in range(n-1):      # the rest are heaped at one side of it
        b=q[1+i]; lay=i>=(n-1)*.62 and len(at)>2
        if lay: j=(i*2)%(len(at)-1); p=(at[j]+at[j+1])/2; big=.20; z=(at[j].z+at[j+1].z)/2*.80
        else: p=V3((side*(.16+.17*(i%4))+c.x*.3+(b[6]-.5)*.08,-.16-.25*(i//4)-.10*b[7],0)); big=.23+.08*b[0]; z=0
        l,wd,h=big*(.85+.5*b[0]),big*(.65+.35*b[1]),big*(.42+.30*b[2]); r_=b[3]*3.14; X_=V3((math.cos(r_),math.sin(r_),(b[4]-.5)*.22)).normalized(); Y_=V3((-math.sin(r_),math.cos(r_),(b[5]-.5)*.22)); Z_=X_.cross(Y_).normalized(); Y_=Z_.cross(X_); heavy(s,(p.x,p.y,z+h*.42),X_,Y_,Z_,l,wd,h,m,moss=moss*b[6]*(1-.4*lay),damp=.5*(not lay)); lay or at.append(V3((p.x,p.y,h*.9)))
def _wheel(s,q,n,H,lean,old,m,moss):
    R=H/2; t=lean*.8; N=V3(((q[0,0]-.5)*.3,-math.cos(t),math.sin(t))).normalized(); k=8+2*int(q[0,1]*3); gone=[int(v*k) for v in q[1,:int(5*old)]]; spoked(s,(0,-.16-R*math.sin(t),R*math.cos(t)-.035),R,N,n=k,wood=s.wood,width=.06,dish=.06,start=q[0,2]*3,damp=.7,gone=gone)
    if old>.5: a=q[2]; s.beam((-R*.9,-.30-2*R*math.sin(t),.02),(R*.5,-.42-2*R*math.sin(t)-.2*a[0],.03),.050,.036,s.wood,up=(0,0,1),segs=2,damp=.8)      # a spoke that came out
def _ladder(s,q,n,H,lean,old,m,moss):
    W=.36+.08*q[0,0]; f=-.05-H*math.sin(lean); sw=(q[0,1]-.5)*.18; A=lambda e,t:V3((e*W/2*(1.06-.16*t)+sw*t,f+(-.045-f)*t,-.05+(H*math.cos(lean)+.05)*t))
    for e in(-1,1): s.beam(A(e,0),A(e,1),.050,.062,s.wood,up=(0,-1,0),segs=4,warp=.010,ch=.016,damp=.4,moss=.3*moss,taper=.85)
    k=max(4,int(H/.29)); lost=int(q[0,2]*k) if old>.35 else -1; half=int(q[0,3]*k) if old>.65 else -1
    for i in range(k):
        b=q[1+i%12]; t=(i+.7)/(k+.35)
        if i==lost: continue
        a,c=A(-1,t),A(1,t+(b[0]-.5)*.018)
        if i==half and i!=lost: c=a.lerp(c,.46); c.z-=.03
        s.beam(a-V3((.045,0,0)),c+V3((.045 if i!=half else 0,0,0)),.034,.030,s.wood if b[1]<.75 else 'timber/brown',up=(0,-1,0),segs=2,ch=.010,damp=.2)
def _hurdle(s,q,n,H,lean,old,m,moss):
    for i in range(n):
        t=lean*(1+.25*i); L=1.25+.35*q[i,0]; M=Matrix.Translation(V3(((q[i,1]-.5)*.35,-.07-H*math.sin(t)-.075*i,.12 if i==0 else .10)))@Matrix.Rotation((q[i,2]-.5)*.10,4,'Y')@Matrix.Rotation(-t,4,'X'); was=s.M; s.M=was@M if was else M
        hurdle(s,[(-L/2,0),(L/2,0)],H*.86,.23,stake='bark/willow' if q[i,3]<.5 else 'timber/weathered',fall=.25+.5*old); s.M=was
def _pots(s,q,n,H,lean,old,m,moss):
    x=-.42
    for i in range(n):
        a=q[i]; h=H*(.6+.6*a[0]); R=h*(.40+.22*a[1]); x+=R; whole=i==0 and a[2]<.5; crock(s,(x,-.04-R-.12*a[3],-.012),R,h,pick(s.p,['clay/earthen','clay/earthen','clay/glazed']),.0 if whole else .25+.65*a[4],0 if whole else 2+int(a[5]*5),tip=88 if a[6]<.35 and not whole else 0,turn=(a[7]-.5)*110); x+=R+.07+.16*a[3]
