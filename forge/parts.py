"""Parts: things that go into bigger things. Each is a recipe that builds itself at whatever detail is asked for."""
from forge.shape import *; from forge import finish as FN; from forge.finish import SCAN,KIT
def bolt(p,r=(0,0,0),R=.009,fin='olive',nut=False):
    """hexagon bolt head on a washer"""
    if not want(2): return
    with at(p,r): lathe([(0,0),(R*1.55,0),(R*1.55,.0016),(0,.0016)],fin,16,lo=8,name='washer'); pts=[(R*math.cos(math.radians(60*i)),R*math.sin(math.radians(60*i))) for i in range(6)]; plate(pts,R*.95,fin,(0,0,.0016),bev=.0011,name='bolt')
def rivet(p,r=(0,0,0),R=.006,fin='olive'):
    if want(3): lathe([(R,0),(R*.92,R*.35),(R*.6,R*.62),(0,R*.72)],fin,12,p,r,name='rivet')
def wheel(p=(0,0,0),side=1,R=.360,W=.165,spin=0,fin='olive-wheel',spare=False):
    """pressed steel wheel, cross-country tyre with alternating bars. side: 1 shows its face to +x"""
    with at(p,(0,90*side,0)),at((0,0,0),(0,0,spin)):
        h=W/2; rim=.206; prof=[(rim-.004,-h*.70),(rim+.012,-h*.86),(rim+.045,-h*.99),(R-.085,-h*1.03),(R-.045,-h*1.0),(R-.024,-h*.90),(R-.0135,-h*.66),(R-.0125,0),(R-.0135,h*.66),(R-.024,h*.90),(R-.045,h*1.0),(R-.085,h*1.03),(rim+.045,h*.99),(rim+.012,h*.86),(rim-.004,h*.70)]
        if want(2): prof=[q for i,q in enumerate(prof) for q in((q,) if i not in(3,11) else ((q[0]-.004,q[1]*.985),(q[0]-.003,q[1]*1.02),(q[0]+.003,q[1]*1.02),(q[0]+.004,q[1]*.985)))]
        lathe(prof,'rubber',96,name='tyre',lo=14,close=True,smooth=50)
        if want(2):
            for s in(-1,1):
                for rr in(rim+.026,rim+.078): lathe([(rr-.003,s*h*(.925 if rr<rim+.05 else 1.012)),(rr,s*(h*(.925 if rr<rim+.05 else 1.012)+.0022)),(rr+.003,s*h*(.935 if rr<rim+.05 else 1.014))],'rubber',96,name='rib')
                for j in range(26):
                    if j%13>8: continue
                    a=2*math.pi*j/60+(math.pi if j>=13 else 0); want(3) and box(.0165,.0085+.006*((j*7)%3==0),.0035,'rubber',((rim+.052)*math.cos(a),(rim+.052)*math.sin(a),s*h*.995),(0,0,math.degrees(a)),bev=.0012,name='letter')
        if want(1):
            L=20; V=[];F=[]; xs=[.004,.028,.052,.068,.079,.0865] if want(2) else [.004,.050,.080]
            def Rr(x): return np.interp(x,[0,.055,.070,.080,.0868],[R-.0125,R-.0135,R-.020,R-.036,R-.058])
            for s in(-1,1):
                for i in range(L):
                    a0=(i+(.5 if s>0 else 0))/L*2*math.pi; b=len(V)
                    for q,x in enumerate(xs):
                        a=a0+x*.95/R*1.35; w=(.0165+.004*(x/.08)**2)/R; top=Rr(x)+(.0145 if x<.07 else .0125)*(1 if x<.082 else .55); lo=Rr(x)-.006; k=.80
                        for t,r_ in((-w,lo),(-w*k,top),(w*k,top),(w,lo)): V.append((r_*math.cos(a+t),r_*math.sin(a+t),s*x))
                    for q in range(len(xs)-1):
                        for t in range(3): F.append((b+q*4+t,b+q*4+t+1,b+q*4+t+5,b+q*4+t+4))
                    F+=[(b,b+1,b+2,b+3),tuple(b+(len(xs)-1)*4+t for t in(3,2,1,0))]
            put('tread',V,F,'rubber',40,bev=.0022)
        lathe([(rim+.010,h*.80),(rim+.012,h*.70),(rim-.002,h*.66),(rim-.010,h*.40),(rim-.018,h*.20),(rim-.018,-h*.30),(rim-.004,-h*.68),(rim+.012,-h*.72),(rim+.010,-h*.80)],fin,64,name='rim',lo=12)
        lathe([(rim-.017,h*.12),(rim-.030,h*.16),(rim-.052,h*.40),(rim-.085,h*.52),(.082,h*.50),(.074,h*.40),(.052,h*.38)],fin,64,name='disc',lo=12)
        if not spare: lathe([(.052,h*.36),(.050,h*.80),(.044,h*.96),(.034,h*1.02),(0,h*1.04)],fin,28,name='hub',lo=8)
        for i in range(5): a=2*math.pi*i/5; bolt((.064*math.cos(a),.064*math.sin(a),h*.40),R=.0105,fin='steel-dark')
        for i in range(8): a=2*math.pi*(i+.5)/8; bolt(((rim-.030)*math.cos(a),(rim-.030)*math.sin(a),h*.17),R=.0075,fin=fin)
        if want(2): tube([(rim-.035,0,h*.25),(rim-.028,0,h*.62)],.0045,'black',8)
