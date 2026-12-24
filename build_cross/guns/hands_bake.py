import json,base64; from kit import *; import mats; from mats import *; from PIL import Image
import numpy as np
D=np.load('hands.npz'); reset(); sc=C.scene; sc['gun']='hand'; rng=np.random.default_rng(3)
def cloth(v,H,A,side):
    """sleeve: the forearm, let out and creased"""
    ids=np.unique(A); return ids
out={}; 
def build(pose,H,A,s):
    P=D[pose]; R=D['rest']; obs=[]; e,w=D['joints_'][0 if s=='r' else 2:][:2]; ax=(w-e)/np.linalg.norm(w-e); L=np.linalg.norm(w-e)
    for F,mt in((H,'glove'),(A,'sleeve')):
        ids=np.unique(F); m=-np.ones(len(P),int); m[ids]=np.arange(len(ids)); me=bpy.data.meshes.new(mt); me.from_pydata(R[ids].tolist(),[],m[F].tolist()); me.update(); a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',R[ids].astype(np.float32).ravel()); a=me.attributes.new('posed','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',P[ids].astype(np.float32).ravel()); o=bpy.data.objects.new(mt,me); C.collection.objects.link(o); obs.append(o)
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); 
        for at_,sg in (((L-.034,-1),) if mt=='glove' else ((L-.018,1),(.045,-1))): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector(e+ax*at_),plane_no=Vector(ax*sg),clear_outer=True)
        ly=bm.verts.layers.float_vector['posed']
        for v in bm.verts: v.co=v[ly]
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        if mt=='sleeve':
            n=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',n); n=n.reshape(-1,3); p=np.empty_like(n).ravel(); me.vertices.foreach_get('co',p); p=p.reshape(-1,3); r=np.empty(len(n)*3); me.attributes['rest'].data.foreach_get('vector',r); r=r.reshape(-1,3); t=(r-e)@ax; k=.0125+.0035*np.sin(t*150+np.sin(r[:,1]*90)*1.4)+.0025*np.sin(t*66+r[:,2]*60); k+=.003*np.clip((t-(L-.03))/.012,0,1); me.vertices.foreach_set('co',(p+n*k[:,None]).ravel()); me.update()
        else:
            n=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',n); p=np.empty(len(n)); me.vertices.foreach_get('co',p); me.vertices.foreach_set('co',p+n*.0012); me.update()
        s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=1; apply(o)
        if mt=='sleeve': q=o.modifiers.new('k','SOLIDIFY'); q.thickness=-.002; q.offset=0; apply(o)
        o['part']=mt; [setattr(f,'use_smooth',True) for f in o.data.polygons]
    return obs
