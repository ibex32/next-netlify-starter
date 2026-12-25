"""Undergrowth for the wood floor: forge scans, clumped, dulled for winter and photographed onto one sheet (art/brush.webp, 4 x 2)."""
import bpy,sys,numpy as np,math
F='/home/claude/forge/things/'; sys.argv=['x','']; exec(open('/home/claude/trench/cx/trees.py').read().split("W,HH=512,1024")[0]); rng=np.random.default_rng(12)
def bring(aid,mats={}):
    import json; j=json.load(open(F+aid+'/asset.json')); before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=F+aid+'/pc.glb'); new=[o for o in bpy.data.objects if o not in before and o.type=='MESH']; pic=j.get('pictures',aid)
    k=(pic,TINT)
    if k not in mats:
        m=bpy.data.materials.new(pic); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(F+pic+'/m0_c.webp'); h=nt.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.blend_type='MULTIPLY'; h.inputs[0].default_value=1; h.inputs[7].default_value=(*TINT,1); bw=nt.nodes.new('ShaderNodeHueSaturation'); bw.inputs['Saturation'].default_value=SAT; bw.inputs['Hue'].default_value=HUE; nt.links.new(t.outputs['Color'],bw.inputs['Color']); nt.links.new(bw.outputs[0],h.inputs[6]); nt.links.new(h.outputs[2],b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.9; mats[k]=m
    for o in new: o.data.materials.clear(); o.data.materials.append(mats[k]); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    return new
def clump(ids,n,w,s0,s1,tilt=.25,dep=.3):
    for i in range(n):
        x=rng.uniform(-w,w)*rng.uniform(.3,1); s=rng.uniform(s0,s1)*(1-.35*abs(x)/w)
        for o in bring(ids[i%len(ids)]): o.rotation_mode='XYZ'; o.rotation_euler=(o.rotation_euler[0]+rng.normal(0,tilt),rng.normal(0,tilt),rng.uniform(0,6.28)); o.scale=(s,s,s); o.location=(x,rng.uniform(-dep,dep),0)
def shot(i,H,wd):
    sc=bpy.context.scene; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(H,wd); o=bpy.data.objects.new('c',c); o.location=(0,-20,H/2-.01); o.rotation_euler=(np.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=512; sc.render.resolution_y=512; sc.render.filepath=f'/tmp/br{i}.png'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; bpy.ops.render.render(write_still=True); print('done',i,flush=True)
TINT=(1,1,1); SAT=1; HUE=.5
def go(i,f,t=(1,1,1),s=1,h=.5):
    global TINT,SAT,HUE; reset(); bring.__defaults__[0].clear(); TINT,SAT,HUE=t,s,h; f()
G='grass-dry-'
def twigs(n,H,w,col,snow=.3):          # a leafless bush: many thin stems from one root, forked
    wood,sn=Bag(),Bag()
    def grow(p,d,L,r,k):
        P=[p]
        for i in range(4): d=d+rng.normal(0,.13,3)+np.array([0,0,.05]); d/=np.linalg.norm(d); P.append(P[-1]+d*L/4)
        P=np.array(P); wood.add(*tube(P,np.linspace(r,r*.6,5),4))
        if rng.random()<snow and k: c=P+np.array([0,0,r*1.2]); q=np.cross(d,[0,0,1.]); q/=np.linalg.norm(q)+1e-6; V=np.concatenate([c-q*r*1.3,c+q*r*1.3,c+np.array([0,0,r*2])]); sn.add(V,[f for i in range(4) for f in([i,i+1,10+i],[i+1,10+i+1,10+i],[5+i,10+i,6+i],[6+i,10+i,11+i])])
        if k<3:
            for j in range(int(rng.integers(2,4))): q=d+rng.normal(0,.42,3); q/=np.linalg.norm(q); grow(P[int(rng.integers(2,5))],q,L*rng.uniform(.5,.75),r*.62,k+1)
    for i in range(n): x=rng.uniform(-w,w); d=np.array([x*1.1+rng.normal(0,.18),rng.normal(0,.25),1.]); d/=np.linalg.norm(d); grow(np.array([x*.45,rng.uniform(-.1,.1),0]),d,H*rng.uniform(.4,.62),.0085,0)
    wood.out('w',mat('tw',col)); sn.out('s',mat('snow2',(.80,.85,.92)))
def bracken(n,L0,w,col):               # last summer's fronds, dead and broken over
    b=Bag()
    for i in range(n):
        x=rng.uniform(-w,w); a=rng.uniform(0,6.28); d=np.array([np.cos(a),np.sin(a)*.8,0]); L=L0*rng.uniform(.7,1.15); br=rng.uniform(.35,.8); T=np.linspace(0,1,26); P=[]
        for t in T: u=min(t,br); P.append(np.array([x*.6,0,0])+d*L*(.42*u*u+.95*max(0,t-br))+np.array([0,0,L*(.95*u-.28*u*u)-max(0,t-br)*L*rng.uniform(.45,.6)]))
        P=np.array(P); P[:,2]=np.maximum(P[:,2],.02); b.add(*tube(P,np.linspace(.006,.002,26),4))
        for k in range(6,26):
            t=(k-6)/19; pl=L*.24*(1-t)**.8*rng.uniform(.7,1.1)+.01; q=np.cross(d,[0,0,1.])
            for s in(-1,1):
                e=P[k]+(q*s+d*.35)*pl+np.array([0,0,-pl*rng.uniform(.3,1.0)]); 
                for m in range(7): f=m/7; c=P[k]+(e-P[k])*f; wd=pl*.17*(1-f)+.004; g=d*wd*1.5+rng.normal(0,.006,3); c2=P[k]+(e-P[k])*(f+.12); b.add(np.array([c,c2,(c+c2)/2+g,(c+c2)/2-g]),[[0,1,2],[1,0,3]])
    b.out('b',mat('br',col))
go(0,lambda:(twigs(9,1.0,.34,(.085,.062,.05)),shot(0,1,1)))
go(1,lambda:(twigs(6,1.05,.22,(.11,.085,.06),.45),shot(1,1,1)))
go(2,lambda:(clump([G+'c',G+'e'],8,.24,1.0,1.7),shot(2,.7,.7)),(1.25,.98,.70),.38,.485)
go(3,lambda:(clump([G+'a',G+'b',G+'d'],14,.36,1.5,2.5),shot(3,.75,.75)),(1.15,.92,.68),.36,.485)
go(4,lambda:(bracken(9,.95,.3,(.16,.080,.036)),shot(4,1,1)))
go(5,lambda:(bracken(7,.75,.36,(.12,.066,.034)),shot(5,1,1)))
go(6,lambda:(clump(['branch-dry-a','branch-dry-b','branch-dry-c'],5,.4,.8,1.15,.25),shot(6,1.3,1.3)),(.7,.62,.55),.6)
go(7,lambda:(rng.random(5),bare(2.3,5,.4),shot(7,1.9,1.9)))
