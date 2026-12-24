"""Jump jacket and trousers. Cut oversize, hung on the man, pushed up at the cuffs, pulled in at the belt, and left to settle."""
from common import *
import bpy,bmesh,time
from mathutils import Vector
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.gravity=(0,-9.81,0)
def mk(name,P,F):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(map(float,p)) for p in P],[],[list(map(int,f)) for f in F]); m.update(); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); return o
def get(o,dep=False):
    if dep: e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh()
    else: m=o.data
    P=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',P); F=[list(p.vertices) for p in m.polygons]; return P.reshape(-1,3),F
TP,TF,_=sub(V,QUADS['helper-tights'])
def piece(name,cuts,extrude=None,lev=2):
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in TP]; [bm.faces.new([vs[i] for i in f]) for f in TF]; bm.verts.ensure_lookup_table()
    for co,no in cuts: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    if extrude:
        yb,step,n,flare=extrude; loop=[e for e in bm.edges if e.is_boundary and all(abs(v.co.y-yb)<1e-4 for v in e.verts)]
        for k in range(n):
            r=bmesh.ops.extrude_edge_only(bm,edges=loop); nv=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; loop=[e for e in r['geom'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]; loop=[e for e in loop if all(v in nv for v in e.verts)]
            for v in nv: v.co.y-=step; r_=Vector((v.co.x,0,v.co.z-.01)); v.co+=r_.normalized()*flare
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); m=bpy.data.meshes.new(name); bm.to_mesh(m); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o)
    if name!='col':
        md=o.modifiers.new('s','SUBSURF'); md.levels=lev; md.boundary_smooth='PRESERVE_CORNERS'; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); o.select_set(False)
    return o
def iso(o,L=.009):
    import pymeshlab as ml
    P,F=get(o); T_=np.array([t for f in F for t in ((f[0],f[1],f[2]),(f[0],f[2],f[3]))[:len(f)-2]]); ms=ml.MeshSet(); ms.add_mesh(ml.Mesh(P,T_)); ms.meshing_isotropic_explicit_remeshing(iterations=8,targetlen=ml.PureValue(L),adaptive=False,checksurfdist=False,featuredeg=60); m=ms.current_mesh(); n=o.name; bpy.data.objects.remove(o); q=mk(n,m.vertex_matrix(),m.face_matrix()); print(n,'even mesh',m.vertex_number()); return q
def nrms(o): o.data.update(); N=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',N); return N.reshape(-1,3)
def setco(o,P): o.data.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); o.data.update()
def lap(P,F,it,w=.5,keep=None):
    e=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); e=np.vstack([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(P))[:,None]
    for _ in range(it):
        s=np.stack([np.bincount(e[:,0],P[e[:,1],k],minlength=len(P)) for k in range(P.shape[1])],1)/np.maximum(n,1); Q=P*(1-w)+s*w; P=Q if keep is None else np.where(keep[:,None],P,Q)
    return P
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
j=lambda n:HEAD[BI[n]]
def armt(P):  # how far along the arm: 0 shoulder, 1 wrist; and distance test
    out=np.full(len(P),-1.); 
    for s in('.L','.R'):
        a,b,c=j('upperarm01'+s),j('lowerarm01'+s),j('wrist'+s); L1=np.linalg.norm(b-a);L2=np.linalg.norm(c-b); side=P[:,0]*(1 if s=='.L' else -1)>.0
        d1=(b-a)/L1; d2=(c-b)/L2; t1=(P-a)@d1; t2=(P-b)@d2; r1=np.linalg.norm(P-a-np.clip(t1,0,L1)[:,None]*d1,axis=1); r2=np.linalg.norm(P-b-np.clip(t2,0,L2+.05)[:,None]*d2,axis=1); t=np.where(r1<r2,np.clip(t1,0,L1),L1+t2)/(L1+L2); ok=side&(np.minimum(r1,r2)<.085)&(np.abs(P[:,0])>.19); out=np.where(ok,t,out)
    return out
def drape(o,pin,bunch,shrink,ease,frames=46,bend=5,tens=30,name='x',thick=.004):
    P,F=get(o); N=nrms(o); P0=lap(P+N*ease[:,None],F,3); setco(o,P0); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='b'); k.data.foreach_set('co',(P0+bunch).astype(np.float32).ravel()); k.value=0; k.keyframe_insert('value',frame=2); k.value=1; k.keyframe_insert('value',frame=26)
    g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(pin[i]),'REPLACE') for i in np.where(pin>0)[0]]; g=o.vertex_groups.new(name='shr'); [g.add([int(i)],float(shrink[i]),'REPLACE') for i in np.where(shrink>.01)[0]]
    c=o.modifiers.new('c','CLOTH'); s=c.settings; s.quality=7; s.mass=.32; s.tension_stiffness=s.compression_stiffness=tens; s.shear_stiffness=9; s.bending_stiffness=bend; s.tension_damping=s.compression_damping=8; s.bending_damping=.6; s.air_damping=2; s.vertex_group_mass='pin'; s.pin_stiffness=1; s.vertex_group_shrink='shr'; s.shrink_min=0; s.shrink_max=.24; c.collision_settings.distance_min=.004; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.004; c.point_cache.frame_end=frames
    t=time.time()
    for f in range(1,frames+1): sc.frame_set(f)
    Q,F=get(o,True); print(name,len(Q),'verts',round(time.time()-t),'s','max move',np.abs(Q-P0).max().round(3),flush=True); np.savez(OUT+name+'.npz',P=Q,F=np.array(F),P0=P0); return Q
