import sys; from models import *; import mats; from mats import *
for g in sys.argv[1:] or list(GUNS):
    reset(); OBJ.clear(); TEXT.clear(); M.clear(); CH.clear(); sc=C.scene; sc['gun']=g; info=GUNS[g]()
    for o in OBJ+TEXT:
        solidify(o) if 'bev' in o else None; o.data.materials.clear(); o.data.materials.append(mat(o['mat'])); 
        if o['part']=='fresh' if 'part' in o else False: o.hide_render=True
        for p in o.data.polygons: p.use_smooth=True
        if 'ang' in o: o.data.set_sharp_from_angle(angle=math.radians(38))
    sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=False; sc.render.threads_mode='AUTO'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.60,.68,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    for e,loc,sz in((9,(1.2,1.6,-.6),.8),(4,(-1.5,.9,.6),.8),(5,(.6,.5,1.6),.5)): l=bpy.data.lights.new('l','AREA'); l.energy=e*4; l.size=sz; ob=bpy.data.objects.new('l',l); ob.location=loc; ob.rotation_euler=(Vector(loc)-Vector((0,0,-.3))).to_track_quat('Z','Y').to_euler(); C.collection.objects.link(ob)
    zs=[v.co.z for o in OBJ if o['part']=='body' for v in o.data.vertices]; zc=(min(zs)+max(zs))/2; L=max(zs)-min(zs); cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); C.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=1400; sc.render.resolution_y=420 if g!='colt' else 700; sc.view_settings.view_transform='AgX'
    for tag,side in(('r',1),('l',-1)):
        cam.ortho_scale=L*1.06; d=Vector((side,.28,.0)); p=Vector((0,-.0 if g!='colt' else 0,zc)); co.location=p+d*2; co.rotation_mode='QUATERNION'; z=d.normalized(); x=Vector((0,1,0)).cross(z).normalized(); co.rotation_quaternion=Matrix((x,z.cross(x),z)).transposed().to_quaternion(); sc.render.filepath=f'/home/claude/trench/guns/{g}_{tag}.png'; bpy.ops.render.render(write_still=True)
