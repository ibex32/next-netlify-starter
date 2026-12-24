"""Shapes that can be built at any level of detail. Metres. x is across, y is back (the front faces -y), z is up."""
import bpy,bmesh,math,random,numpy as np
from mathutils import Vector,Matrix,Euler,noise
TIERS=dict(master=dict(s=1.,bev=3,d=3),story=dict(s=.5,bev=2,d=2),game=dict(s=.27,bev=0,d=1),far=dict(s=.12,bev=0,d=0))
class Q: tier='master'; s=1.; bev=3; d=3
def tier(t): Q.tier=t; [setattr(Q,k,v) for k,v in TIERS[t].items()]
def n(k,lo=3): return max(lo,int(round(k*Q.s)))
def want(d): return Q.d>=d          # 3 only the master, 2 story and up, 1 game and up, 0 always
OUT=[]; STACK=[Matrix()]; rnd=random.Random(1)
class at:                            # with at((x,y,z),(rx,ry,rz)): everything inside is moved
    def __init__(s,p=(0,0,0),r=(0,0,0),k=1): s.m=Matrix.Translation(p)@Euler([math.radians(a) for a in r]).to_matrix().to_4x4()@Matrix.Diagonal((k,)*3+(1,)) if not isinstance(k,tuple) else Matrix.Translation(p)@Euler([math.radians(a) for a in r]).to_matrix().to_4x4()@Matrix.Diagonal(k+(1,))
    def __enter__(s): STACK.append(STACK[-1]@s.m)
    def __exit__(s,*a): STACK.pop()
PLACED=[]; ONCE=set()
def placed(kind,p,r,fn):
    """something repeated. Master and story make each one afresh; game and distance make it once and place copies, so it can be moved"""
    if Q.tier in('master','story'):
        with at(p,r): fn(); return
    PLACED.append((kind,STACK[-1]@at(p,r).m))
    if kind not in ONCE:
        ONCE.add(kind); a=len(OUT); keep=STACK[:]; STACK[:]=[Matrix.Translation((0,0,.362))]; fn(); STACK[:]=keep
        for o in OUT[a:]: o['grp']=kind
def put(name,V,F,fin,smooth=38,bev=0,uv=None,sub=0,mods=None):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V],[],F); m.validate(clean_customdata=False)
    u=m.uv_layers.new(name='UVMap')
    if uv is not None: u.data.foreach_set('uv',np.array(uv,np.float32).ravel())
    o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o); b=bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces) if uv is None else None; b.to_mesh(m); b.free()
    if bev and Q.bev: x=o.modifiers.new('b','BEVEL'); x.width=bev; x.segments=Q.bev; x.limit_method='ANGLE'; x.angle_limit=math.radians(32); x.harden_normals=False
    if sub and Q.s>.2: x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=max(1,round(sub*(1 if Q.s==1 else .5)))
    if mods: mods(o)
    for p in m.polygons: p.use_smooth=True
    o['fin']=fin; o['smooth']=smooth; o.matrix_world=STACK[-1].copy(); 
    if STACK[-1].determinant()<0: b=bmesh.new(); b.from_mesh(m); bmesh.ops.reverse_faces(b,faces=b.faces); b.to_mesh(m); b.free()
    OUT.append(o); return o
def box(w,d,h,fin,p=(0,0,0),r=(0,0,0),bev=.004,name='box'):
    with at(p,r):
        a,b,c=w/2,d/2,h/2; return put(name,[(x,y,z) for z in(-c,c) for y in(-b,b) for x in(-a,a)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],fin,bev=min(bev,w*.45,d*.45,h*.45))
def lathe(prof,fin,seg=48,p=(0,0,0),r=(0,0,0),name='lathe',lo=6,smooth=38,close=False):   # prof: (radius, height) going round z
    k=n(seg,lo); V=[(a*math.cos(t*2*math.pi/k),a*math.sin(t*2*math.pi/k),h) for a,h in prof for t in range(k)]; F=[]; P=len(prof)
    for i in range(P-(0 if close else 1)):
        for t in range(k): a=i*k+t; b=i*k+(t+1)%k; c=((i+1)%P)*k; F.append((a,b,c+(t+1)%k,c+t))
    with at(p,r): return put(name,V,F,fin,smooth)
