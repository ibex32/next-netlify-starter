import bpy,sys,pickle,numpy as np
from mathutils import Vector
def shot(out,items,views=(0,90,180),W=1500,H=1100,s=20,cx=0,cy=.05,span=1.12,smooth=True,sun=3.4):
    """items: (P,F,colour per vertex or one, rough, metal)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=s; sc.cycles.use_denoising=True; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.3
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    for P,F,c,r,m in items:
        me=bpy.data.meshes.new('m'); me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); me.update(); 
        c=np.asarray(c,float); c=np.tile(c,(len(P),1)) if c.ndim==1 else c; lin=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4); a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[lin,np.ones(len(P))].astype(np.float32).ravel()); a=me.attributes.new('rm','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.stack([np.broadcast_to(r,len(P)),np.broadcast_to(m,len(P)),np.zeros(len(P))],1).astype(np.float32).ravel())
        mt=bpy.data.materials.new('c'); mt.use_nodes=True; t=mt.node_tree; b=t.nodes['Principled BSDF']; v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='c'; t.links.new(v.outputs[0],b.inputs['Base Color']); at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='rm'; sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(at.outputs['Vector'],sp.inputs[0]); t.links.new(sp.outputs[0],b.inputs['Roughness']); t.links.new(sp.outputs[1],b.inputs['Metallic']); me.materials.append(mt)
        for k,d in enumerate(views): o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); o.rotation_euler=(0,-np.radians(d),0); o.location=((k-(len(views)-1)/2)*span,0,0)
    l=bpy.data.lights.new('s','SUN'); l.energy=sun; l.angle=.08; lo=bpy.data.objects.new('s',l); lo.rotation_euler=Vector((-.6,-.6,-.6)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=span*len(views)*max(1,(H/W)*0+1); co=bpy.data.objects.new('c',c); co.location=(cx,cy,6); sc.collection.objects.link(co); sc.camera=co; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    P_=[]
    for f in sys.argv[2].split(','): P_+=pickle.load(open('w/'+f+'.pkl','rb'))
    a=[float(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else [.05,1.12]; vs=[float(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else (0,90,180); names=sys.argv[5].split(',') if len(sys.argv)>5 else None
    shot(sys.argv[1],[(p['HP'],p['HF'],p['col'],p['r'],p['m']) for p in P_ if not names or p['name'] in names],vs,cy=a[0],span=a[1])
