"""Takes one honest picture of each asset under a grey sky, for the shelf and for searching by look. python3 forge/picture.py [id ...] (none: every asset without one)"""
import sys,json,glob; from forge_boot import *; from forge import finish as FN
def look(m,A):
    n=m.split('.')[0]; g=FN.G(n+A['id']); s=(1,1)
    if A['kind']=='structure':
        if n.startswith('glass'): return g.done(FN.lin('#ffb45a' if 'lit' in n else '#0b0d0f'),.2,0.,[],0,**({'Emission_Strength':2.5,'Emission_Color':FN.lin('#ff9a40')} if 'lit' in n else {}))
        if n.startswith('leaf'):      # cut round, thin, and lit through from behind
            t=g.tex(ROOT+'materials/'+n.replace('/','-')+'_c.webp',s,uv=True); a=g.N('ShaderNodeAttribute',attribute_name='Color'); q=g.N('ShaderNodeSeparateColor'); g.L(a.outputs[0],q.inputs[0]); k=g.N('ShaderNodeVectorMath',operation='SCALE'); g.L(t,k.inputs[0]); g.L(g.m_('MULTIPLY',g.lerp(.8,1.25,q.outputs[1]),g.lerp(.45,1.,q.outputs[0])),k.inputs['Scale']); b=g.done(k.outputs[0],.88,0.,[],0); T=g.t; bs=T.nodes['BSDF']; im=[x for x in T.nodes if x.type=='TEX_IMAGE'][0]; mp=[x for x in T.nodes if x.type=='MAPPING'][0]; mp.inputs['Scale'].default_value=(1,-1,1); mp.inputs['Location'].default_value=(0,1,0); tr=g.N('ShaderNodeBsdfTranslucent'); g.L(k.outputs[0],tr.inputs[0]); ge=g.N('ShaderNodeNewGeometry'); g.L(ge.outputs['True Normal'],bs.inputs['Normal']); g.L(ge.outputs['True Normal'],tr.inputs['Normal']); mx=g.N('ShaderNodeMixShader'); mx.inputs[0].default_value=.38; g.L(bs.outputs[0],mx.inputs[1]); g.L(tr.outputs[0],mx.inputs[2]); tp=g.N('ShaderNodeBsdfTransparent'); cu=g.N('ShaderNodeMixShader'); g.L(im.outputs[1],cu.inputs[0]); g.L(tp.outputs[0],cu.inputs[1]); g.L(mx.outputs[0],cu.inputs[2]); ou=[x for x in T.nodes if x.type=='OUTPUT_MATERIAL'][0]; g.L(cu.outputs[0],ou.inputs[0]); return b
        f=ROOT+'materials/'+('bark-oak' if n=='bark/twig' else n.replace('/','-')); c=g.tex(f+'_c.webp',s,uv=True); a=g.N('ShaderNodeAttribute',attribute_name='Color'); q=g.N('ShaderNodeSeparateColor'); g.L(a.outputs[0],q.inputs[0]); c=g.mix(c,g.tex(ROOT+'materials/moss-cushion_c.webp',1.2),g.ss(.40,.62,g.m_('ADD',g.m_('MULTIPLY',q.outputs[2],1.25),g.m_('MULTIPLY',g.m_('SUBTRACT',g.noise(4),.5),.75)))) if n!='bark/twig' else c; v=g.lerp(.65,1.3,q.outputs[1]); k=g.N('ShaderNodeVectorMath',operation='SCALE'); g.L(c,k.inputs[0]); g.L(v,k.inputs['Scale']); b=g.done(k.outputs[0],.85,0.,[(g.grey(g.tex(f+'_c.webp',s,uv=True)),.004,.5)],0)
        for nd in g.t.nodes:
            if nd.type=='MAPPING' and nd.inputs[0].links and nd.inputs[0].links[0].from_node.type=='UVMAP': nd.inputs['Scale'].default_value=(1,-1,1); nd.inputs['Location'].default_value=(0,1,0)
        return b
    f=f"{ROOT}things/{A['pictures'] or A['id']}/{n}"; M=A['materials'][n]; b=FN.pictured(n+A['id'],f+'_c.webp',f+'_n.webp' if M['n'] else None,f+'_orm.webp' if M['orm'] else None)
    if M['cut']: t=[x for x in g.t.nodes]; im=[x for x in b.node_tree.nodes if x.type=='TEX_IMAGE' and x.image.filepath.endswith('_c.webp')][0]; b.node_tree.links.new(im.outputs[1],b.node_tree.nodes['BSDF'].inputs['Alpha'])
    return b
