"""How painted steel really looks, from photographs: chalky paint, flaking with a rust rim, burnt plate, worn-bright edges, wet mud. For things painted into pictures of their own.
Each call works on the painter's globals: P places, N directions, ed metres to an edge, n1..n4 noise broad to fine, H height, lay(mask, colour, gloss, metal). Then bake_in.py shelves it.
mask() says where each close-up layer (materials/grit.webp) shows; without one a big thing fails the floor. Matt, 25 December 2026."""
import os,sys,numpy as np,cv2; from PIL import Image; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from cnoise import fbm as fb; from metals import pic,lum,ss,R
mixc=lambda c,d,k:c*(1-k[...,None])+np.asarray(d)*k[...,None]; flat=lambda a,s=60:a/np.maximum(cv2.GaussianBlur(a,(0,0),s),1e-3); _c={}
def lay3(a,P,N,size,off=(0,0,0),texel=.005):
    """a picture laid from three sides, `size` metres across, blended where the surface turns"""
    H=a.shape[0]; q=max(1,int(texel/(size/H)))        # blur first, so a fine picture does not sparkle on a coarse one
    if q>1: a=cv2.resize(a,(H//q,H//q),interpolation=cv2.INTER_AREA)
    H=a.shape[0]; p=(P+np.asarray(off,np.float32))/size; w=np.abs(N)**5; w/=w.sum(-1,keepdims=True); o=0
    b=cv2.copyMakeBorder(a,0,2,0,2,cv2.BORDER_WRAP)
    for k,(u,v) in enumerate(((2,1),(0,2),(0,1))):
        s=cv2.remap(b,((p[...,u]%1)*H).astype(np.float32),(((-p[...,v])%1)*H).astype(np.float32),cv2.INTER_LINEAR); o=o+(s*w[...,k,None] if s.ndim==3 else s*w[...,k])
    return o
def flake(n):
    if n not in _c: c=pic(n,"c"); _c[n]=cv2.GaussianBlur(np.clip((c[...,0]/(c[...,1]+1e-3)-.9)/.8,0,1).astype(np.float32),(0,0),1.2)
    return _c[n]
def on(G,a,size): return lay3(a,G['Pn'],G['N'],size,texel=G.get('MM',.004))
def cut(G,M,a,b,k): return v3(*a)*(b+k)[...,None]
def olive(G,m,size=1.7,dark=(.069,.062,.032),pale=(.132,.118,.069)):
    P,N=G['Pn'],G['N']; ny=N[...,1]; n1,n2,n4=G['n1'],G['n2'],G['n4']; g=on(G,flat(lum(pic('green_metal_rust','c')),160),size); q=on(G,pic('green_metal_rust','r'),size); G['gm']=g
    f=ss(.25,.85,n1*.6+n2*.25+.25*np.clip(ny,0,1)); G['lay'](m*1.,mixc(np.broadcast_to(v3(*dark),P.shape),v3(*pale),f)*np.clip(1+(g-1)*2.4,.35,2.)[...,None],np.clip(.60+(q-q.mean())*2.2+.16*(n2-.5)+.10*f,.38,.9))
    w=np.clip(1-on(G,flat(lum(pic('rusty_painted_metal','c')),200),size*1.3),0,1)*(np.abs(ny)<.6); G['lay'](m*np.clip(w*1.5,0,.75),v3(.030,.027,.017),.50); G['H']+=m*(.004*(fb(P,4,3)-.5)+.0008*(n4-.5))
def steel(G,m,size=1.,bright=None):
    n2,n3,ed=G['n2'],G['n3'],G['ed']; a=on(G,pic('rust_coarse_01','c'),size*1.1); b=on(G,pic('rusty_metal_04','c'),size*.9); r=on(G,pic('rusty_metal_04','r'),size*.9); bare=ss(.16,.30,lum(b))
    G['lay'](m*1.,a*.55,.86,0.); G['lay'](m*.8,b*v3(.62,.55,.50),np.clip(r,.3,.95),bare*.6); p=m*ss(.010,.002,ed)*.7
    if bright is not None: p=np.maximum(p,bright)
    G['lay'](np.clip(p,0,1),cut(G,m,(.36,.34,.32),.7,.6*n3),.30,.95); G['H']+=.0030*(n3-.5)*m
def worn(G,m,size=.8,edge=.030,much=1.):
    n1,n2,n3,n4,ed,ny=[G[k] for k in('n1','n2','n3','n4','ed')]+[G['N'][...,1]]; f=on(G,cv2.GaussianBlur(flake('PaintedMetal006'),(0,0),9),size); s=on(G,flake('PaintedMetal006'),size); c=on(G,pic('PaintedMetal006','c'),size); c=lum(c)[...,None]*v3(1.32,.92,.66)*.55+c*v3(.42,.45,.5)
    w=ss(edge,.002,ed)*.75+.55*ss(.48,.72,n1*.55+n2*.45)+.22*(ny>.7); v=f*.62+w*(.45+.9*n3)*.70*much; ch=m*ss(.75,.785,v); G['lay'](m*ss(.52,.70,v)*(1-ch)*.45,v3(.098,.058,.032),.80); k=np.clip(s,.35,1)[...,None]; G['lay'](ch,c*.85*k+v3(.060,.030,.016)*(1-k),.86,.05); G['H']-=.0012*ch
    G['lay'](m*ss(.007,.001,ed)*ss(.42,.60,n2*.5+n3*.5),cut(G,m,(.34,.32,.30),.7,.6*n4),.32,.92)
    if 'gm' in G: G['lay'](m*ss(0,.35,np.clip(G['gm']-1.28,0,1))*.8,v3(.24,.22,.18),.42,.6)
    return ch
def burnt(G,m,size=1.):
    a=on(G,pic('Metal022','c'),size); G['lay'](m*.95,a*v3(.80,.74,.70),np.clip(on(G,pic('Metal022','r'),size)+.1,.4,1),.12); G['H']+=m*.003*(lum(a)-.15)
def mud(G,m,size=.8,k=.92):
    a=cv2.imread(R+'materials/mud-churned_c.webp')[:,:,::-1].astype(np.float32)/255; a=on(G,a**2.2,size); w=ss(.45,.62,fb(G['Pn'],4,3)); G['lay'](m*k,a*(v3(.95,.86,.74)*(1-.40*w[...,None])),.92-.50*w,0.); l=lum(a); G['H']+=.008*m*(G['n3']-.35)*(l/l.mean())
def mask(out,paint,metal,dirt,soft,snow):
    """which close-up layer shows where: red paint, green rust and steel, blue dirt; nothing means snow or cloth"""
    s=1-.85*np.clip(snow*1.4,0,1); d=np.clip(dirt,0,1)*(1-.8*soft); g=np.clip(metal,0,1)*(1-d); r=paint*(1-np.clip(metal,0,1))*(1-d); a=np.stack([r*s,g*s,d*s],-1).astype(np.float32); Image.fromarray((np.clip(cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA)[::-1],0,1)*255).astype(np.uint8)).save(out,quality=84,method=6)
