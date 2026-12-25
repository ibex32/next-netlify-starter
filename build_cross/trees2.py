"""Spruces, properly modelled then photographed: crown sprites (with alpha) for the forest, plus a dead snag, a bare beech and a young fir."""
import bpy,numpy as np,sys
from mathutils import Vector
rng=np.random.default_rng(7)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=False; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.92,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
    s=bpy.data.lights.new('s','SUN'); s.energy=1.6; s.angle=.6; o=bpy.data.objects.new('s',s); o.rotation_euler=(.5,.3,0); sc.collection.objects.link(o); return sc
def mat(n,c,r=.95):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; 
    nt=m.node_tree; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*[k*.55 for k in c],1); mx.inputs[7].default_value=(*[min(1,k*1.35) for k in c],1); nt.links.new(no.outputs['Fac'],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs['Base Color']); return m
def mesh(n,V,F,m):
    me=bpy.data.meshes.new(n); V=np.asarray(V,float); F=np.asarray(F,int); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.polygons.foreach_set('loop_total',np.full(len(F),3)); me.update(); me.materials.append(m); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); return o
def tube(P,R,n=7):
    V=[];F=[]
    for i,(p,r) in enumerate(zip(P,R)):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t=t/np.linalg.norm(t); a=np.cross(t,[.3,.1,1.] if abs(t[2])<.9 else [1,0,0.]); a/=np.linalg.norm(a); b=np.cross(t,a)
        for k in range(n): q=2*np.pi*k/n; V.append(p+r*(np.cos(q)*a+np.sin(q)*b))
    for i in range(len(P)-1):
        for k in range(n): a,b,c,d=i*n+k,i*n+(k+1)%n,(i+1)*n+k,(i+1)*n+(k+1)%n; F+=[[a,b,d],[a,d,c]]
    return V,F
class Bag:
    def __init__(s): s.V=[];s.F=[];s.n=0
    def add(s,V,F): s.V.append(np.asarray(V,float)); s.F.append(np.asarray(F,int)+s.n); s.n+=len(V)
    def out(s,n,m): return mesh(n,np.concatenate(s.V),np.concatenate(s.F),m) if s.V else None
def spruce(H,z0,Rmax,dens=1.,snow=.42,lean=0,lop=0,gap=0,top=None,needles=True,off=0.):
    wood,need,sn=Bag(),Bag(),Bag(); wood.add(*tube([np.array([lean*(t**2),0,H*t]) for t in np.linspace(0,1,12)],[.015+.145*(1-t)*(H/15) for t in np.linspace(0,1,12)],9)); z=z0
    while z<(top or H-.15):
        u=(z-z0)/(H-z0); R=Rmax*((1-u)**.8)*(1 if u>.12 else .55+u*3.7)+.08; nb=int(rng.integers(5,8)*dens+.5)
        for b in range(max(3,nb)):
            a=rng.uniform(0,2*np.pi); L=R*rng.uniform(.72,1.12)*(1-lop*max(0,-np.cos(a)));
            if gap and rng.random()<gap: continue
            if L<.1: continue
            d=np.array([np.cos(a),np.sin(a),0]); T=np.linspace(0,1,9); droop=.62*L*(1-u*.75); P=np.array([[lean*(z/H)**2,0,z]+d*L*t+np.array([0,0,.10*L*t-droop*t*t+.20*L*max(0,t-.6)**2*2]) for t in T]); wood.add(*tube(P,.016*(1-T*.8)+.003,4))
            side=np.cross(d,[0,0,1.]); 
            for t in (np.linspace(.12,1,int(10+13*L)) if needles else []):
                p=P[0]+0; i=min(7,int(t*8)); f=t*8-i; p=P[i]*(1-f)+P[i+1]*f; tl=(.10+.42*(1-t)**.8*min(1,t*4))*min(1.2,L)*rng.uniform(.6,1.1)
                for s in(-1,1):
                    q=side*s*.82+d*.55; q=q/np.linalg.norm(q); e=p+q*tl+np.array([0,0,-.95*tl*tl-.22*tl]); n=max(5,int(tl*46))
                    k=np.linspace(0,1,n)[:,None]; c=p+(e-p)*k; w=np.cross(q,[0,0,1.]); 
                    for sg in(-1,1):
                        nl=rng.uniform(.035,.062,(n,1)); dr=w*sg*.8+q*.5+rng.normal(0,.28,(n,3)); dr[:,2]-=.25; tip=c+dr*nl; o=q*.0065; V=np.concatenate([c-o,c+o,tip]); F=np.stack([np.arange(n),np.arange(n)+n,np.arange(n)+2*n],1); need.add(V,F)
                    if rng.random()<snow*(1-.35*t):
                        m=5; k=np.linspace(0,1,m); wd=(.020+.055*np.sin(np.pi*np.clip(k*.92+.06,0,1)))*rng.uniform(.6,1.25); c=p+(e-p)*k[:,None]+np.array([0,0,.018]); V=np.concatenate([c-w*wd[:,None],c+w*wd[:,None],c+np.array([0,0,.024])]); F=[]
                        for i in range(m-1): F+=[[i,i+1,2*m+i],[i+1,2*m+i+1,2*m+i],[m+i,2*m+i,m+i+1],[m+i+1,2*m+i,2*m+i+1]]
                        sn.add(V,F)
        z+=rng.uniform(.20,.36)/dens
    for k in range(int(z0*4.5)):   # dead sticks low on the trunk
        zz=rng.uniform(z0*.25,z0); a=rng.uniform(0,6.28); d=np.array([np.cos(a),np.sin(a),rng.uniform(-.25,.1)]); L=rng.uniform(.25,1.3); P=np.array([[0,0,zz]+d*L*t+rng.normal(0,.03,3)*t for t in np.linspace(0,1,4)]); wood.add(*tube(P,[.012,.009,.006,.003],4))
    wood.out('w',mat('bark',(.115,.088,.066))); needles and need.out('n',mat('needle',(.030,.048,.030))); s=sn.out('s',mat('snow',(.80,.85,.92)))
