"""python3 look.py out.png [names]: a quick clay photograph from the front, side and back"""
import bpy,sys,numpy as np
from mathutils import Vector
def clay(out,meshes,views=((0,1),(1,.35),(0,-1)),W=1500,H=1100,s=24,cy=.05,ext=2.0,smooth=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=s; sc.cycles.use_denoising=True; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.58,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for k,(vx,vz) in enumerate(views):
        a=np.arctan2(vx,vz)
        for P,F,c in meshes:
            R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]); q=P@R.T+[(k-(len(views)-1)/2)*1.12,0,0]; m=bpy.data.meshes.new('m'); m.from_pydata(q.tolist(),[],[list(map(int,f)) for f in F]); m.polygons.foreach_set('use_smooth',[smooth]*len(m.polygons)); m.update(); o=bpy.data.objects.new('m',m); sc.collection.objects.link(o); mt=bpy.data.materials.new('c'); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.85; m.materials.append(mt)
    l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.12; lo=bpy.data.objects.new('s',l); lo.rotation_euler=Vector((-.55,-.65,-.6)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=1.12*len(views); co=bpy.data.objects.new('c',c); co.location=(0,cy,6); sc.collection.objects.link(co); sc.camera=co; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    sys.path.insert(0,'.'); from common import *
    M=[]; hb=QUADS['body']; P,F,_=sub(V,hb); M.append((P,F,(.55,.36,.27)))
    for n,c in(('trousers',(.16,.17,.09)),('jacket',(.20,.21,.12))):
        if os.path.exists(OUT+n+'.npz') and (len(sys.argv)<3 or n in sys.argv[2:]): z=np.load(OUT+n+'.npz'); M.append((z['P'],z['F'],c))
    clay(sys.argv[1],M)
