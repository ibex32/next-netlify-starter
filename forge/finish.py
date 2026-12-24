"""Finishes: matter plus what has happened to it. Every one is built from a scan, then wear on the edges, grime in the corners, dust on top and mud from below.
Each finish leaves its colour, roughness and metal on named nodes, so the same finish can be photographed or baked."""
import bpy,os
SCAN=os.environ.get('KIT_SCANS','/home/claude/dl/scan/'); KIT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5))+(1,)
class G:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.geo=s.N('ShaderNodeNewGeometry'); s.P=s.geo.outputs['Position']; s.Z=s.sep(s.P)[2]; s.up=s.sep(s.geo.outputs['Normal'])[2]
    def N(s,ty,**k):
        n=s.t.nodes.new(ty)
        for a,b in k.items(): setattr(n,a,b)
        return n
    def L(s,a,b): s.t.links.new(a,b) if hasattr(a,'node') else setattr(b,'default_value',a)
    def sep(s,v): n=s.N('ShaderNodeSeparateXYZ'); s.L(v,n.inputs[0]); return n.outputs
    def m_(s,op,a,b=0,c=0,clamp=False):
        n=s.N('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)): s.L(v,n.inputs[i])
        return n.outputs[0]
    def ss(s,a,b,x): n=s.N('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.L(x,n.inputs[0]); n.inputs[1].default_value,n.inputs[2].default_value=(a,b) if a<b else (b,a); n.inputs[3].default_value,n.inputs[4].default_value=(0,1) if a<b else (1,0); return n.outputs[0]
    def mix(s,a,b,f,mode='MIX'):
        n=s.N('ShaderNodeMix',data_type='RGBA',blend_type=mode,clamp_factor=True); s.L(f,n.inputs[0]); s.L(a,n.inputs[6]); s.L(b,n.inputs[7]); return n.outputs[2]
    def lerp(s,a,b,f): return s.m_('ADD',s.m_('MULTIPLY',a,s.m_('SUBTRACT',1,f)),s.m_('MULTIPLY',b,f))
    def noise(s,k,det=5,ro=.55,st=None,dist=0): 
        v=s.P
        if st: q=s.N('ShaderNodeVectorMath',operation='MULTIPLY'); s.L(s.P,q.inputs[0]); q.inputs[1].default_value=st; v=q.outputs[0]
        n=s.N('ShaderNodeTexNoise'); s.L(v,n.inputs['Vector']); n.inputs['Scale'].default_value=k; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; n.inputs['Distortion'].default_value=dist; return n.outputs[0]
    def tex(s,f,size,data=False,uv=False):
        n=s.N('ShaderNodeTexImage',projection='FLAT' if uv else 'BOX'); n.projection_blend=.22; n.image=bpy.data.images.load(f,check_existing=True)
        if data: n.image.colorspace_settings.name='Non-Color'
        mp=s.N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size[0],1/size[1],1/size[0]) if isinstance(size,tuple) else (1/size,)*3; s.L(s.N('ShaderNodeUVMap',uv_map='UVMap').outputs[0] if uv else s.P,mp.inputs[0]); s.L(mp.outputs[0],n.inputs[0]); return n.outputs[0]
    def grey(s,c,mean=.5): n=s.N('ShaderNodeRGBToBW'); s.L(c,n.inputs[0]); return s.m_('DIVIDE',n.outputs[0],mean)
    def bevel(s,r): n=s.N('ShaderNodeBevel',samples=6); n.inputs[0].default_value=r; return n.outputs[0]
    def edge(s,r,lo=.015,hi=.10):   # how close to a hard edge
        d=s.N('ShaderNodeVectorMath',operation='DOT_PRODUCT'); s.L(s.bevel(r),d.inputs[0]); s.L(s.geo.outputs['Normal'],d.inputs[1]); return s.ss(lo,hi,s.m_('SUBTRACT',1,d.outputs['Value']))
    def hollow(s,d): n=s.N('ShaderNodeAmbientOcclusion',samples=8); n.inputs['Distance'].default_value=d; return s.m_('SUBTRACT',1,n.outputs['AO'])
    def tint(s,h,var): c=s.N('ShaderNodeVectorMath',operation='SCALE'); c.inputs[0].default_value=lin(h)[:3]; s.L(var,c.inputs['Scale']); return c.outputs[0]
    def done(s,c,r,mt,bumps,rnd=.0025,sheen=0,**k):
        b=s.N('ShaderNodeBsdfPrincipled'); base=s.bevel(rnd) if rnd else None
        for h,dist,st in bumps:
            q=s.N('ShaderNodeBump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=dist; s.L(h,q.inputs['Height']); base is not None and s.L(base,q.inputs['Normal']); base=q.outputs[0]
        for nm,v,i in(('OUT_c',c,'Base Color'),): q=s.N('ShaderNodeMix',data_type='RGBA'); q.name=nm; q.inputs[0].default_value=0; s.L(v,q.inputs[6]); s.L(q.outputs[2],b.inputs[i])
        for nm,v,i in(('OUT_r',r,'Roughness'),('OUT_m',mt,'Metallic')): q=s.N('ShaderNodeMath',operation='ADD',use_clamp=True); q.name=nm; s.L(v,q.inputs[0]); q.inputs[1].default_value=0; s.L(q.outputs[0],b.inputs[i])
        if base is not None: s.L(base,b.inputs['Normal'])
        if sheen: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.5
        for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
        o=s.N('ShaderNodeOutputMaterial'); o.name='SURF'; s.L(b.outputs[0],o.inputs[0]); b.name='BSDF'; return s.m
    def weather(s,c,r,mt,dirt=.75,dust=.6,mud=1.,top=1.02,spun=False):
        """grime in corners, dust on flats, mud thrown up from the ground"""
        W=WEAR; h=s.hollow(.05); g=s.m_('MULTIPLY',s.ss(.25,.85,s.m_('ADD',h,s.m_('MULTIPLY',s.m_('SUBTRACT',s.noise(14),.5),.6))),dirt*W['dirt']); c=s.mix(c,lin('#231e16'),g); r=s.lerp(r,.93,g); mt=s.m_('MULTIPLY',mt,s.m_('SUBTRACT',1,g))
        d=s.m_('MULTIPLY',s.m_('MULTIPLY',s.ss(.35,.98,s.up),s.ss(.30,.75,s.noise(5.5,7))),dust*W['dust']); c=s.mix(c,lin('#8d8269'),s.m_('MULTIPLY',d,.62)); r=s.lerp(r,.95,d); fl=s.m_('MULTIPLY',s.ss(.35,.70,s.noise(3.1,8,.6)),.26*W['dust']); c=s.mix(c,lin('#7d735b'),fl); r=s.lerp(r,.9,fl)
        f=s.m_('ADD',s.m_('MULTIPLY',.50 if spun else s.ss(top,.18,s.Z),.72),s.m_('MULTIPLY',s.m_('SUBTRACT',s.noise(4.2,8,.62),.5),1.25)); sp=s.m_('ADD',f,s.m_('MULTIPLY',s.m_('SUBTRACT',s.noise(70,3,.6),.5),.9)); md=s.m_('MULTIPLY',s.m_('MAXIMUM',s.ss(.44,.54,f),s.m_('MULTIPLY',s.ss(.60,.66,sp),.85)),mud*W['mud'],clamp=True)
        k=s.tex(SCAN+'brown_mud_03_c.jpg',1.3); c=s.mix(c,s.mix(k,lin('#6b5a43'),.35),md); r=s.lerp(r,s.lerp(.62,.95,s.noise(9)),md); mt=s.m_('MULTIPLY',mt,s.m_('SUBTRACT',1,md)); return c,r,mt,(s.m_('MULTIPLY',md,s.m_('ADD',.5,s.noise(60,4))),.0022,.8)
WEAR=dict(dirt=1.,dust=1.,mud=1.2,chips=1.15)
def painted_steel(colour='#4b4830',gloss=.50,name='painted',spun=False,stencil=None):
    g=G(name); T='green_metal_rust'; v=g.grey(g.tex(SCAN+T+'_c.jpg',1.1),.085); v=g.lerp(1,v,.75); v=g.m_('MULTIPLY',v,g.lerp(.80,1.22,g.noise(2.3,8,.62))); fade=g.m_('MULTIPLY',g.ss(.34,.68,g.noise(1.9,8,.6)),g.lerp(.30,.68,g.ss(.1,.95,g.up))); c=g.mix(g.tint(colour,v),g.tint('#7d7757' if spun or stencil or name=='olive' else colour,g.lerp(.85,1.1,g.noise(30))),fade)
    if stencil:   # white numbers, sprayed through a card on both sides
        f,cy,cz,w,h=stencil; nx=g.sep(g.geo.outputs['Normal'])[0]; px,py,pz=g.sep(g.P); q=g.N('ShaderNodeCombineXYZ'); g.L(g.m_('ADD',.5,g.m_('MULTIPLY',g.m_('SIGN',px),g.m_('DIVIDE',g.m_('SUBTRACT',py,cy),w))),q.inputs[0]); g.L(g.m_('ADD',.5,g.m_('DIVIDE',g.m_('SUBTRACT',pz,cz),h)),q.inputs[1]); im=g.N('ShaderNodeTexImage',extension='CLIP'); im.image=bpy.data.images.load(f,check_existing=True); g.L(q.outputs[0],im.inputs[0]); k=g.m_('MULTIPLY',g.m_('MULTIPLY',im.outputs[1],g.ss(.6,.8,g.m_('ABSOLUTE',nx))),g.ss(.72,.52,g.noise(38,7,.66))); c=g.mix(c,lin('#b9b49f'),g.m_('MULTIPLY',k,.86))
    run=g.m_('MULTIPLY',g.ss(.54,.74,g.noise(1,6,.62,(42,42,2.0))),.42); c=g.mix(c,lin('#2a2417'),run)
    r=g.m_('ADD',gloss-.12,g.m_('MULTIPLY',g.grey(g.tex(SCAN+T+'_r.jpg',1.1,True),.45),.16)); r=g.lerp(r,.78,fade); mt=0.
    hair=g.m_('MULTIPLY',g.tex(KIT+'forge/art/scratches.png',.95,True),g.ss(.42,.60,g.noise(2.9,4))); c=g.mix(c,lin('#8a8468'),g.m_('MULTIPLY',hair,.60*WEAR['chips']))
    e=g.edge(.0075,.010,.085); nz=g.noise(24,9,.70); zone=g.m_('MULTIPLY',g.m_('SUBTRACT',g.noise(2.7,3),.5),.30); q=g.m_('ADD',g.m_('ADD',g.m_('MULTIPLY',e,.34),g.m_('MULTIPLY',nz,.74)),zone); chip=g.m_('MULTIPLY',g.m_('MAXIMUM',g.ss(.62,.66,q),g.ss(.70,.715,g.m_('ADD',nz,zone))),WEAR['chips'],clamp=True); wide=g.ss(.555,.62,q)
    c=g.mix(c,lin('#33241a'),g.m_('MULTIPLY',wide,.72*WEAR['chips'])); ru=g.ss(.40,.56,g.noise(33,5)); st=g.mix(lin('#85827b'),g.tex(SCAN+'rust_coarse_01_c.jpg',.5),ru); c=g.mix(c,st,chip); r=g.lerp(r,.44,chip); mt=g.m_('MULTIPLY',chip,g.m_('SUBTRACT',1,ru))
    c,r,mt,mb=g.weather(c,r,mt,spun=spun); return g.done(c,r,mt,[(g.noise(3.1,3),.006,.40),(g.tex(SCAN+T+'_h.jpg',1.1,True),.0008,.6),(g.m_('SUBTRACT',1,chip),.0005,.8),mb])
def canvas(colour='#7c7452',name='canvas'):
    g=G(name); F=SCAN+'Fabric030/Fabric030_4K-JPG_'; v=g.lerp(.62,1.18,g.m_('MULTIPLY',g.grey(g.tex(F+'Color.jpg',.34),.45),.6)); c=g.tint(colour,v); c=g.mix(c,lin('#4a4029'),g.m_('MULTIPLY',g.ss(.52,.70,g.noise(3.6,6)),.45)); c=g.mix(c,lin('#a59c7c'),g.m_('MULTIPLY',g.edge(.012,.02,.2),g.m_('MULTIPLY',g.noise(20),.75)))
    c,r,mt,mb=g.weather(c,.93,0.,.7,.45,.35,.7); return g.done(c,r,mt,[(g.noise(7,4,.6,None,.6),.012,.5),(g.noise(24,3),.003,.4),(g.tex(F+'Displacement.jpg',.34,True),.0011,.9)],.006,.35)
def rubber(name='rubber'):
    g=G(name); F=SCAN+'Rubber004/Rubber004_4K-JPG_'; v=g.lerp(.7,1.3,g.noise(9)); c=g.tint('#211f1d',v); r=g.lerp(.74,.9,g.noise(16)); c=g.mix(c,lin('#5d564a'),g.m_('MULTIPLY',g.ss(.38,.70,g.noise(5,7)),.42)); c=g.mix(c,lin('#57534b'),g.m_('MULTIPLY',g.edge(.004,.03,.2),.35))
    h=g.ss(.30,.72,g.m_('ADD',g.hollow(.022),g.m_('MULTIPLY',g.m_('SUBTRACT',g.noise(11,6),.5),.5))); mc=g.mix(g.tex(SCAN+'brown_mud_03_c.jpg',1.0),lin('#75664e'),.4); h=g.m_('MULTIPLY',h,WEAR['mud']); c=g.mix(c,mc,h); r=g.lerp(r,.95,h); c,r,mt,mb=g.weather(c,r,0.,.4,.5,.9,spun=True)
    return g.done(c,r,mt,[(g.tex(F+'Displacement.jpg',.4,True),.0005,.6),(h,.003,.6),mb],.002)
def bare_steel(name='steel',dark=False):
    g=G(name); F=SCAN+'Metal009/Metal009_4K-JPG_'; v=g.grey(g.tex(F+'Color.jpg',.5),.62); c=g.tint('#5a5854' if dark else '#a19f99',v); ru=g.ss(.50,.66,g.m_('ADD',g.noise(12,7),g.m_('MULTIPLY',g.hollow(.03),.22))); ru=g.m_('MULTIPLY',ru,.85); c=g.mix(c,g.tex(SCAN+'rust_coarse_01_c.jpg',.6),ru); r=g.lerp(g.m_('ADD',.30,g.m_('MULTIPLY',g.noise(22),.2)),.86,ru); mt=g.m_('SUBTRACT',1,ru)
    c,r,mt,mb=g.weather(c,r,mt,.7,.4,.8,.7); return g.done(c,r,mt,[(ru,.0006,.6),(g.noise(120,3),.0003,.4),mb],.0015)
def rusted(name='rusted'):
    g=G(name); c=g.mix(g.tex(SCAN+'rust_coarse_01_c.jpg',.7),lin('#2a211b'),g.lerp(.45,.85,g.noise(8))); c,r,mt,mb=g.weather(c,.88,0.,.8,.4,1.,.8); return g.done(c,r,mt,[(g.tex(SCAN+'rust_coarse_01_h.jpg',.7,True),.0016,.8),mb],.002)
def wood(name='wood'):
    g=G(name); c=g.tex(KIT+'materials/timber-worn_c.webp',(1.6,1.2)); c=g.mix(c,lin('#5a4225'),.45); c,r,mt,mb=g.weather(c,.55,0.,.9,.3,.4,.7); return g.done(c,r,mt,[(g.noise(1,4,.6,(60,60,6)),.0006,.6)],.003)
def rope(name='rope'):
    g=G(name); c=g.tex(KIT+'materials/rope-hemp_c.webp',(1,1),uv=True); c,r,mt,mb=g.weather(c,.95,0.,.5,.4,.5,.8); return g.done(c,r,mt,[(g.tex(KIT+'materials/rope-hemp_orm.webp',(1,1),True,True),.004,.9)],0)
def glass(name='glass',dirty=.5):
    g=G(name); d=g.m_('MULTIPLY',g.m_('ADD',g.ss(.42,.80,g.noise(3.2,8,.62)),g.m_('MULTIPLY',g.ss(.64,.70,g.noise(85,2)),.8)),dirty*WEAR['dust'],clamp=True); px,py,pz=g.sep(g.P); w=g.N('ShaderNodeVectorMath',operation='LENGTH'); q=g.N('ShaderNodeCombineXYZ'); g.L(g.m_('SUBTRACT',g.m_('ABSOLUTE',px),.33),q.inputs[0]); g.L(g.m_('SUBTRACT',pz,1.50),q.inputs[1]); g.L(q.outputs[0],w.inputs[0]); fan=g.m_('MULTIPLY',g.ss(.345,.33,w.outputs['Value']),g.ss(.06,.075,w.outputs['Value'])); d=g.m_('MULTIPLY',d,g.lerp(1,.10,fan)); g.done(g.mix((.92,.95,.93,1),lin('#8d8269'),d),g.lerp(.015,.8,d),0.,[],0,IOR=1.5); g.L(g.m_('SUBTRACT',1,d),g.t.nodes['BSDF'].inputs['Transmission Weight']); return g.m
def mirror(name='mirror'): g=G(name); return g.done((.86,.86,.84,1),g.lerp(.05,.22,g.noise(12)),1.,[],0)
def dial(name='dial'): g=G(name); return g.done(g.tex(KIT+'forge/art/dials.png',(1,1),uv=True),.35,0.,[],0)
def pictured(name,c,n=None,orm=None,flip=False):   # a part that came with its own pictures
    g=G(name); s=(1,1); C=g.tex(c,s,uv=True); b=g.done(C,.6,0.,[],0); 
    for nd in g.t.nodes:
        if nd.type=='MAPPING' and flip: nd.inputs['Scale'].default_value=(1,-1,1); nd.inputs['Location'].default_value=(0,1,0)
    if orm: o=g.N('ShaderNodeSeparateColor'); g.L(g.tex(orm,s,True,True),o.inputs[0]); g.L(o.outputs[1],g.t.nodes['OUT_r'].inputs[0]); g.L(o.outputs[2],g.t.nodes['OUT_m'].inputs[0])
    if n: q=g.N('ShaderNodeNormalMap',uv_map='UVMap'); g.L(g.tex(n,s,True,True),q.inputs['Color']); g.L(q.outputs[0],g.t.nodes['BSDF'].inputs['Normal'])
    if flip:
        for nd in g.t.nodes:
            if nd.type=='MAPPING': nd.inputs['Scale'].default_value=(1,-1,1); nd.inputs['Location'].default_value=(0,1,0)
    return b
MADE={}
RECIPE={'olive':lambda:painted_steel('#4b4830',.52,'olive'),'olive-wheel':lambda:painted_steel('#4b4830',.55,'olive-wheel',True),'olive-marked':lambda:painted_steel('#4b4830',.52,'olive-marked',stencil=(KIT+'forge/art/stencil.png',-.86,.905,.40,.085)),'olive-dark':lambda:painted_steel('#36352a',.55,'olive-dark'),'black':lambda:painted_steel('#1b1a18',.45,'black'),'canvas':canvas,'webbing':lambda:canvas('#8d8360','webbing'),'rubber':rubber,'steel':bare_steel,'steel-dark':lambda:bare_steel('steel-dark',True),'rusted':rusted,'wood':wood,'rope':rope,'glass':glass,'mirror':mirror,'dial':dial}
def finish(k):
    if k not in MADE: MADE[k]=RECIPE[k]()
    return MADE[k]