def bare(H,depth=5,snow=.5,broken=False):
    wood,sn=Bag(),Bag()
    def grow(p,d,L,r,k):
        n=5; P=[p]; 
        for i in range(n): d=d+rng.normal(0,.10,3); d[2]+=.07; d/=np.linalg.norm(d); P.append(P[-1]+d*L/n)
        P=np.array(P); wood.add(*tube(P,np.linspace(r,r*.62,n+1),8 if k<2 else 4))
        if k>0 and rng.random()<snow and abs(d[2])<.75:
            w=np.cross(d,[0,0,1.]); w/=np.linalg.norm(w)+1e-6; c=P+np.array([0,0,r*.9]); V=np.concatenate([c-w*r*.9,c+w*r*.9,c+np.array([0,0,r*1.1+.012])]); m=n+1; F=[]
            for i in range(m-1): F+=[[i,i+1,2*m+i],[i+1,2*m+i+1,2*m+i],[m+i,2*m+i,m+i+1],[m+i+1,2*m+i,2*m+i+1]]
            sn.add(V,F)
        if k>=depth: return
        for c in range(rng.integers(2,4) if k else 1): 
            q=d+rng.normal(0,.36,3)*(1 if k else .25); q/=np.linalg.norm(q); grow(P[-1],q,L*rng.uniform(.62,.82) if k else L*.45,r*.62,k+1)
        if k<5:
            for c in range(2): i=rng.integers(2,n); q=d+rng.normal(0,.8,3); q/=np.linalg.norm(q); grow(P[i],q,L*rng.uniform(.4,.6),r*.4,k+2)
    grow(np.array([0,0,0.]),np.array([0,0,1.]),H*.33,.125*H/11,0); wood.out('w',mat('bark2',(.10,.085,.072))); sn.out('s',mat('snow2',(.80,.85,.92)))
def snag(H):
    wood,sn=Bag(),Bag(); P=np.array([[.12*t*t,0,H*t] for t in np.linspace(0,1,9)]); wood.add(*tube(P,np.linspace(.21,.12,9),9))
    for k in range(9): a=rng.uniform(0,6.28); d=np.array([np.cos(a)*.16,np.sin(a)*.16,rng.uniform(.5,1.3)]); wood.add(*tube(np.array([P[-1]-[0,0,.1]+d*[.5,.5,0],P[-1]+d]),[.06,.004],4))
    for k in range(16): zz=rng.uniform(1.5,H); a=rng.uniform(0,6.28); d=np.array([np.cos(a),np.sin(a),rng.uniform(-.3,.35)]); L=rng.uniform(.2,1.2); wood.add(*tube(np.array([[0,0,zz]+d*L*t for t in(0,.5,1)]),[.035,.02,.004],5))
    wood.out('w',mat('burn',(.095,.078,.062)))
W,HH=512,1024
def shoot(name,H,wd):
    sc=bpy.context.scene; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=H; o=bpy.data.objects.new('c',c); o.location=(0,-60,H/2); o.rotation_euler=(np.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=int(HH*wd/H); sc.render.resolution_y=HH; sc.render.filepath=f'/home/claude/trench/cx/t_{name}.png'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; bpy.ops.render.render(write_still=True); print('done',name,flush=True)
def move(x,z=0):
    for o in list(bpy.context.scene.objects):
        if o.type=='MESH' and not o.get('mv'): o.location.x+=x; o.location.z+=z; o['mv']=1
J={'h':lambda:(spruce(16,6.0,2.9,1.6,.42,.35,lop=.72),shoot('h',16,8)),'i':lambda:(spruce(16,6,2.0,1.5,.45,.45),move(.1),spruce(13.4,8.2,1.5,1.5,.45,-1.5),move(.1),shoot('i',16,8)),'j':lambda:(spruce(16,4.2,2.1,1.0,.22,.2,gap=.42),shoot('j',16,8)),'k':lambda:(spruce(12,1.6,1.7,1.7,.95,2.6),move(-1.0),shoot('k',16,8)),'l':lambda:(spruce(15.6,2.0,3.3,1.45,.5),shoot('l',16,8)),'m':lambda:(spruce(15,3.0,1.7,1.5,0,-.3,needles=False,gap=.2),shoot('m',16,8)),'n':lambda:(rng.random(50),bare(14.5,7,.6),shoot('n',13,6.5)),'o':lambda:(spruce(16,4.6,2.5,1.5,.45,.1,top=10.6),shoot('o',16,8)),'p':lambda:(spruce(7.6,.15,1.9,1.8,.75,.7,lop=.5),move(-.3),shoot('p',8,4))}
rng=np.random.default_rng(sum(map(ord,sys.argv[1]))*31)
for k in sys.argv[1]: reset(); J[k]()