def headlamp(p,r=(0,0,0),R=.088):
    """round headlamp in a steel bowl. Faces -y"""
    with at(p,r),at((0,0,0),(90,0,0)):
        lathe([(R*1.02,-.004),(R*1.06,.004),(R*1.06,.012),(R*.98,.017),(R*.95,.012)],'olive',48,name='lamp rim',lo=10); lathe([(R*1.02,0),(R*.98,-.030),(R*.78,-.075),(R*.40,-.105),(0,-.112)],'olive',48,name='lamp bowl',lo=10)
        lathe([(R*.95,.004),(R*.80,-.025),(R*.50,-.055),(R*.16,-.070),(0,-.071)],'mirror',40,name='reflector',lo=10)
        if want(2): lathe([(0,-.030),(.008,-.032),(.011,-.044),(.007,-.060),(.007,-.070)],'mirror',14,name='bulb')
        lathe([(R*.96,.012),(R*.80,.020),(R*.5,.026),(0,.029)],'glass',40,name='lens',lo=10)
def seat(p,w=.42,r=(0,0,0),seed=1,back=.40):
    """tubular steel seat, canvas cushions with piping"""
    with at(p,r):
        cushion(w,.42,.085,'canvas',.020,(0,0,.33),(5,0,0),'webbing',seed,rows=3,name='seat pad'); cushion(w*.97,back,.065,'canvas',.018,(0,.235,.60),(78,0,0),'webbing',seed+5,rows=3,name='seat back')
        x=w/2-.03; k=.0125 if want(1) else .012
        for s in(-1,1): tube([(s*x,-.17,.0),(s*x,-.18,.27),(s*x,.17,.27),(s*x,.215,.40),(s*x,.285,.80)],k,'olive',12,round_=.05,name='seat frame'); want(1) and tube([(s*x,.17,.27),(s*x,.15,0)],k,'olive',12)
        want(1) and tube([(-x,.285,.80),(-x,.29,.815),(x,.29,.815),(x,.285,.80)],k,'olive',12,round_=.02); want(1) and tube([(-x,-.18,.25),(x,-.18,.25)],k,'olive',12)
def steering_wheel(p,r=(0,0,0),R=.205):
    with at(p,r):
        k=n(64,14); tube([(R*math.cos(2*math.pi*i/k),R*math.sin(2*math.pi*i/k),0) for i in range(k)],.0115,'black',12,closed=True,name='wheel rim',lo=5)
        for a in(90,210,330): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); tube([(.03*c,.03*s,-.035),(R*.55*c,R*.55*s,-.022),(R*c,R*s,0)],.006,'steel',10,round_=.05,name='spoke')
        lathe([(.036,-.050),(.038,-.030),(.030,-.020),(0,-.016)],'black',28,name='boss',lo=8); tube([(0,0,-.04),(0,0,-.78)],.017,'olive',16,name='column'); want(2) and lathe([(.027,-.10),(.027,-.16)],'olive',20,name='collar')
