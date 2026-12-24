# The Coldfen boat, 10 m, clinker built. Everything samples the one oak sheet; shading of corners is baked by Cycles into a second small map.
import bpy, math, random, numpy as np
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True)
V,F,U=[],[],[]
def quad(a,b,c,d,ua,ub,uc,ud): i=len(V); V.extend([a,b,c,d]); F.append((i,i+1,i+2,i+3)); U.extend([ua,ub,uc,ud])
row=lambda r,t:1-(r+t)/8            # t 0..1 down the plank
j=lambda a:(random.random()-.5)*2*a
S,HL,HB=5.0,8,1.62
beam=lambda s:.055+(HB-.055)*max(0,1-abs(s)**2.5)**.8
sheer=lambda s:2.36+.62*abs(s)**2.3
keel=lambda s:.10+.62*abs(s)**5
def P(s,t,o=0):                      # point on the skin: s -1..1 along, t 0 keel..1 rail, o outward
    def raw(s,t):
        a=t*math.pi/2; b=beam(s); return np.array([.055+(b-.055)*math.sin(a)**.82, keel(s)+(sheer(s)-keel(s))*(1-math.cos(a))**1.08, s*(4.55+.62*t)])
    p=raw(s,t)
    if o:
        e=.004; dt=raw(s,min(1,t+e))-raw(s,max(0,t-e)); ds=raw(min(1,s+e),t)-raw(max(-1,s-e),t); n=np.cross(dt,ds); n/=np.linalg.norm(n)+1e-9
        if n[0]<0: n=-n
        p=p+n*o
    return p
NS=26; st=[math.sin((i/NS*2-1)*math.pi/2*.93)/math.sin(math.pi/2*.93) for i in range(NS+1)]
T=[0,.17,.31,.44,.56,.67,.78,.89,1.0]
for side in(1,-1):
    m=lambda p:(p[0]*side,p[1],p[2])
    def q(a,b,c,d,*u): quad(*( [m(a),m(b),m(c),m(d)] if side>0 else [m(b),m(a),m(d),m(c)] ),*(u if side>0 else (u[1],u[0],u[3],u[2])))
    for i in range(HL):
        ro=[0,2,1][(i+(side>0))%3]; ri=3+(i*2+(side>0))%3; off=random.random(); wob=[j(.005) for _ in st]; L=0
        for k in range(NS):
            a,b=st[k],st[k+1]; lo=T[i]-(.018 if i else 0); hi=T[i+1]
            l0=np.linalg.norm(P(b,.8)-P(a,.8))/4; u0,u1=off+L,off+L+l0; L+=l0
            oa,ob=.038+wob[k],.038+wob[k+1]
            A,B,C,D=P(a,lo,oa),P(b,lo,ob),P(b,hi,.004),P(a,hi,.004)
            q(A,D,C,B,(u0,row(ro,.96)),(u0,row(ro,.05)),(u1,row(ro,.05)),(u1,row(ro,.96)))
            E,G=P(a,lo,.002),P(b,lo,.002); q(E,A,B,G,(u0,row(ro,.985)),(u0,row(ro,.955)),(u1,row(ro,.955)),(u1,row(ro,.985)))
            A,B,C,D=P(a,lo,.004),P(b,lo,.004),P(b,hi,-.028),P(a,hi,-.028)
            q(B,C,D,A,(u1,row(ri,.96)),(u1,row(ri,.05)),(u0,row(ri,.05)),(u0,row(ri,.96)))
            E,G=P(a,hi,.004),P(b,hi,.004); q(D,C,G,E,(u0,row(ri,.05)),(u1,row(ri,.05)),(u1,row(ri,.02)),(u0,row(ri,.02)))
def sweep(path,up,w,h,r,ch=.012,cap=True,t=(.06,.94),closed=False,off=None,taper=None):
    path=[np.array(p,float) for p in path]; off=random.random() if off is None else off; n=len(path); rings=[]; L=[0]
    for i in range(1,n): L.append(L[-1]+np.linalg.norm(path[i]-path[i-1])/4)
    for i,p in enumerate(path):
        d=path[min(n-1,i+1)]-path[max(0,i-1)]; d/=np.linalg.norm(d); uu=np.array(up(i) if callable(up) else up,float); x=np.cross(uu,d); x/=np.linalg.norm(x); y=np.cross(d,x); k=taper(i/(n-1)) if taper else 1; a,b=w/2*k,h/2*k; c=min(ch,a*.6,b*.6)
        rings.append([p+x*sx+y*sy for sx,sy in((a-c,b),(a,b-c),(a,-b+c),(a-c,-b),(-a+c,-b),(-a,-b+c),(-a,b-c),(-a+c,b))])
    per=[2*c if s%2==0 else (h if s in(1,5) else w) for s in range(8)]
    for i in range(n-1):
        for s in range(8):
            e=(s+1)%8; big=s%2==1
            t0,t1=(t if big else (.03,.05)); rr=r if s!=3 else r
            quad(tuple(rings[i+1][s]),tuple(rings[i+1][e]),tuple(rings[i][e]),tuple(rings[i][s]),(off+L[i+1]+s*.13,row(rr,t0)),(off+L[i+1]+s*.13,row(rr,t1)),(off+L[i]+s*.13,row(rr,t1)),(off+L[i]+s*.13,row(rr,t0)))
    if cap:
        for ring,fl in((rings[0],0),(rings[-1],1)):
            o=ring[::-1] if fl else ring
            for a in(1,3,5): quad(tuple(o[0]),tuple(o[a]),tuple(o[a+1]),tuple(o[(a+2)%8]),*[(off+.01*z,row(r,.5+.02*z)) for z in range(4)])
