"""Gun-building kit. Game axes throughout: x right, y up, z back (muzzle points down -z). Metres."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from shapely.geometry import Polygon
from shapely.ops import triangulate
C=bpy.context
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
OBJ=[]
def new(name,verts,faces,mat,part='body',bev=0,seg=2,ang=35,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in verts],[],[tuple(int(i) for i in f) for f in faces]); me.validate(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); C.collection.objects.link(o); o['mat']=mat; o['part']=part; o['bev']=bev; o['seg']=seg; o['ang']=ang; OBJ.append(o); return o
def ext(pts,w,mat,part='body',x=0,bev=.0012,seg=2,holes=(),name='ext'):
    """side profile in (z,y), extruded across x. holes: more profiles"""
    P=Polygon(pts,holes).buffer(0); P=P if P.geom_type=='Polygon' else max(P.geoms,key=lambda g:g.area); bm=bmesh.new()
    loops=[list(P.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in P.interiors]; E=[]
    for L in loops:
        vs=[bm.verts.new((x-w/2,y,z)) for z,y in L]; E+=[bm.edges.new((vs[i],vs[(i+1)%len(vs)])) for i in range(len(vs))]
    r=bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=True,edges=E); F=[g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)]; e=bmesh.ops.extrude_face_region(bm,geom=F); bmesh.ops.translate(bm,verts=[g for g in e['geom'] if isinstance(g,bmesh.types.BMVert)],vec=(w,0,0)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); C.collection.objects.link(o); o['mat']=mat;o['part']=part;o['bev']=bev;o['seg']=seg;o['ang']=30; OBJ.append(o); return o
def box(sx,sy,sz,x,y,z,mat,part='body',bev=.0008,rot=None,seg=2):
    v=[(a*sx/2,b*sy/2,c*sz/2) for a in(-1,1) for b in(-1,1) for c in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=new('box',v,f,mat,part,bev,seg); T=Matrix.Translation((x,y,z)); 
    if rot: T=T@Matrix.Rotation(rot[0],4,'X')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[2],4,'Z')
    o.data.transform(T); return o
def lathe(prof,mat,part='body',at=(0,0,0),axis='z',n=24,bev=0,cap=True):
    """prof: (along, radius) from one end to the other"""
    V=[];F=[]; 
    for a,r in prof:
        for i in range(n): t=2*math.pi*(i+.5)/n; V.append((r*math.cos(t),r*math.sin(t),a))
    m=len(prof)
    for j in range(m-1):
        for i in range(n): k=(i+1)%n; F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    if cap: F.append(tuple(range(n))[::-1]); F.append(tuple((m-1)*n+i for i in range(n)))
    o=new('lathe',V,F,mat,part,bev,2,28); R={'z':Matrix.Identity(4),'x':Matrix.Rotation(math.pi/2,4,'Y'),'y':Matrix.Rotation(-math.pi/2,4,'X')}[axis] if isinstance(axis,str) else Vector((0,0,1)).rotation_difference(Vector(axis)).to_matrix().to_4x4()
    o.data.transform(Matrix.Translation(at)@R); return o
def tube(z0,z1,r,y,mat,part='body',x=0,n=24,ch=.0008): return lathe([(z0,r-ch),(z0+ch*(1 if z1>z0 else -1),r),(z1-ch*(1 if z1>z0 else -1),r),(z1,r-ch)],mat,part,(x,y,0),n=n)
def pin(x0,x1,y,z,r,mat,part='body',n=14,ch=.0004): s=1 if x1>x0 else -1; return lathe([(x0,r),(x1-ch*s,r),(x1,r-ch)],mat,part,(0,y,z),'x',n) if 1 else None
def screw(x,y,z,r,side,mat='worn',part='body',a=.5):
    o=lathe([(0,r),(.0009,r),(.0013,r*.86)],mat,part,(x,y,z),(side,0,0),16); b=box(.0012,r*2.2,.0009,x+side*.0013,y,z,'black',part,0,(a,0,0)); return o
def loft(secs,mat,part='body',n=28,bev=0,capr=.6,name='loft'):
    """secs: (z, yc, halfheight, halfwidth, squareness, [toe = top narrower factor]); smooth organic shapes such as stocks"""
    from scipy.interpolate import PchipInterpolator as PI
    S=np.array([list(s)+[1]*(6-len(s)) for s in secs],float); S=S[np.argsort(S[:,0])]; z=S[:,0]; q=np.unique(np.concatenate([np.linspace(a,b,max(2,int((b-a)/.022)+1)) for a,b in zip(z[:-1],z[1:])])); I=[PI(z,S[:,k])(q) for k in range(1,6)]; V=[];F=[]
    for j,zz in enumerate(q):
        yc,h,w,p,tw=[I[k][j] for k in range(5)]
        for i in range(n): t=2*math.pi*i/n; c,s=math.cos(t),math.sin(t); ex=2/p; X=w*math.copysign(abs(c)**ex,c); Y=h*math.copysign(abs(s)**ex,s); X*=1+(tw-1)*(Y/h*.5+.5); V.append((X,yc+Y,zz))
    m=len(q)
    for j in range(m-1):
        for i in range(n): k=(i+1)%n; F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    F.append(tuple(range(n))[::-1]); F.append(tuple((m-1)*n+i for i in range(n))); return new(name,V,F,mat,part,bev,2,50)
def sweep(path,r,mat,part='body',n=10,flat=1.0,closed=False,round_=0):
    """round or flattened bar along a path of points"""
    if round_ and len(path)>3:
        from scipy.interpolate import PchipInterpolator as PI
        Q=np.array(path,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; from scipy.interpolate import make_interp_spline as MS; sp=MS(t,Q,k=3); path=[tuple(sp(x)) for x in np.linspace(0,t[-1],round_)]
    P=[Vector(p) for p in path]; V=[];F=[]; up=Vector((1,0,0)); m=len(P)
    for j,p in enumerate(P):
        a=P[(j-1)%m] if (j or closed) else p; b=P[(j+1)%m] if (j<m-1 or closed) else p; d=(b-a).normalized(); u=(up-d*up.dot(d)).normalized() if abs(up.dot(d))<.98 else Vector((0,1,0)); w=d.cross(u)
        for i in range(n): t=2*math.pi*i/n; V.append(p+u*(r*math.cos(t))+w*(r*flat*math.sin(t)))
    for j in range(m if closed else m-1):
        for i in range(n): k=(i+1)%n; q=(j+1)%m; F.append((j*n+i,j*n+k,q*n+k,q*n+i))
    if not closed: F.append(tuple(range(n))[::-1]); F.append(tuple((m-1)*n+i for i in range(n)))
    return new('sweep',V,F,mat,part,0,2,60)
def arc(cz,cy,r,a0,a1,n=10,x=0,ry=None): return [(x,cy+(ry or r)*math.sin(math.radians(a)),cz+r*math.cos(math.radians(a))) for a in np.linspace(a0,a1,n)]
def strap(path,w,t,mat,part='body'):
    P=[Vector(p) for p in path]; V=[];F=[]
    for j,p in enumerate(P):
        d=(P[min(j+1,len(P)-1)]-P[max(j-1,0)]).normalized(); nrm=d.cross(Vector((1,0,0))).normalized(); 
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): V.append(p+Vector((a*w/2,0,0))+nrm*(b*t/2))
    for j in range(len(P)-1):
        for i in range(4): k=(i+1)%4; F.append((j*4+i,j*4+k,(j+1)*4+k,(j+1)*4+i))
    F+= [(0,1,2,3),tuple((len(P)-1)*4+i for i in range(4))]; return new('strap',V,F,mat,part,.0003,1,40)
def cut(o,c):
    """subtract c from o, once o's own bevel is on"""
    solidify(o); m=o.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'; apply(o); OBJ.remove(c); bpy.data.objects.remove(c); return o
def apply(o):
    dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
def solidify(o):
    if o['bev']>0:
        m=o.modifiers.new('bev','BEVEL'); m.width=o['bev']; m.segments=int(o['seg']); m.limit_method='ANGLE'; m.angle_limit=math.radians(o['ang']); m.harden_normals=False; m.use_clamp_overlap=True; apply(o); o['bev']=0
TEXT=[]
def text(s,size,x,y,z,side=1,mat='engrave',rot=0,top=False):
    """stamped lettering, only for the texture bake. side 1 = right face, -1 = left face, top = read from behind"""
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.00012; o=bpy.data.objects.new('t',cu); C.collection.objects.link(o); C.view_layer.update(); dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o=bpy.data.objects.new('text',me); C.collection.objects.link(o)
    if top: R=Matrix(((1,0,0),(0,0,1),(0,-1,0))).to_4x4()
    else: R=Matrix(((0,0,side),(0,1,0),(-side,0,0))).to_4x4()
    me.transform(Matrix.Translation((x,y,z))@R@Matrix.Rotation(rot,4,'Z')); o['mat']=mat; TEXT.append(o); return o