def take(id_,out=None,w=420,h=315,spp=20,turn=-32,tier='pc',near=None):
    A=json.load(open(f'{ROOT}things/{id_}/asset.json')); sc=fresh(); sc.cycles.transparent_max_bounces=64; bpy.ops.import_scene.gltf(filepath=f'{ROOT}things/{id_}/{tier}.glb'); O=[o for o in bpy.data.objects if o.type=='MESH']; 
    for o in O:
        o.data.uv_layers[0].name='UVMap'; m=look(o.name,A); o.data.materials.clear(); o.data.materials.append(m)
    if A.get('room'):      # a room is looked into from the front corner, with the lid off
        import bmesh; R=A['room']
        for o in O:
            b=bmesh.new(); b.from_mesh(o.data); M=o.matrix_world; cut=[f for f in b.faces if (lambda q:q.z>R['H']-.24 or q.y<-R['D']/2+.13 or q.x<-R['W']/2+.13 and not(R['hearth']['wall']=='left'))(M@f.calc_center_median())]; bmesh.ops.delete(b,geom=cut,context='FACES'); b.to_mesh(o.data); b.free()
    zs=[(o.matrix_world@Vector(c)).z for o in O for c in o.bound_box]
    if A['kind']=='structure' and min(zs)<-.1 and max(zs)<.12:      # it hangs, so hold it up
        for o in O: o.location.z-=min(zs)
        bpy.context.view_layer.update()
    P=np.array([tuple(o.matrix_world@Vector(c)) for o in O for c in o.bound_box]); lo,hi=P.min(0),P.max(0); lo[2]=max(lo[2],-.05*(hi[2]-lo[2])); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; T=wd.node_tree; e=T.nodes.new('ShaderNodeTexGradient'); t=T.nodes.new('ShaderNodeTexCoord'); mp=T.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,math.radians(90),0); rp=T.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(.42,.46,.50,1); rp.color_ramp.elements[1].color=(.10,.11,.12,1); T.links.new(t.outputs['Generated'],mp.inputs[0]); T.links.new(mp.outputs[0],e.inputs[0]); T.links.new(e.outputs[0],rp.inputs[0]); T.links.new(rp.outputs[0],T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=1.1
    L=bpy.data.lights.new('s','SUN'); L.energy=3.4; L.angle=.09; s=bpy.data.objects.new('s',L); s.rotation_euler=(math.radians(52),0,math.radians(turn-38)); bpy.context.collection.objects.link(s); g=FN.G('floor'); g.done(FN.lin('#5d5f5e'),.9,0.,[],0); bpy.ops.mesh.primitive_plane_add(size=r*60,location=(c[0],c[1],max(lo[2],0 if A['kind']=='structure' else lo[2]))); bpy.context.object.data.materials.append(g.m)
    a=math.radians(turn); d=Vector((math.sin(a)*.93,-math.cos(a)*.93,.36)).normalized(); eye=Vector(c)+d*r*3.15; look_=Vector(c); lens=52
    if near:      # as close as you would stand to use it: walk up from the front until the first thing is that far off
        dg=bpy.context.evaluated_depsgraph_get(); f_=Vector((d.x,d.y,0)).normalized(); zz=lo[2]+min(1.45,max(.05,(hi[2]-lo[2])*.62)); best=None
        for k in(0,.12,-.12,.25,-.25,.4,-.4):
            q=Vector((c[0],c[1],zz))+f_.cross(Vector((0,0,1)))*k*r; hit=sc.ray_cast(dg,q+f_*r*3,-f_)
            if hit[0] and hit[4].name!='Plane' and (best is None or (hit[1]-q).dot(f_)>(best-q).dot(f_)): best=hit[1]
        if best is not None: look_=best; eye=best+f_*max(near,min(near,r*.9))+f_.cross(Vector((0,0,1)))*near*.35+Vector((0,0,near*.12)); lens=34
    camera(sc,eye,look_,lens,64); sc.camera.data.dof.use_dof=False; sc.camera.data.clip_end=1e4; f=out or f'{ROOT}cards/pics/asset-{id_}.png'; shot(sc,f,w,h,spp)
    if not out: import cv2; cv2.imwrite(f[:-4]+'.jpg',cv2.imread(f),[1,88]); os.remove(f)
def compare(id_,out=None):
    """PC on the left, headset on the right; whole above, arm's length below. The shelf picture only ever shows the PC version, and it flatters"""
    import cv2,numpy as np; T=[]
    for near in(None,1.1):
        R=[]
        for t in('pc','headset'):
            f=f'/tmp/cmp_{t}.png'; take(id_,f,620,440,20,tier=t,near=near); m=cv2.imread(f); n=json.load(open(f'{ROOT}things/{id_}/asset.json'))['tiers'][t]['triangles']; cv2.putText(m,f'{t}  {n:,}'+("  arm's length" if near else ''),(12,24),0,.6,(255,255,255),1,cv2.LINE_AA); R.append(m)
        T.append(np.hstack(R))
    f=out or f'{ROOT}cards/pics/compare-{id_}.jpg'; cv2.imwrite(f,np.vstack(T),[1,86]); print('look at',f); return f
if __name__=='__main__':
    os.makedirs(ROOT+'cards/pics',exist_ok=True); cmp_='--compare' in sys.argv; ids=[a for a in sys.argv[1:] if a[:2]!='--'] or [d.split('/')[-2] for d in sorted(glob.glob(ROOT+'things/*/asset.json')) if not os.path.exists(f"{ROOT}cards/pics/asset-{d.split('/')[-2]}.jpg")]
    for i in ids:
        try: take(i); cmp_ and compare(i)
        except Exception as e: print('NO PICTURE',i,type(e).__name__,e,flush=True)