def tube(path,rad,r,sides=10,t=(.04,.46),rep=1,cap=False,taper=None):
    path=[np.array(p,float) for p in path]; n=len(path); L=0; rs=[]; Ls=[]
    for i,p in enumerate(path):
        if i: L+=np.linalg.norm(p-path[i-1])/4
        Ls.append(L); d=path[min(n-1,i+1)]-path[max(0,i-1)]; d/=np.linalg.norm(d); a=np.array([0,1,0.]) if abs(d[1])<.9 else np.array([1.,0,0]); x=np.cross(a,d); x/=np.linalg.norm(x); y=np.cross(d,x); k=rad*(taper(i/(n-1)) if taper else 1); rs.append([p+(x*math.cos(q*2*math.pi/sides)+y*math.sin(q*2*math.pi/sides))*k for q in range(sides)])
    for i in range(n-1):
        for s in range(sides):
            e=(s+1)%sides; f=lambda z:row(r,t[0]+(t[1]-t[0])*abs(((z/sides*2*rep)%2)-1)) if rep!=1 or r!=7 else row(r,t[0]+(t[1]-t[0])*z/sides)
            quad(tuple(rs[i][s]),tuple(rs[i][e]),tuple(rs[i+1][e]),tuple(rs[i+1][s]),(Ls[i],f(s)),(Ls[i],f(s+1)),(Ls[i+1],f(s+1)),(Ls[i+1],f(s)))
    if cap:
        for ring,p in((rs[0][::-1],path[0]),(rs[-1],path[-1])):
            for s in range(0,sides,2): quad(tuple(p),tuple(ring[s]),tuple(ring[(s+1)%sides]),tuple(ring[(s+2)%sides]),*[(.1+.01*z,row(r,.5)) for z in range(4)])
# rail, rubbing strake, inner stringer
for side in(1,-1):
    m=lambda p:(p[0]*side,p[1],p[2])
    sweep([m(P(s,1,.0)+np.array([0,.035,0])) for s in st],(0,1,0),.15,.055,6,.014)
    sweep([m(P(s,.945,.045)) for s in st],(0,1,0),.05,.075,1,.012)
    sweep([m(P(s,.74,-.10)) for s in st[2:-2]],(0,1,0),.045,.13,4,.01)
# frames: grown timbers, not quite evenly spaced
for k in range(13):
    s=(-6+k)/6*.86+j(.008)
    for side in(1,-1):
        pts=[P(s,t,-.058)*np.array([side,1,1]) for t in np.linspace(.02,.97,11)]; sweep(pts,(0,0,1),.085,.07,3+k%3,.012,t=(.2,.8))
# stem, stern post, keel
for e in(1,-1): sweep([P(e,t)*np.array([0,1,1])+np.array([0,0,e*.05]) for t in np.linspace(0,1,9)]+[np.array([0,sheer(1)+.30,e*(4.55+.72)])],(1,0,0),.17,.12,6 if 0 else 2,.02)
sweep([(0,keel(s)-.05,s*4.6) for s in st],(0,1,0),.12,.16,2,.015)
# floorboards at .58, cut to the hull
def hw(z,y):
    s=z/4.8; lo,hi=0,1
    for _ in range(24):
        c=(lo+hi)/2; lo,hi=(c,hi) if P(s,c)[1]<y else (lo,c)
    return P(s,lo,-.09)[0]
for i in range(-3,4):
    x=i*.292+j(.004); z=4.6
    while z>0 and hw(z,.56)<abs(x)+.15: z-=.05
    zz=np.linspace(-z,z,9); sweep([(x+j(.003),.555+j(.004),q) for q in zz],(0,1,0),.276,.045,3+(i+3)%3,.008,t=(.14,.95))
