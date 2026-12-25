"""Cloth that has been let fall. Folds nobody could draw by hand: Blender's cloth is dropped, filled or hung, and what it settles into is the shape.
Every version of a piece comes from one fall, so what you touch still fits what you see.
  sheet(W, D, ...)    a cloth dropped on boxes, pinned where you say      pillow(W, D, fat)    sewn round and filled      sack(R, H, ...)    grain in a sewn bag, tied or open
Each gives V, F, U (metres, along the weave). thin(K, n) makes a lighter copy with about n triangles."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V3
KEEP={}
def obj(name,V,F,U=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.update()
    if U is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array(U,np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def wall(name,V,F,thick=.004):
    o=obj(name,V,F); o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=thick; o.collision.cloth_friction=12; return o
def box(x0,x1,y0,y1,z0,z1): 
    V=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]; return V,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
def lump(R,H,n=14):
    """a plain round block to fall against: the grain in an open sack"""
    V=[(math.cos(6.2832*i/n)*r,math.sin(6.2832*i/n)*r*.8,z) for z,r in((.01,R*.9),(H*.3,R),(H,R*.92)) for i in range(n)]+[(0,0,H+.02)]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)]; return V,F
def fall(o,things,frames=60,mass=.25,stiff=8,bend=.4,pins=None,pressure=0,fluid=0,self_=True,thick=.004,air=1.2,shrink=0,keep=(1,)):
    sc=bpy.context.scene; sc.gravity=(0,0,-9.81); sc.render.fps=30; g=None
    if pins is not None: g=o.vertex_groups.new(name='pin'); [g.add([i],w,'REPLACE') for i,w in pins.items()]
    m=o.modifiers.new('cloth','CLOTH'); c=m.settings; c.quality=9; c.mass=mass; c.tension_stiffness=c.compression_stiffness=stiff; c.shear_stiffness=stiff*.6; c.bending_stiffness=bend; c.air_damping=air; c.tension_damping=c.compression_damping=6; c.bending_damping=.5; c.shrink_min=shrink
    if g: c.vertex_group_mass='pin'; c.pin_stiffness=5
    if pressure or fluid: c.use_pressure=True; c.uniform_pressure_force=pressure; c.fluid_density=fluid
    k=m.collision_settings; k.use_collision=True; k.distance_min=thick; k.collision_quality=4; k.friction=12; k.use_self_collision=self_; k.self_distance_min=thick*.8; k.self_friction=6
    m.point_cache.frame_start=1; m.point_cache.frame_end=frames; W=[wall(f'w{i}',*t) for i,t in enumerate(things)]
    for f in range(1,frames+1): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V=np.array([v.co[:] for v in e.vertices]); F=[tuple(p.vertices) for p in o.data.polygons]; u=np.empty(len(o.data.loops)*2,np.float32); o.data.uv_layers[0].data.foreach_get('uv',u)
    for q in W+[o]: me=q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(me)
    sc.frame_set(1); return V,F,u.reshape(-1,2)
def once(key,fn):
    if key not in KEEP: KEEP[key]=fn()
    return KEEP[key]
def grid(W,D,nx,ny,f):
    V=[f(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]; F=[];U=[]; w=nx+1
    for j in range(ny):
        for i in range(nx): q=(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i); F.append(q); U+=[(W*(k%w)/nx,D*(k//w)/ny) for k in q]
    return V,F,U
def sheet(W,D,f,things,step=.022,seed=1,pins=None,**k):
    """f(u,v) is where each point starts. pins(u,v) → 0..1 holds it there"""
    def go():
        nx,ny=max(6,round(W/step)),max(6,round(D/step)); r=np.random.default_rng(seed); V,F,U=grid(W,D,nx,ny,f); V=[(a+r.normal()*.0008,b+r.normal()*.0008,c+r.normal()*.0008) for a,b,c in V]; P=None
        if pins: P={j*(nx+1)+i:pins(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)}; P={a:b for a,b in P.items() if b>0}
        return fall(obj('cloth',V,F,U),things,pins=P,**k)
    return once(('sheet',W,D,seed,step,repr(k),repr(things)[:4000]),go)
def closed(V,F,U,tol=1e-5):
    o=obj('t',V,F,U); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=tol); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def pillow(W,D,fat=1.,things=((box(-2,2,-2,2,-.3,0)),),seed=1,z=.05,step=.024,frames=45):
    def go():
        nx,ny=round(W/step),round(D/step); r=np.random.default_rng(seed); V=[];F=[];U=[]
        for s in(1,-1):
            e=lambda u,v:.012*(min(1,min(u,1-u,v,1-v)*8))*s; a,b,c=grid(W,D,nx,ny,lambda u,v:(-W/2+W*u,-D/2+D*v,z+e(u,v)+(r.normal()*.001 if 0<u<1 and 0<v<1 else 0))); n=len(V); V+=a; F+=[tuple(n+i for i in q) for q in b]; U+=c
        return fall(closed(V,F,U),things,frames,mass=.03,stiff=14,bend=.12,pressure=5*fat,self_=False,shrink=0)
    return once(('pillow',W,D,fat,seed,z,repr(things)[:3000]),go)
def sack(R,H,full=.8,tied=True,seed=1,lean=0,step=.030,frames=55,fill=1.,things=((box(-2,2,-2,2,-.3,0)),)):
    """grain weighs on the cloth, most at the bottom, so it bellies and creases where it folds over"""
    def go():
        k=max(18,round(6.283*R/step)); n=max(10,round(H/step)); r=np.random.default_rng(seed); top=int(n*full); V=[];F=[];U=[]
        m=max(6,k//5)
        def at(t,a):      # two flat pieces sewn round three sides, stood up. Where it is tied, all the cloth is still there, in pleats
            g=min(1,t/.20); x,y=1.12-.12*g,.10+.72*math.sin(g*1.571); q=0
            if tied: d=(t-full)/(.20 if t<full else .10); q=max(0,1-abs(d)); q=q*q*(3-2*q)
            r=R*(1-.80*q)*(1+.46*q*math.cos(a*m)); return r*(x+(1-x)*q)*math.cos(a),r*(y+(1-y)*q)*math.sin(a)
        for j in range(n+1):
            t=j/n
            for i in range(k): X,Y=at(t,6.2832*i/k); V.append((X+lean*t*t+r.normal()*.001,Y+r.normal()*.001,.012+H*t))
        for j in range(n):
            for i in range(k): e=(i+1)%k; F.append((j*k+i,j*k+e,(j+1)*k+e,(j+1)*k+i)); U+=[(R*6.2832*i/k,H*j/n),(R*6.2832*(i+1)/k,H*j/n),(R*6.2832*(i+1)/k,H*(j+1)/n),(R*6.2832*i/k,H*(j+1)/n)]
        c=len(V); V.append((0,0,.012)); F+=[(c,(i+1)%k,i) for i in range(k)]; U+=[p for i in range(k) for p in((.3,.3),(.3+R*math.cos(6.2832*(i+1)/k),.3+R*math.sin(6.2832*(i+1)/k)),(.3+R*math.cos(6.2832*i/k),.3+R*math.sin(6.2832*i/k)))]
        P={j*k+i:.9 for j in range(n+1) for i in range(k) if tied and abs(j/n-full)<.02} if 0 else None
        return fall(obj('sack',V,F,U),things,frames,mass=.05,stiff=24,bend=.15,pressure=(3.2 if tied else 0)*fill,fluid=3. if tied else 0,self_=True,thick=.005,pins=P)
    def rest():
        V,F,U=go(); V=V-np.array([V[:,0].mean(),V[:,1].mean(),V[:,2].min()]); return V,F,U
    return once(('sack',R,H,full,tied,seed,lean,fill),rest)
def row(K,R,H,t,step=.030): k=max(18,round(6.283*R/step)); n=max(10,round(H/step)); j=int(round(t*n)); return K[0][j*k:(j+1)*k]
def ring(K,R,H,t,step=.030):
    """one row of a sack: its middle and how wide it is, for a cord or the top of the grain"""
    k=max(18,round(6.283*R/step)); n=max(10,round(H/step)); j=int(round(t*n)); P=K[0][j*k:(j+1)*k]; c=P.mean(0); return c,float(np.linalg.norm((P-c)[:,:2],axis=1).mean())
def thin(K,n):
    """a lighter copy with about n triangles"""
    V,F,U=K; t=sum(len(f)-2 for f in F)
    if t<=n: return K
    def go():
        o=obj('thin',V,F,U); m=o.modifiers.new('d','DECIMATE'); m.ratio=n/t; m.use_collapse_triangulate=False; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.data; u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); W=np.array([v.co[:] for v in me.vertices]); G=[tuple(p.vertices) for p in me.polygons]; q=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(q); return W,G,u.reshape(-1,2)
    return once(('thin',id(V),n),go)