# materials in rest space, so every pose shares one picture
def rm(name,fn):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes;L=t.links; bs=next(n for n in N if n.type=='BSDF_PRINCIPLED'); at=N.new('ShaderNodeAttribute'); at.attribute_name='rest'
    def noise(s,d=4,r=.6): v=N.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; L.new(at.outputs['Vector'],v.inputs[0]); v.inputs[1].default_value=s if isinstance(s,tuple) else (s,)*3; n=N.new('ShaderNodeTexNoise'); L.new(v.outputs[0],n.inputs['Vector']); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; return n.outputs[0]
    def vor(s): v=N.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; L.new(at.outputs['Vector'],v.inputs[0]); v.inputs[1].default_value=(s,)*3; n=N.new('ShaderNodeTexVoronoi'); n.feature='DISTANCE_TO_EDGE'; L.new(v.outputs[0],n.inputs['Vector']); n.inputs['Scale'].default_value=1; return n.outputs['Distance']
    def mth(op,a,b): n=N.new('ShaderNodeMath'); n.operation=op; [L.new(x,n.inputs[i]) if not isinstance(x,(int,float)) else setattr(n.inputs[i],'default_value',x) for i,x in enumerate((a,b))]; return n.outputs[0]
    def step(x,a,b): n=N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L.new(x,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
    def mix(f,a,b): n=N.new('ShaderNodeMixRGB'); [L.new(x,n.inputs[i]) if not isinstance(x,(tuple,int,float)) else setattr(n.inputs[i],'default_value',(*x,1) if isinstance(x,tuple) else x) for i,x in enumerate((f,a,b))]; return n.outputs[0]
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=12; ao.inputs['Distance'].default_value=.02; c,rough,b=fn(noise,vor,mth,step,mix,ao.outputs['AO']); L.new(c,bs.inputs['Base Color']); L.new(rough,bs.inputs['Roughness']); bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=1; L.new(b,bp.inputs['Height']); L.new(bp.outputs[0],bs.inputs['Normal']); em=N.new('ShaderNodeEmission'); o=next(n for n in N if n.type=='OUTPUT_MATERIAL'); cc=N.new('ShaderNodeCombineColor'); L.new(ao.outputs['AO'],cc.inputs[0]); L.new(rough,cc.inputs[1]); cc.inputs[2].default_value=0
    def ch(k):
        if k is None: L.new(bs.outputs[0],o.inputs[0]); return
        for l in list(em.inputs[0].links): L.remove(l)
        L.new(c if k=='col' else cc.outputs[0],em.inputs[0]); L.new(em.outputs[0],o.inputs[0])
    CH[name]=ch; return m
def glove(noise,vor,mth,step,mix,ao):
    cr=vor(330); big=noise(30); w=step(noise(70,3),.5,.72); c=mix(step(big,.3,.7),(.105,.048,.020),(.200,.105,.048)); c=mix(mth('MULTIPLY',step(cr,.10,.0),.65),c,(.030,.013,.006)); c=mix(mth('MULTIPLY',w,.35),c,(.27,.165,.085)); c=mix(mth('MULTIPLY',step(ao,.65,.1),.8),c,(.022,.012,.007)); c=mix(mth('MULTIPLY',step(noise(24,4),.52,.7),.4),c,(.13,.10,.065))
    return c,mth('ADD',.52,mth('MULTIPLY',step(cr,.1,0),.25)),mth('ADD',mth('MULTIPLY',step(cr,.0,.16),.00035),mth('MULTIPLY',noise(160,3),.0008))
def sleeve(noise,vor,mth,step,mix,ao):
    c=mix(step(noise(22),.3,.7),(.150,.128,.070),(.225,.196,.115)); c=mix(mth('MULTIPLY',step(noise(1500,1),.5,.6),.35),c,(.09,.076,.042)); c=mix(mth('MULTIPLY',step(ao,.8,.2),.75),c,(.045,.036,.020)); c=mix(mth('MULTIPLY',step(noise(15,5),.53,.68),.45),c,(.095,.070,.040))
    return c,mth('ADD',.9,0.),mth('ADD',mth('MULTIPLY',noise((90,30,30),4),.004),mth('MULTIPLY',noise(1500,1),.0002))
MG,MS=rm('glove',glove),rm('sleeve',sleeve)
def join(obs,name):
    for o in obs: o.data.materials.clear(); o.data.materials.append(MG if o['part']=='glove' else MS)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; C.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=C.view_layer.objects.active; o.name=name; m=o.modifiers.new('d','DECIMATE'); m.ratio=.2; m=o.modifiers.new('t','TRIANGULATE'); apply(o); return o
def unwrap(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(75),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
JS={}; R=1024
for i,(pose,s) in enumerate((('stock','r'),('pistol','r'),('fore','l'),('open','r'))):
    o=join(build(pose,D['H'+s],D['A'+s],s),pose); unwrap(o); o.data.transform(Matrix.Translation((i*1.0,0,0))); OBJ.append(o)
# one sheet for all four: quarter each
for i,o in enumerate(OBJ):
    for l in o.data.uv_layers.active.data: l.uv=(l.uv[0]*.5+(i%2)*.5,l.uv[1]*.5+(i//2)*.5)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in OBJ]; C.view_layer.objects.active=OBJ[0]
sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.render.bake.margin=5; A='/home/claude/trench/site/art/'
for k,ty,n in(('col','EMIT',16),('orm','EMIT',16),('nrm','NORMAL',8)):
    for ch in(CH['glove'],CH['sleeve']): ch(None if k=='nrm' else k)
    img=bpy.data.images.new(k,R,R,float_buffer=True,is_data=True)
    for m in(MG,MS): t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; m.node_tree.nodes.active=t
    sc.cycles.samples=n; bpy.ops.object.bake(type=ty); a=np.empty(R*R*4,np.float32); img.pixels.foreach_get(a); a=np.clip(a.reshape(R,R,4)[::-1,:,:3],0,1)
    if k=='col': a=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
    Image.fromarray((a*255+.5).astype(np.uint8)).save(A+'gun_hand'+{'col':'','orm':'_o','nrm':'_n'}[k]+'.webp',quality=88,method=6)
b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode()
P=[];N=[];U=[];I=[];parts=[];nv=0
for i,o in enumerate(OBJ):
    me=o.data; nl=len(me.loops); p=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',p); p=p.reshape(-1,3)-[i,0,0]; vi=np.empty(nl,int); me.loops.foreach_get('vertex_index',vi); n=np.empty(nl*3); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3); u=np.empty(nl*2); me.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2); q=p[vi]; key=np.c_[np.round(q*20000),np.round(n*60),np.round(u*8192)].astype(np.int64); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); parts.append([sum(len(x) for x in I),nl]); I.append(inv.ravel()+nv); nv+=len(ix); P.append(q[ix]);N.append(n[ix]);U.append(u[ix])
    print(o.name,'tris',nl//3,'box',q.min(0).round(3),q.max(0).round(3))
json.dump(dict(p=b(np.round(np.concatenate(P)*20000),'<i2'),n=b(np.round(np.concatenate(N)*127),'i1'),u=b(np.round(np.clip(np.concatenate(U),0,1)*65535),'<u2'),i=b(np.concatenate(I),'<u2'),parts=parts),open('hand.json','w')); print('verts',nv)