def leaf_spring(p,L=.92,leaves=8,r=(0,0,0)):
    with at(p,r):
        for i in range(leaves if want(2) else 1):
            l=L*(1-i*.105)/2; k=n(14,4); bend([(-l+2*l*j/k,.075*(( -l+2*l*j/k)/(L/2))**2-i*.0068) for j in range(k+1)],.045,.0062 if want(2) else .035,'rusted',bev=.001,name='leaf')
        for y in(-.045,.045): want(2) and tube([(-.028,y,-.075),(-.028,y,.022),(.028,y,.022),(.028,y,-.075)],.0055,'steel-dark',8,round_=.012)
        for s in(-1,1): want(1) and lathe([(.016,-.03),(.016,.03)],'rusted',14,(0,s*L/2,.075),(0,90,0),name='eye')
def axle(y,z=.355,half=.56,diff=-.08):
    tube([(-half,y,z),(half,y,z)],.036,'rusted',18,name='axle'); 
    if want(1): lathe([(0,-.105),(.05,-.100),(.095,-.070),(.118,-.02),(.118,.02),(.095,.07),(.05,.10),(0,.105)],'rusted',28,(diff,y,z),(90,0,0),name='diff',lo=8); 
    for i in range(10): a=2*math.pi*i/10; bolt((diff+.106*math.cos(a),y-.045 if y<0 else y+.045,z+.106*math.sin(a)),(90 if y<0 else -90,0,0),.007,'steel-dark')
def grab(a,b,out,fin='olive',R=.009):
    a,b,o=Vector(a),Vector(b),Vector(out); want(1) and tube([a,a+o,b+o,b],R,fin,10,round_=.03,name='grab')
def model(f,fin,maps,p,r=(0,0,0),k=1,ratio=None,flip=False,only=None):
    """brings in a finished part from our own things or from the outside shelf"""
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new=[o for o in bpy.data.objects if o not in before]
    if fin not in FN.MADE: FN.MADE[fin]=FN.pictured(fin,**maps,flip=flip)
    M=STACK[-1]@at(p,r,k).m
    for o in new:
        if o.type!='MESH' or (only and not o.name.startswith(only)): bpy.data.objects.remove(o,do_unlink=True); continue
        m=o.data; m.transform(o.matrix_world); o.parent=None; o.matrix_world=M.copy(); m.uv_layers[0].name='UVMap'
        for u in list(m.uv_layers)[1:]: m.uv_layers.remove(u)
        q=ratio or dict(master=1,story=.6,game=.16,far=.04)[Q.tier]
        if q<1: x=o.modifiers.new('d','DECIMATE'); x.ratio=q
        o['fin']=fin; o['smooth']=180; OUT.append(o)
def jerrycan(p,r=(0,0,0)): d=SCAN+'metal_jerrycan_green/textures/metal_jerrycan_green_'; model(SCAN+'metal_jerrycan_green/metal_jerrycan_green.gltf','pic-jerrycan',dict(c=d+'diff_2k.jpg',n=d+'nor_gl_2k.jpg',orm=d+'arm_2k.jpg'),p,r)
def spade(p,r=(0,0,0)): d=KIT+'things/gear_'; model(KIT+'things/spade.glb','pic-gear',dict(c=d+'c.webp',n=d+'n.webp',orm=d+'orm.webp'),p,r,flip=True,only='near',ratio=1 if want(2) else .5)
def shovel(p,r=(0,0,0),L=.62):
    """round-point shovel, ash handle, D grip. Lies along y with the blade towards +y, face up"""
    with at(p,r):
        a,b=n(16,4),n(16,4); V=[(u*(w:=.106*(1-max(0,(v-.50)/.50)**2.3)**.62+.0004),v*.285,.030*(u*w/.106)**2-.030*v*v+.006*math.exp(-(u/.16)**2)*(1-v)) for v in[j/b for j in range(b+1)] for u in[i/a*2-1 for i in range(a+1)]]
        def md(o): x=o.modifiers.new('t','SOLIDIFY'); x.thickness=.0022; x.offset=0
        put('blade',V,[(j*(a+1)+i,j*(a+1)+i+1,(j+1)*(a+1)+i+1,(j+1)*(a+1)+i) for j in range(b) for i in range(a)],'steel',50,mods=md)
        want(1) and [box(.075,.014,.004,'steel',(s*.062,.004,.012),(0,-s*14,0),bev=.001) for s in(-1,1)]
        tube([(0,.13,.006),(0,.05,.014),(0,-.02,.024),(0,-.20,.030)],lambda t:.0095+.0095*min(1,t*1.7),'steel',14,name='socket'); tube([(0,-.17,.030),(0,-.17-L*.5,.034),(0,-.17-L,.030)],.0165,'wood',16,name='handle')
        if want(1): y=-.17-L; [tube([(0,y+.05,.030),(s*.018,y-.01,.030),(s*.048,y-.055,.030),(s*.050,y-.095,.030)],.0065,'steel',10,round_=.02) for s in(-1,1)]; tube([(-.054,y-.095,.030),(.054,y-.095,.030)],.0135,'wood',14); [rivet((0,q,.049),R=.004,fin='steel') for q in(-.10,-.16)]