# thwarts with knees
for z in(-2.7,.35,3.1):
    w=hw(z,1.5); sweep([(x,1.5-.012*(1-(x/w)**2),z) for x in np.linspace(-w,w,7)],(0,1,0),.36,.055,6,.014)
    for side in(1,-1): sweep([(side*(w-.02),1.92,z),(side*(w-.05),1.72,z),(side*(w-.14),1.59,z),(side*(w-.34),1.545,z)],(0,0,1),.07,.075,4,.012,t=(.2,.8))
# thole pins, oars, rope, bucket
for side in(1,-1):
    for z in(-1.75,-1.45,1.3,1.6):
        s=z/5.1; p=P(s,1); tube([(side*p[0],p[1]+.03,z),(side*p[0],p[1]+.22,z)],.018,6,7,(.2,.4),1.001,True)
for side,x in((1,.80),(-1,1.0)):
    tube([(x+.05*side*0,1.585,-3.6),(x,1.57,-1),(x,1.57,1.6)],.032,6,9,(.2,.7),1.001,True)
    sweep([(x,1.57,1.55),(x,1.565,1.9),(x,1.56,2.5),(x,1.56,2.95)],(0,1,0),.15,.026,6,.008,taper=lambda q:.55+.5*q)
c=[]
for k in range(150): a=k/22*2*math.pi; lay=int(k/44); r=.25-.012*((k/22)%2)*2+j(.003); c.append((-.62+r*math.cos(a),.60+.02+.038*(k/22)*.62+j(.002),3.95-1.75+r*math.sin(a)))
c+= [(-.40+.05*q,.62,2.2+.10*q+.03*math.sin(q*1.7)) for q in range(1,7)]
tube(c,.021,7,7)
bx,bz,by=.62,-1.9,.58
n=14
for k in range(n):
    a0,a1=k/n*2*math.pi,(k+1)/n*2*math.pi-.012; f=lambda a,r,y:(bx+r*math.cos(a),y,bz+r*math.sin(a)); o=random.random(); r=3+k%3
    quad(f(a0,.13,by),f(a0,.165,by+.30),f(a1,.165,by+.30),f(a1,.13,by),(o,row(r,.3)),(o+.075,row(r,.3)),(o+.075,row(r,.55)),(o,row(r,.55)))
    quad(f(a1,.115,by+.02),f(a1,.147,by+.30),f(a0,.147,by+.30),f(a0,.115,by+.02),(o,row(r,.55)),(o+.075,row(r,.55)),(o+.075,row(r,.3)),(o,row(r,.3)))
    quad(f(a0,.165,by+.30),f(a0,.147,by+.30),f(a1,.147,by+.30),f(a1,.165,by+.30),(o,row(r,.1)),(o+.01,row(r,.1)),(o+.01,row(r,.3)),(o,row(r,.3)))
    if k%2==0: a2=(k+2)/n*2*math.pi; quad((bx,by+.03,bz),f(a2,.12,by+.03),f((a0+a2)/2,.12,by+.03),f(a0,.12,by+.03),*[(.2+.02*z,row(4,.4+.03*z)) for z in range(4)])
    for y,rr in((by+.06,.140),(by+.22,.160)): quad(f(a0,rr,y),f(a0,rr+.004,y+.028),f(a1+.012,rr+.004,y+.028),f(a1+.012,rr,y),(k*.02,row(7,.7)),(k*.02,row(7,.62)),(k*.02+.02,row(7,.62)),(k*.02+.02,row(7,.7)))
tube([(bx-.155*math.cos(a),by+.27+.17*math.sin(a),bz+.02) for a in np.linspace(0,math.pi,11)],.008,7,6,(.6,.9))
# into Blender (z up)
me=bpy.data.meshes.new('boat'); me.from_pydata([(x,-z,y) for x,y,z in V],[],F); uv=me.uv_layers.new(name='sheet'); uv.data.foreach_set('uv',np.array(U,np.float32).ravel()); ob=bpy.data.objects.new('boat',me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0006); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
me.uv_layers.new(name='shade'); me.uv_layers.active=me.uv_layers['shade']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=.0025); bpy.ops.object.mode_set(mode='OBJECT')
mat=bpy.data.materials.new('oak'); mat.use_nodes=True; ob.data.materials.append(mat); nt=mat.node_tree; img=bpy.data.images.new('ao',1024,1024); tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=img; nt.nodes.active=tx
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.world=bpy.data.worlds.new('w'); sc.world.light_settings.distance=1.1; sc.render.bake.margin=6
bpy.ops.object.bake(type='AO'); img.filepath_raw='/home/claude/kit/out/boat_ao.png'; img.file_format='PNG'; img.save()
me.uv_layers.active=me.uv_layers['sheet']; nt.nodes.remove(tx)
bpy.ops.export_scene.gltf(filepath='/home/claude/kit/out/boat.glb',export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_tangents=False)
me.calc_loop_triangles(); print('TRIS',len(me.loop_triangles),'VERTS',len(me.vertices))