col=piece('col',[]); P,F=get(col); setco(col,P-nrms(col)*.003); cP,cF=get(col); col.modifiers.new('k','COLLISION'); col.collision.thickness_outer=.003; col.collision.cloth_friction=12
which=sys.argv[1:] or ['trousers','jacket']
if 'trousers' in which:
    o=piece('trousers',[((0,.24,0),(0,1,0)),((0,-.61,0),(0,-1,0))]); o=iso(o); P,F=get(o); y=P[:,1]; keep=np.abs(P[:,0])<.42; ease=.010+.030*S(.12,-.12,y)*S(-.62,-.5,y)+.008*S(-.1,-.3,y)
    B_=np.zeros_like(P); B_[:,1]=.085*S(-.30,-.59,y); pin=np.where(y>.2,1.,0)+np.where(y<-.588,1.,0); ank=np.exp(-((y+.60)/.02)**2); drape(o,np.minimum(pin,1),B_,np.zeros(len(P)),ease,name='trousers',bend=4.5)
if 'jacket' in which:
    z=np.load(OUT+'trousers.npz'); u=z['P'][:,1]; F_=[f for f in z['F'] if u[f].min()>-.30]; bpy.data.objects.remove(col); P2=np.vstack([cP,z['P']]); hide=[f for f in cF if P2[f][:,1].max()<.235 and np.abs(P2[f][:,0]).max()<.3]; hs={tuple(f) for f in hide}; col=mk('col2',P2,[f for f in cF if tuple(f) not in hs]+[[int(i)+len(cP) for i in f] for f in F_]); col.modifiers.new('k','COLLISION'); col.collision.thickness_outer=.004; col.collision.cloth_friction=8
    o=iso(piece('jacket',[((0,.10,0),(0,-1,0))],(.10,.047,5,.0035))); P,F=get(o); at=armt(P); y=P[:,1]; arm=S(.0,.2,at)
    ease=.016+.012*S(.62,.45,y)*(1-arm)+.024*S(.17,.02,y)*(1-arm)+.012*arm*S(.05,.4,at)+.006*S(.35,.55,at)*S(.8,.6,at); ease*=S(.755,.69,y)*.75+.25
    B_=np.zeros_like(P)
    for s,sg in(('.L',1),('.R',-1)):
        m=(at>.55)&(P[:,0]*sg>0); d=j('lowerarm01'+s)-j('wrist'+s); d/=np.linalg.norm(d); B_[m]+=d*(.046*S(.5,.97,at[m]))[:,None]; q=P[m]-j('wrist'+s); q-=(q@d)[:,None]*d; B_[m]-=q*(.30*S(.9,.985,at[m]))[:,None]
    pin=np.where((y>.715)&(at<.02),1.,0)+np.where(at>.965,1.,0); waist=np.exp(-((y-.205)/.028)**2)*(at<.02); drape(o,np.minimum(pin,1),B_,waist,ease,name='jacket')