def blanket(p,r=(0,0,0)): d=KIT+'things/gear_'; model(KIT+'things/blanket.glb','pic-gear',dict(c=d+'c.webp',n=d+'n.webp',orm=d+'orm.webp'),p,r,flip=True,only='near',ratio=1 if want(2) else .3)
def strap(path,w=.030,fin='webbing',t=.003):   # a band laid over a path of (x,y,z), lying flat to 'up'
    P=[Vector(q) for q in path]; N=len(P); R=[]
    for i,q in enumerate(P):
        d=(P[min(N-1,i+1)]-P[max(0,i-1)]).normalized(); R.append((q,d))
    ax=Vector((1,0,0)) if max(abs(d.x) for _,d in R)<.5 else Vector((0,1,0)); L=[]
    for q,d in R: u=ax.cross(d).normalized()*t/2; L.append([q-ax*w/2-u,q+ax*w/2-u,q+ax*w/2+u,q-ax*w/2+u])
    loft(L,fin,cap=True,name='strap',bev=.0006)
def rolled_canvas(p,L=1.2,R=.085,r=(0,0,0),straps=(-.42,0,.42)):
    """a folded hood or tarpaulin, rolled and strapped. Lies along x"""
    with at(p,r):
        a=n(72,8); b=n(110,6); V=[];F=[]
        for i in range(b+1):
            x=-L/2+L*i/b; pin=sum(math.exp(-((x-s)/.030)**2) for s in straps); e=min(1,(L/2-abs(x))/.03+.25)
            for j in range(a):
                t=2*math.pi*j/a; q=R*(1-.13*pin)*(e**.35)+.012*noise.noise(Vector((x*4.5,math.cos(t)*1.4,math.sin(t)*1.4+3)))+.0065*noise.noise(Vector((x*17,math.cos(t)*2.6,math.sin(t)*2.6)))*(1+1.5*pin)+.004*math.sin(t*3+x*2); V.append((x,q*math.cos(t)*1.06,q*math.sin(t)*.92))
        for i in range(b):
            for j in range(a): F.append((i*a+j,i*a+(j+1)%a,(i+1)*a+(j+1)%a,(i+1)*a+j))
        F+=[tuple(range(a))[::-1],tuple(b*a+j for j in range(a))]; put('roll',V,F,'canvas',70)
        for s in straps:
            if want(1): k=n(40,8); strap([(s,(R*.90+.004)*1.06*math.cos(2*math.pi*j/k),(R*.90+.004)*.93*math.sin(2*math.pi*j/k)) for j in range(k+1)]); want(2) and box(.040,.006,.032,'steel',(s,-R*.93,.02),bev=.002)
def coil(p,R=.13,turns=4,r=(0,0,0),rad=.0095):
    with at(p,r):
        k=n(40,10); tube([((R+.008*math.sin(i*.37))*math.cos(2*math.pi*i/k),(R+.008*math.sin(i*.37))*math.sin(2*math.pi*i/k),(i/k)*rad*1.75-((i//(k*2))*0)) for i in range(int(k*turns)+1)],rad,'rope',9,uvk=1,name='rope coil')