def tube(path,rad,fin,sides=14,closed=False,p=(0,0,0),r=(0,0,0),name='tube',cap=True,lo=4,uvk=None,round_=0):
    path=[Vector(q) for q in path]
    if round_:    # bend the corners instead of folding them
        L=[path[0]]
        for i in range(1,len(path)-1):
            a,b,c=path[i-1],path[i],path[i+1]; q=min(round_,(a-b).length*.49,(c-b).length*.49); s=b+(a-b).normalized()*q; e=b+(c-b).normalized()*q; N=n(8,2); L+=[(1-t)**2*s+2*t*(1-t)*b+t*t*e for t in[j/N for j in range(N+1)]]
        path=L+[path[-1]]
    k=n(sides,lo); N=len(path); V=[];F=[];UV=[]; prev=None; run=[0]
    for i in range(1,N): run.append(run[-1]+(path[i]-path[i-1]).length)
    for i,q in enumerate(path):
        d=(path[(i+1)%N if closed else min(N-1,i+1)]-path[(i-1)%N if closed else max(0,i-1)]).normalized(); x=(prev-d*prev.dot(d)) if prev else d.orthogonal(); x.normalize(); prev=x; y=d.cross(x); R=rad(i/(N-1)) if callable(rad) else rad; V+=[q+(x*math.cos(t*2*math.pi/k)+y*math.sin(t*2*math.pi/k))*R for t in range(k)]
    for i in range(N if closed else N-1):
        j=(i+1)%N
        for t in range(k): F.append((i*k+t,i*k+(t+1)%k,j*k+(t+1)%k,j*k+t)); u0,u1=run[i],(run[j] if j else run[-1]); UV+=[(u0,t/k),(u0,(t+1)/k),(u1,(t+1)/k),(u1,t/k)]
    if cap and not closed: F+=[tuple(range(k))[::-1],tuple((N-1)*k+t for t in range(k))]; UV+=[(0,0)]*k*2
    with at(p,r): return put(name,V,F,fin,uv=[(a*uvk,b) for a,b in UV] if uvk else None)
def plate(pts,t,fin,p=(0,0,0),r=(0,0,0),bev=.0015,name='plate',holes=None):   # a flat outline (x,y) with thickness along z
    k=len(pts); V=[(x,y,0) for x,y in pts]+[(x,y,t) for x,y in pts]
    with at(p,r): return put(name,V,[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],fin,bev=bev)
def arc(cx,cy,R,a0,a1,k,lo=3): k=n(k,lo); return [(cx+R*math.cos(math.radians(a0+(a1-a0)*i/k)),cy+R*math.sin(math.radians(a0+(a1-a0)*i/k))) for i in range(k+1)]
def loft(rings,fin,closed=True,cap=False,name='loft',bev=0,smooth=38,thick=0):
    k=len(rings[0]); V=[q for g in rings for q in g]; F=[]
    for i in range(len(rings)-1):
        for t in range(k if closed else k-1): F.append((i*k+t,i*k+(t+1)%k,(i+1)*k+(t+1)%k,(i+1)*k+t))
    if cap: F+=[tuple(range(k))[::-1],tuple((len(rings)-1)*k+t for t in range(k))]
    def md(o):
        if thick: x=o.modifiers.new('t','SOLIDIFY'); x.thickness=thick; x.offset=-1
    return put(name,V,F,fin,smooth,bev,mods=md)
def bend(path,w,t,fin,name='strip',bev=.002,x0=0,**k):          # sheet of width w folded along a side profile (y,z)
    P=[Vector((0,a,b)) for a,b in path]; N=len(P); up=[]; 
    for i in range(N): d=(P[min(N-1,i+1)]-P[max(0,i-1)]).normalized(); up.append(Vector((0,-d.z,d.y)))
    R=[[(x0-w/2,*(P[i]-up[i]*t).yz),(x0+w/2,*(P[i]-up[i]*t).yz),(x0+w/2,*P[i].yz),(x0-w/2,*P[i].yz)] for i in range(N)]; return loft(R,fin,cap=True,name=name,bev=bev)
