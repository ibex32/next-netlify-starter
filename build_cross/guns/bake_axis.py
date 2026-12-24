import sys,json,base64,time; from models import *; from axis import *; import mats; from mats import *; from PIL import Image
g=sys.argv[1]; R=1024 if g in('kar','mpf','mgbig','colt','nade','kit','car') else 2048; t0=time.time()
reset(); OBJ.clear(); TEXT.clear(); sc=C.scene; sc['gun']=g; info=GUNS[g](); SCL=info.pop("scale",20000)
for o in OBJ+TEXT:
    if 'bev' in o: solidify(o)
    o.data.materials.clear(); o.data.materials.append(mat(o['mat']))
    for p in o.data.polygons: p.use_smooth=True
    if 'ang' in o: o.data.set_sharp_from_angle(angle=math.radians(38 if g!='car' else 9))
parts=['body','bolt','mag','fresh','stand']; SC=20000
for o in OBJ: at=o.data.attributes.new('part','INT','FACE'); at.data.foreach_set('value',[parts.index(o['part'])]*len(o.data.polygons))
def sel(L,act): 
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C.view_layer.objects.active=act
# the loose rounds and magazines sit apart, so nothing shadows anything it should not
for o in OBJ:
    if o['part'] in('fresh','stand'): o.data.transform(Matrix.Translation((0,.6 if o['part']=='fresh' else -1.2,0)))
    if g=='car' and o['part']!='body': o.data.transform(Matrix.Translation((4.0 if o['part']=='mag' else -4.0,0,0)))
    if g=='kit' and o['part']=='bolt': o.data.transform(Matrix.Translation((.5,0,0)))
sel(OBJ,OBJ[0]); bpy.ops.object.join(); low=C.view_layer.objects.active; low.name='low'; mod=low.modifiers.new('t','TRIANGULATE'); mod.keep_custom_normals=True; bpy.ops.object.modifier_apply(modifier='t')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0,area_weight=.2); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
me=low.data; uv=me.uv_layers.active.data; pt=me.attributes['part'].data; bel=g in('mg42','m1919')
for p in me.polygons:
    k=pt[p.index].value; f=1 if g=='nade' else .45 if k==3 else .55 if (k==2 and bel) else 1
    if f<1:
        for l in p.loop_indices: uv[l].uv=uv[l].uv*f
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0016 if R==2048 else .003,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
hi=low.copy(); hi.data=low.data.copy(); C.collection.objects.link(hi); hi.name='hi'
tgt=bpy.data.materials.new('tgt'); tgt.use_nodes=True; low.data.materials.clear(); low.data.materials.append(tgt); low.data.polygons.foreach_set('material_index',[0]*len(low.data.polygons)); im=tgt.node_tree.nodes.new('ShaderNodeTexImage'); tgt.node_tree.nodes.active=im
low.hide_render=False
sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.render.bake.use_selected_to_active=True; sc.render.bake.cage_extrusion=.0005 if g!='car' else .012; sc.render.bake.max_ray_distance=.0012 if g!='car' else .03; sc.render.bake.margin=6; sc.view_settings.view_transform='Standard'
out={}
for k,ty,n in (('col','EMIT',14),('orm','EMIT',14),('nrm','NORMAL',10)):
    for ch in CH.values(): ch(None if k=='nrm' else k)
    img=bpy.data.images.new(k,R,R,float_buffer=True,is_data=True); im.image=img; sc.cycles.samples=max(6,n//2); sel([hi]+TEXT+[low],low); bpy.ops.object.bake(type=ty); a=np.empty(R*R*4,np.float32); img.pixels.foreach_get(a); out[k]=a.reshape(R,R,4)[::-1,:,:3]; print(g,k,round(time.time()-t0),'s',flush=True)
A='/home/claude/trench/site/art/'
c=np.clip(out['col'],0,1); c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055); Image.fromarray((c*255+.5).astype(np.uint8)).save(A+f'gun_{g}.webp',quality=88,method=6)
for k,nm in(('orm','o'),('nrm','n')): i=Image.fromarray((np.clip(out[k],0,1)*255+.5).astype(np.uint8)); i=i.resize((1024,1024),Image.LANCZOS) if R>1024 else i; i.save(A+f'gun_{g}_{nm}.webp',quality=90,method=6)
me=low.data; nl=len(me.loops); P=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); vi=np.empty(nl,int); me.loops.foreach_get('vertex_index',vi); N=np.empty(nl*3); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); U=np.empty(nl*2); me.uv_layers.active.data.foreach_get('uv',U); U=U.reshape(-1,2); pv=np.empty(len(me.polygons),int); me.attributes['part'].data.foreach_get('value',pv); lp=np.repeat(pv,3); Q=P[vi]; Q[lp==3,1]-=.6; Q[lp==4,1]+=1.2
if g=='car': Q[lp==2,0]-=4.0; Q[lp==1,0]+=4.0
if g=='kit': Q[lp==1,0]-=.5
key=np.c_[np.round(Q*20000),np.round(N*100),np.round(U*8192),lp].astype(np.int64); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1,3); order=np.argsort(pv,kind='stable'); idx=inv[order]; groups=[[int((pv[order]<k).sum()*3),int((pv==k).sum()*3)] for k in range(5)]
b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode()
json.dump(dict(p=b(np.round(Q[ix]*SCL),'<i2'),n=b(np.round(N[ix]*127),'i1'),u=b(np.round(np.clip(U[ix],0,1)*65535),'<u2'),i=b(idx,'<u2'),parts=groups,info=info,scale=SCL),open(f'{g}.json','w')); print(g,'DONE verts',len(ix),'tris',len(idx),'secs',round(time.time()-t0),flush=True)
