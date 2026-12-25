"""python3 clay.py sherman : model only, plain light, two views"""
import sys,json; name=sys.argv[1]; src=open(f'/home/claude/trench/guns/{name}.py').read(); exec(compile(src.replace("if __name__=='__main__': finish","if 0: finish"),name,'exec'),globals())
import os
for o in OBJ: solidify(o)
col=dict(od=(.13,.12,.07),cast=(.13,.12,.07),steel=(.10,.06,.04),pad=(.05,.05,.05),rubber=(.03,.03,.03),black=(.005,.005,.005),canvas=(.2,.17,.1),net=(.08,.1,.05),pack=(.2,.18,.1),blanket=(.12,.09,.06),plank=(.25,.17,.09),strap=(.2,.18,.12),glass=(.3,.35,.4),gun=(.03,.03,.035),lamp=(.2,.02,.02),seat=(.16,.14,.08),dial=(.02,.02,.02),stone=(.25,.26,.28),milestone=(.3,.3,.3),iron=(.06,.045,.035),wood=(.18,.13,.08),ice=(.4,.5,.55),zinc=(.3,.31,.32),share=(.2,.2,.2),coach=(.02,.03,.06),hide=(.05,.03,.02),chrome=(.4,.4,.4),bone=(.6,.55,.45),linen=(.6,.58,.5),wool=(.15,.1,.08),card=(.16,.09,.05),photo=(.4,.35,.25),rush=(.35,.28,.14)); MM={}
for k,c in col.items(): m=bpy.data.materials.new(k); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.6; MM[k]=m
for o in OBJ:
    o.data.materials.clear(); o.data.materials.append(MM[o['mat']])
    for p in o.data.polygons: p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(o['ang'] if 'ang' in o else 35))
J=json.load(open(f'/tmp/{name}_parts.json')) if os.path.exists(f'/tmp/{name}_parts.json') else {}
def inst(part,Ts):
    for o in [o for o in OBJ if o['part']==part]:
        for T in Ts: q=bpy.data.objects.new('i',o.data); q.matrix_world=T; C.collection.objects.link(q)
        o.hide_render=True
if name=='yard':
    X=dict(pump=(-2.2,0),kmstone=(-.7,.6),plough=(.4,0),pram=(1.5,.7),case=(-.9,1.7),chair=(.3,2.0),churn=(1.7,2.0))
    for o in OBJ: x,z=X[o['part']]; o.matrix_world=Matrix.Translation((x,0,z))
inst('wheel',[Matrix.Translation((x,y,z))@Matrix.Rotation(0 if s>0 else math.pi,4,'Y')@Matrix.Rotation(z*3,4,'X') for x,y,z,s,*_ in J.get('wheels',[])])
def LT(l): d=Vector((0,math.sin(l[3]),math.cos(l[3]))); u=Vector((1,0,0)).cross(d)*-1; return Matrix.Translation(l[:3])@Matrix((( -1,0,0),(0,-u.y,d.y),(0,-u.z,d.z))).to_4x4() if False else Matrix.Translation(l[:3])@Matrix.Rotation(-l[3],4,'X')
inst('link',[LT(l) for l in J.get('links',[])])
sc=C.scene; g=bpy.data.meshes.new('g'); g.from_pydata([(-30,0,-30),(30,0,-30),(30,0,30),(-30,0,30)],[],[(3,2,1,0)]); go=bpy.data.objects.new('g',g); C.collection.objects.link(go); m=bpy.data.materials.new('snow'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.58,.62,1); g.materials.append(m)
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.68,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('s','SUN'); l.energy=3; l.angle=.03; lo=bpy.data.objects.new('s',l); lo.rotation_mode='QUATERNION'; lo.rotation_quaternion=Vector((.6,.8,.7)).to_track_quat('Z','Y'); C.collection.objects.link(lo)
cam=bpy.data.cameras.new('c'); cam.lens=42; co=bpy.data.objects.new('c',cam); C.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=1000; sc.render.resolution_y=620; sc.view_settings.view_transform='AgX'; co.rotation_mode='QUATERNION'; R0=float(sys.argv[2]) if len(sys.argv)>2 else 9
for i,(d,t) in enumerate((((.75,.32,.75),(0,1.15,.3)),((-.8,.42,-.65),(0,1.2,0)),((-.75,.12,.72),(0,1.0,.8)),((.2,.75,-.8),(0,1.4,-.4)))):
    t=Vector(t)*(R0/9) if R0<9 else Vector(t); d=Vector(d).normalized(); p=t+d*R0; co.location=p; z=d; x=Vector((0,1,0)).cross(z).normalized(); co.rotation_quaternion=Matrix((x,z.cross(x),z)).transposed().to_quaternion(); sc.render.filepath=f'/tmp/clay{i}.png'; bpy.ops.render.render(write_still=True)
os.system('montage /tmp/clay[0-3].png -tile 2x -geometry +4+4 /tmp/clay.jpg')