def cushion(w,d,h,fin,puff=.016,p=(0,0,0),r=(0,0,0),piping=None,seed=1,rows=0,name='cushion'):
    k=max(2,n(26,3)); V=[];F=[]; idx={}
    def v(x,y,z):
        key=(round(x,4),round(y,4),round(z,4))
        if key not in idx:
            X,Y,Z=[min(1,abs(a)) for a in(x,y,z)]; e=.10; rx=1-max(0,X-1+e)/e; f=(1-X**4)*(1-Y**4); q=Vector((x*w/2,y*d/2,z*h/2)); c=.022; lim=Vector((w/2-c,d/2-c,h/2-min(c,h*.3))); cl=Vector([max(-l,min(l,a)) for a,l in zip(q,lim)]); dv=q-cl
            if dv.length>1e-6: q=cl+dv.normalized()*min(dv.length,min(c,h*.3))
            q.z+=(1 if z>0 else -.4)*puff*f*(1 if abs(z)>.99 else abs(z)); g=noise.noise(Vector((q.x*9,q.y*9,seed*7.3)))*.0045+noise.noise(Vector((q.x*26,q.y*21,seed*3.1)))*.0018; q.z+=g*f*2 if z>0 else 0
            if rows and z>.9: q.z-=.010*sum(math.exp(-((x-(-1+2*(j+1)/(rows+1)))/.035)**2) for j in range(rows))*(1-Y**6)
            idx[key]=len(V); V.append(q)
        return idx[key]
    kz=max(1,n(6,1))
    def grid(f,a,b):
        for i in range(a):
            for j in range(b): F.append((v(*f(i/a*2-1,j/b*2-1)),v(*f((i+1)/a*2-1,j/b*2-1)),v(*f((i+1)/a*2-1,(j+1)/b*2-1)),v(*f(i/a*2-1,(j+1)/b*2-1))))
    grid(lambda a,b:(a,b,1),k,k); grid(lambda a,b:(b,a,-1),k,k)
    for s in(-1,1): grid(lambda a,b,s=s:(a*s,s*-1*-1 if 0 else s,b) if 0 else (-a*s,s,b),k,kz); grid(lambda a,b,s=s:(s,a*s,b),k,kz)
    with at(p,r):
        o=put(name,V,F,fin,60)
        if piping and want(2):
            for z in(-1,1): c=.016; a,b=w/2-.004,d/2-.004; tube([(x,y,z*(h/2-.010)) for x,y in arc(a-c,b-c,c,0,90,6)+arc(-a+c,b-c,c,90,180,6)+arc(-a+c,-b+c,c,180,270,6)+arc(a-c,-b+c,c,270,360,6)],.0042,piping,8,closed=True)
    return o
def finish_up(mats,name='asset',keep_apart=('glass',)):
    """Applies everything and joins it: one mesh, plus one for anything see-through."""
    dg=bpy.context.evaluated_depsgraph_get(); groups={}
    for o in OUT:
        e=o.evaluated_get(dg); m=bpy.data.meshes.new_from_object(e,depsgraph=dg); m.transform(o.matrix_world); b=bmesh.new(); b.from_mesh(m)
        if o['smooth']<180:
            c=math.radians(o['smooth'])
            for ed in b.edges: ed.smooth=not(len(ed.link_faces)==2 and ed.calc_face_angle(0)>c)
        b.to_mesh(m); b.free(); m.materials.clear(); m.materials.append(mats(o['fin'])); q=bpy.data.objects.new(o.name,m); bpy.context.collection.objects.link(q); groups.setdefault(name+'_'+o['fin'] if o['fin'] in keep_apart else o.get('grp',name),[]).append(q)
    for o in OUT: bpy.data.objects.remove(o,do_unlink=True)
    OUT.clear(); R={}
    for k,L in groups.items():
        for o in bpy.context.selected_objects: o.select_set(False)
        for o in L: o.select_set(True)
        bpy.context.view_layer.objects.active=L[0]
        if len(L)>1: bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active; o.name=o.data.name=k; o.data.calc_loop_triangles(); R[k]=o
    return R
