"""The forge. python3 forge/make.py <asset> <tier> [--shot out.png name] ..."""
import sys,os,math,time; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy; from importlib import import_module
from forge.shape import *; from forge import finish as FN
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); FN.MADE.clear(); OUT.clear(); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; return sc
def build(asset,t):
    tier(t); rnd.seed(1); A=import_module('forge.assets.'+asset.replace('-','_')); A.build(); return finish_up(FN.finish,asset)
def stage(sc,sky='rural_winter_roadside',turn=0,strength=1.,ground='mud'):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; T=w.node_tree; e=T.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(FN.SCAN+sky+'.hdr'); m=T.nodes.new('ShaderNodeMapping'); c=T.nodes.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value=(0,0,math.radians(turn)); T.links.new(c.outputs['Generated'],m.inputs[0]); T.links.new(m.outputs[0],e.inputs[0]); T.links.new(e.outputs[0],T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=strength
    if ground:
        g=FN.G('ground'); S=FN.SCAN; a=g.tex(S+'brown_mud_03_c.jpg',2.2); b=g.tex(S+'snow_02_c.jpg',2.4); k=g.ss(.46,.56,g.m_('ADD',g.noise(.55,9,.6),g.m_('MULTIPLY',g.m_('SUBTRACT',g.grey(g.tex(S+'brown_mud_03_h.jpg',2.2,True),.5),1),-.22))); r=g.lerp(g.lerp(.35,.9,g.grey(g.tex(S+'brown_mud_03_r.jpg',2.2,True),.75)),.75,k); g.done(g.mix(g.mix(a,FN.lin('#5d4f3c'),.25),b,k),r,0.,[(g.tex(S+'brown_mud_03_h.jpg',2.2,True),.05,.8),(g.tex(S+'snow_02_h.jpg',2.4,True),.02,.5),(k,.035,.7)],0)
        bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(g.m)
def camera(sc,pos,look,lens=50,f=5.6,focus=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=pos; o.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.dof.use_dof=True; c.dof.focus_distance=(Vector(focus or look)-Vector(pos)).length; c.dof.aperture_fstop=f; sc.camera=o
def shot(sc,out,w=1200,h=750,spp=64):
    sc.render.resolution_x,sc.render.resolution_y=w,h; sc.cycles.samples=spp; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.02; sc.cycles.max_bounces=7; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45; sc.render.image_settings.file_format='PNG'; sc.render.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('shot',out,round(time.time()-t),'s',flush=True)
VIEWS={'arch':((2.6,1.5,.95),(.70,.75,.62),62,6,None),'side':((4.6,.05,1.0),(0,0,.72),52,8,None),'front':((2.9,-4.3,1.55),(.05,-.12,.72),52,5.6,(.5,-1.2,.8)),'rear':((-2.9,3.9,1.75),(0,.15,.72),50,5.6,(-.4,1.4,.9)),'seat':((1.55,.95,1.75),(.12,-.12,.92),38,4,(.33,.05,.95)),'wheel':((1.85,-1.75,.62),(.70,-1.05,.45),60,4,None),'lamp':((1.15,-2.25,1.15),(.42,-1.25,.86),60,4,None)}
if __name__=='__main__':
    a=sys.argv[1:]; sc=fresh(); t=time.time(); R=build(a[0],a[1]); print('built',a[1],{k:len(o.data.loop_triangles) for k,o in R.items()},round(time.time()-t),'s',flush=True); stage(sc)
    q=int(a[3]) if len(a)>3 else 32; w=int(a[4]) if len(a)>4 else 900
    for v in a[2].split(','): camera(sc,*VIEWS[v]); shot(sc,f'/tmp/r_{a[1]}_{v}.png',w,int(w*.625),q)
