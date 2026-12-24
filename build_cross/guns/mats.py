import bpy
M={}
def mat(name):
    if name in M: return M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; bs=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    def nd(k,**kw):
        n=N.new('ShaderNode'+k)
        for a,b in kw.items(): setattr(n,a,b)
        return n
    def mth(op,a,b=None,c=None,clamp=False):
        n=nd('Math',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,b):
        n=nd('MixRGB'); 
        for i,v in enumerate((f,a,b)):
            if isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            elif isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    K=.055 if bpy.context.scene.get('gun')=='car' else 1; geo=nd('NewGeometry'); pos=geo.outputs['Position']
    def scaled(s): v=nd('VectorMath',operation='MULTIPLY'); L.new(pos,v.inputs[0]); v.inputs[1].default_value=s; return v.outputs[0]
    K=.055 if bpy.context.scene.get('gun')=='car' else 1
    def noise(s,d=4,r=.6,dist=0):
        s=tuple(v*K for v in s) if isinstance(s,tuple) else s*K
        return noise_(s,d,r,dist)
    def noise_(s,d=4,r=.6,dist=0): n=nd('TexNoise'); L.new(scaled(s if isinstance(s,tuple) else (s,)*3),n.inputs['Vector']); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; n.inputs['Distortion'].default_value=dist; return n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0]
    def step(x,a,b): n=nd('MapRange',interpolation_type='SMOOTHSTEP'); L.new(x,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
    # edges that hands and holsters rub bright, and corners where dirt sits
    bv=nd('Bevel',samples=6); bv.inputs['Radius'].default_value=.0016 if K==1 else .022; dt=nd('VectorMath',operation='DOT_PRODUCT'); L.new(bv.outputs[0],dt.inputs[0]); L.new(geo.outputs['Normal'],dt.inputs[1]); edge=step(mth('SUBTRACT',1,dt.outputs['Value']),.012,.11)
    ao=nd('AmbientOcclusion',samples=8,only_local=False); ao.inputs['Distance'].default_value=.012 if K==1 else .22; dirt=step(ao.outputs['AO'],.75,.25); pt=step(geo.outputs['Pointiness'],.50,.62)
    big=noise(38,3); mid=noise(160,4); fine=noise(1400,2); sx=noise((900,60,60),3,.7); scr=mth('MULTIPLY',step(noise((2600,2600,55),2,.5,.6),.66,.74),step(noise(55,2),.45,.7)); bump=None; metal=0; rough=.5; col=(.5,.5,.5)
    def steel(base,bright,r,wearAmt,mt,grain=.35,rust=.0):
        w=mth('MULTIPLY',edge,step(mid,.36,.62)); w=mth('MULTIPLY',w,wearAmt); w=mth('ADD',w,mth('MULTIPLY',scr,.45*wearAmt),clamp=True); c=mix(mth('MULTIPLY',step(big,.3,.75),.55),base,tuple(x*1.45 for x in base)); c=mix(mth('MULTIPLY',step(fine,.45,.7),grain),c,tuple(x*.62 for x in base)); c=mix(w,c,bright)
        rs=mth('MULTIPLY',mth('MULTIPLY',step(noise(95,5,.7),.60,.74),rust),1); c=mix(rs,c,(.16,.065,.025)); c=mix(mth('MULTIPLY',dirt,.72),c,(.018,.016,.013))
        rr=mth('ADD',mth('SUBTRACT',mth('ADD',r,mth('MULTIPLY',mth('SUBTRACT',mid,.5),.35)),mth('MULTIPLY',w,r*.42)),mth('ADD',mth('MULTIPLY',dirt,.35),mth('MULTIPLY',rs,.4)),clamp=True); me=mth('SUBTRACT',mth('ADD',mt,mth('MULTIPLY',w,1-mt)),mth('ADD',mth('MULTIPLY',rs,.8),mth('MULTIPLY',dirt,.5)),clamp=True)
        b=mth('ADD',mth('MULTIPLY',fine,.00006),mth('MULTIPLY',scr,-.00012)); return c,rr,me,b
    if name=='park': col,rough,metal,bump=steel((.105,.108,.096),(.46,.45,.42),.56,.95,.72,.5,.35)
    elif name=='blue': col,rough,metal,bump=steel((.027,.028,.031),(.50,.49,.46),.34,1.0,.9,.25,.25)
    elif name=='sheet': col,rough,metal,bump=steel((.052,.055,.056),(.44,.43,.41),.46,1.0,.8,.35,.45)
    elif name=='worn': col,rough,metal,bump=steel((.30,.295,.28),(.55,.54,.51),.36,.6,1.0,.2,.2)
    elif name=='knurl':
        col,rough,metal,bump=steel((.10,.103,.095),(.46,.45,.42),.5,1.0,.75); sp=nd('SeparateXYZ'); L.new(pos,sp.inputs[0]); a=mth('ARCTAN2',mth('SUBTRACT',sp.outputs[1],.0680),mth('ADD',sp.outputs[2],.0040)); bump=mth('MULTIPLY',mth('SINE',mth('MULTIPLY',a,44)),.0004)
    elif name=='black': col,rough,metal,bump=steel((.012,.012,.012),(.05,.05,.05),.7,.2,.3)
    elif name in('brass','brassdull','copper'): col,rough,metal,bump=steel({'brass':(.50,.31,.085),'brassdull':(.20,.135,.05),'copper':(.42,.17,.075)}[name],(.75,.55,.25),.32 if name!='brassdull' else .5,.35,1.0,.12)
    elif name=='od': col,rough,metal,bump=steel((.062,.064,.026),(.30,.29,.26),.62,.8,.25,.4,.55)
    elif name=='yellow': col,rough,metal,bump=steel((.42,.27,.030),(.35,.33,.28),.6,.7,.15,.3,.2)
    elif name=='feld': col,rough,metal,bump=steel((.058,.066,.046),(.42,.41,.38),.55,.9,.3,.35,.4)
    elif name=='armor':
        col,rough,metal,bump=steel((.135,.118,.072),(.20,.19,.165),.72,.45,.10,.3,.8); sp=nd('SeparateXYZ'); L.new(pos,sp.inputs[0]); mud=mth('MULTIPLY',step(mth('ADD',sp.outputs[1],mth('MULTIPLY',mth('SUBTRACT',big,.5),.9)),1.05,.45),.85); col=mix(mud,col,(.060,.044,.027)); rough=mth('ADD',rough,mth('MULTIPLY',mud,.2),clamp=True); bump=None
    elif name=='rubber': col,rough,metal=mix(step(big,.35,.65),(.018,.017,.016),(.070,.053,.036)),.92,0.
    elif name=='rustpipe': col,rough,metal=mix(step(mid,.3,.7),(.10,.045,.02),(.05,.03,.02)),.85,.2
    elif name=='leather': col=mix(step(mid,.3,.7),(.090,.040,.016),(.150,.070,.030)); col=mix(mth('MULTIPLY',dirt,.7),col,(.012,.007,.004)); rough,metal=.55,0.
    elif name=='white': col,rough,metal=(.55,.54,.48),.7,0.
    elif name=='engrave': col,rough,metal=(.0045,.0045,.004),.8,.1
    elif name=='stamp': col,rough,metal=(.020,.008,.004),.8,0.
    elif name=='wood':
        warp=noise((26,26,5),3,.55); g=nd('TexNoise'); v=nd('VectorMath',operation='MULTIPLY_ADD'); L.new(pos,v.inputs[0]); v.inputs[1].default_value=(95,75,4.2); cb=nd('CombineXYZ'); [L.new(mth('MULTIPLY',warp,k),cb.inputs[i]) for i,k in enumerate((7,9,2))]; L.new(cb.outputs[0],v.inputs[2]); L.new(v.outputs[0],g.inputs['Vector']); g.inputs['Scale'].default_value=1; g.inputs['Detail'].default_value=5; g.inputs['Roughness'].default_value=.55; g=g.outputs[0]
        pore=step(noise((1500,1500,42),2,.6),.60,.72); fig=step(noise((9,16,60),2),.35,.75); c=mix(step(g,.30,.68),(.060,.021,.0085),(.235,.094,.034)); c=mix(mth('MULTIPLY',fig,.28),c,(.30,.135,.050)); c=mix(mth('MULTIPLY',pore,.6),c,(.028,.010,.0045))
        dent=step(noise(120,3,.6),.665,.72); hand=step(noise(16,2),.42,.68); c=mix(mth('MULTIPLY',hand,.35),c,(.055,.022,.010)); c=mix(mth('MULTIPLY',edge,.40),c,(.34,.17,.075)); c=mix(mth('MULTIPLY',dent,.45),c,(.035,.014,.007)); col=mix(mth('MULTIPLY',dirt,.70),c,(.012,.006,.003)); rough=mth('ADD',mth('ADD',.40,mth('MULTIPLY',pore,.18)),mth('SUBTRACT',mth('MULTIPLY',dirt,.3),mth('MULTIPLY',hand,.10)),clamp=True); metal=0.; bump=mth('ADD',mth('MULTIPLY',pore,-.00012),mth('ADD',mth('MULTIPLY',dent,-.00035),mth('MULTIPLY',g,.00010)))
    elif name=='bakelite': 
        c=mix(step(noise(60,4,.7,1.2),.35,.7),(.022,.0095,.006),(.070,.026,.012)); c=mix(mth('MULTIPLY',edge,.35),c,(.16,.075,.04)); col=mix(mth('MULTIPLY',dirt,.7),c,(.008,.005,.004)); rough=mth('ADD',.34,mth('MULTIPLY',mth('SUBTRACT',mid,.5),.3)); metal=0.; bump=mth('MULTIPLY',mid,.00008)
        if bpy.context.scene.get('gun')=='colt':
            sp=nd('SeparateXYZ'); L.new(pos,sp.inputs[0]); a=mth('ADD',sp.outputs[2],mth('MULTIPLY',sp.outputs[1],1.25)); b_=mth('SUBTRACT',mth('MULTIPLY',sp.outputs[2],1.25),sp.outputs[1]); q=mth('MULTIPLY',mth('ABSOLUTE',mth('SINE',mth('MULTIPLY',a,1750))),mth('ABSOLUTE',mth('SINE',mth('MULTIPLY',b_,1750)))); inside=mth('MULTIPLY',step(sp.outputs[1],-.0590,-.0570),step(sp.outputs[1],.0150,.0130)); dd=[mth('POWER',mth('ADD',mth('POWER',mth('SUBTRACT',sp.outputs[1],y),2),mth('POWER',mth('SUBTRACT',sp.outputs[2],z),2)),.5) for y,z in((.0130,.0095),(-.0545,.0300))]; inside=mth('MULTIPLY',inside,mth('MULTIPLY',step(dd[0],.0075,.0085),step(dd[1],.0075,.0085))); bump=mth('MULTIPLY',mth('MULTIPLY',q,inside),.0007); col=mix(mth('MULTIPLY',inside,mth('MULTIPLY',step(q,.35,.05),.75)),col,(.006,.004,.003))
    elif name=='canvas':
        sp=nd('SeparateXYZ'); L.new(pos,sp.inputs[0]); wv=mth('MULTIPLY',mth('SINE',mth('MULTIPLY',sp.outputs[0],5200)),mth('SINE',mth('MULTIPLY',sp.outputs[2],4200))); c=mix(step(big,.3,.7),(.165,.140,.075),(.235,.205,.120)); c=mix(mth('MULTIPLY',step(wv,-.2,-.9),.45),c,(.07,.058,.03)); col=mix(mth('MULTIPLY',dirt,.5),c,(.05,.04,.022)); rough=.92; metal=0.; bump=mth('MULTIPLY',wv,.00025)
    def put(v,s):
        if isinstance(v,tuple): s.default_value=(*v,1)
        elif isinstance(v,(int,float)): s.default_value=v
        else: L.new(v,s)
    put(col,bs.inputs['Base Color']); put(rough,bs.inputs['Roughness']); put(metal,bs.inputs['Metallic'])
    bn=nd('Bevel',samples=6); bn.inputs['Radius'].default_value=.0006
    if bump is not None: b=nd('Bump'); b.inputs['Strength'].default_value=1; b.inputs['Distance'].default_value=1; L.new(bump,b.inputs['Height']); L.new(bn.outputs[0],b.inputs['Normal']); L.new(b.outputs[0],bs.inputs['Normal'])
    else: L.new(bn.outputs[0],bs.inputs['Normal'])
    # one emission output per channel for baking
    em=nd('Emission',name='EM'); out=next(n for n in N if n.type=='OUTPUT_MATERIAL'); m['col']=0
    def chan(k):
        if k is None: L.new(bs.outputs[0],out.inputs[0]); return
        for l in list(em.inputs[0].links): L.remove(l)
        if k=='orm': c=nd('CombineColor'); a2=nd('AmbientOcclusion',samples=10); a2.inputs['Distance'].default_value=.03 if bpy.context.scene.get('gun')!='car' else .45; L.new(a2.outputs['AO'],c.inputs[0]); put(rough,c.inputs[1]); put(metal,c.inputs[2]); L.new(c.outputs[0],em.inputs[0])
        else: put(col,em.inputs[0])
        L.new(em.outputs[0],out.inputs[0])
    M[name]=m; CH[name]=chan; return m
CH={}
