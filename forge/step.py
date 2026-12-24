"""Steps an asset down from its master. python3 forge/step.py field-car story|game|far [size] [--light]
Each version is rebuilt from the same recipe with fewer faces, then photographed onto itself: colour, bumps, and occlusion + roughness + metal.
--light also photographs the light falling on it (story only): the whole path-traced look, for almost nothing to draw."""
import sys,os,json; from forge_boot import *
def atlas(o,size,small=()):
    me=o.data; u=me.uv_layers.new(name='atlas'); me.uv_layers.active=u; bpy.context.view_layer.objects.active=o
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58),island_margin=0,area_weight=.2,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    names=[m.name.split('.')[0] for m in me.materials]; k=np.array([.45 if a in small else .75 if a=='steel-dark' else 1.25 if a in('dial','canvas','olive-marked') else 1. for a in names]); mi=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); ls=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',ls); s=np.repeat(k[mi],ls); a=np.zeros(len(me.loops)*2,np.float32); u=me.uv_layers['atlas']; u.data.foreach_get('uv',a); a=a.reshape(-1,2)*s[:,None]; u.data.foreach_set('uv',a.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=3./size,rotate=True,scale=True); bpy.ops.object.mode_set(mode='OBJECT')
    u.data.foreach_get('uv',a2:=np.zeros(len(me.loops)*2,np.float32)); return a2
def target(o,img):
    for m in o.data.materials:
        t=m.node_tree; n=t.nodes.get('BAKE') or t.nodes.new('ShaderNodeTexImage'); n.name='BAKE'; n.image=img; t.nodes.active=n
def reroute(o,what):   # send one property out as plain light, or put the surface back
    for m in o.data.materials:
        t=m.node_tree; s=t.nodes['SURF']
        if what is None: t.links.new(t.nodes['BSDF'].outputs[0],s.inputs[0]); continue
        e=t.nodes.get('EM') or t.nodes.new('ShaderNodeEmission'); e.name='EM'
        if what=='c': t.links.new(t.nodes['OUT_c'].outputs[2],e.inputs[0])
        else:
            c=t.nodes.get('ORM') or t.nodes.new('ShaderNodeCombineColor'); c.name='ORM'; a=t.nodes.get('AOB') or t.nodes.new('ShaderNodeAmbientOcclusion'); a.name='AOB'; a.samples=8; a.inputs['Distance'].default_value=.45; t.links.new(a.outputs['AO'],c.inputs[0]); t.links.new(t.nodes['OUT_r'].outputs[0],c.inputs[1]); t.links.new(t.nodes['OUT_m'].outputs[0],c.inputs[2]); t.links.new(c.outputs[0],e.inputs[0])
        t.links.new(e.outputs[0],s.inputs[0])
def run(asset,t,size,light=False,spp=8):
    import cv2; sc=fresh(); PLACED.clear(); ONCE.clear(); T0=time.time(); R=build(asset,t); solid=[k for k in R if not k.endswith('_glass')]; print(t,{k:len(o.data.loop_triangles) for k,o in R.items()},flush=True); W=ROOT+'things/'
    glass=R.get(asset+'_glass'); sc.render.bake.margin=max(2,size//512); sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.view_settings.view_transform='Standard'
    if light: stage(sc)
    if glass: glass.hide_render=True      # glass must not shade the seats behind it
    # several solids share one sheet: join for packing by giving each its own slice
    sheets=solid; 
    if len(solid)>1:   # repeated parts get a quarter of the sheet, the body the rest
        slots={k:None for k in solid}
    for k in solid: atlas(R[k],size,('rusted',))
    if len(solid)>1:
        reps=[k for k in solid if k!=asset]
        for k in solid:
            u=R[k].data.uv_layers['atlas']; a=np.zeros(len(R[k].data.loops)*2,np.float32); u.data.foreach_get('uv',a); a=a.reshape(-1,2)
            if k==asset: a=a*[1,.72]+[0,.28]
            else: i=reps.index(k); a=a*.278+[i*.28+.001,.001]
            u.data.foreach_set('uv',a.astype(np.float32).ravel())
    def bake(nm,kind,data,n_,**kw):
        S=kw.pop('size',size); img=bpy.data.images.new(nm,S,S,float_buffer=nm=='l'); img.colorspace_settings.name='Non-Color' if data else 'sRGB'; sc.cycles.samples=n_; first=True
        for k in solid: target(R[k],img); [q.select_set(False) for q in bpy.context.selected_objects]; R[k].select_set(True); bpy.context.view_layer.objects.active=R[k]; t1=time.time(); bpy.ops.object.bake(type=kind,use_clear=first,**kw); first=False
        a=np.zeros(S*S*4,np.float32); img.pixels.foreach_get(a); a=a.reshape(S,S,4)[::-1,:,:3]; print(' baked',nm,S,round(time.time()-t1),'s',flush=True); return a
    [reroute(R[k],'c') for k in solid]; c=bake('c','EMIT',False,spp); [reroute(R[k],'orm') for k in solid]; o=bake('orm','EMIT',True,spp*2); [reroute(R[k],None) for k in solid]; nr=bake('n','NORMAL',True,spp)
    w=lambda nm,a,q:cv2.imwrite(f'{W}{asset}.{t}_{nm}.webp',(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]); w('c',c,88); w('n',nr,92); w('orm',o,86)
    if light:
        for m in {m for k in solid for m in R[k].data.materials}: m.node_tree.nodes['BSDF'].inputs['Specular IOR Level'].default_value=.5
        glass and setattr(glass,'hide_render',False); L=bake('l','DIFFUSE',True,int(os.environ.get('LSPP','96')),size=size//2,pass_filter={'DIRECT','INDIRECT'}); L=cv2.bilateralFilter(np.ascontiguousarray(L),5,.12,3); m=float(np.percentile(L,99.7)); w('l',(np.clip(L/m,0,1))**.5,92); json.dump(dict(range=m,sky='rural_winter_roadside'),open(f'{W}{asset}.{t}_light.json','w'))
    # out as one file: the solid parts, copies of repeated ones, and the glass
    for k in solid+([asset+'_glass'] if glass else []):
        me=R[k].data
        for u in [x.name for x in me.uv_layers if x.name!='atlas']: me.uv_layers.remove(me.uv_layers[u])
        me.materials.clear()
    copies=[]; 
    for i,(kind,M) in enumerate(PLACED):
        q=bpy.data.objects.new(f'{kind}.{i+1}',R[kind].data); bpy.context.collection.objects.link(q); q.matrix_world=M@Matrix.Translation((0,0,-.362)); copies.append(q)
    for q in bpy.data.objects: q.select_set(False)
    out=[R[asset]]+copies+([glass] if glass else []); [q.select_set(True) for q in out]; bpy.ops.export_scene.gltf(filepath=f'{W}{asset}.{t}.glb',export_format='GLB',use_selection=True,export_materials='NONE',export_tangents=False)
    n_=sum(len(q.data.loop_triangles) for q in out); print('done',asset,t,n_,'triangles,',round(os.path.getsize(f'{W}{asset}.{t}.glb')/1e6,2),'MB,',round(time.time()-T0),'s',flush=True); return n_
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')]; run(a[0],a[1],int(a[2]) if len(a)>2 else dict(story=4096,game=2048,far=512)[a[1]],'--light' in sys.argv,int(os.environ.get('SPP','8')))
