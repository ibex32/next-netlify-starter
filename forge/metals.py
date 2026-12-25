"""Painted, worn and rusted metal, made only from photographs of the same (Poly Haven and ambientCG, CC0). Paint is not metal, rust is not metal; only what is worn bright is. python3 forge/metals.py"""
import os,sys,urllib.request,zipfile,json,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; S=os.environ.get('KIT_SCANS','/tmp/kit_scans/')+'metal/'; os.makedirs(S,exist_ok=True); UA={'User-Agent':'RuddlerKit/1.0 (personal project)'}; N=2048
def got(u,f):
    if not os.path.exists(S+f): open(S+f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=180).read())
    return S+f
def pic(n,k):
    """k: c colour (linear light), n bumps, r gloss, m metal. RGB, 0 to 1"""
    if n[0].isupper(): z=zipfile.ZipFile(got(f'https://ambientcg.com/get?file={n}_2K-JPG.zip',n+'.zip')); e={'c':'_Color.jpg','n':'_NormalGL.jpg','r':'_Roughness.jpg','m':'_Metalness.jpg'}[k]; a=cv2.imdecode(np.frombuffer(z.read(next(x for x in z.namelist() if x.endswith(e))),np.uint8),1)
    else: q={'c':'diff','n':'nor_gl','r':'rough'}[k]; a=cv2.imread(got(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{n}/{n}_{q}_2k.jpg',f'{n}_{q}.jpg'))
    a=cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32) if k=='c' else a[...,0] if k in 'rm' else a
def piece(a,x,y,part):
    """a corner of a big picture, its edges melted so it repeats"""
    c=int(N*part); b=c//5; q=np.roll(a,(-int(y*N),-int(x*N)),(0,1))[:c+b,:c+b].copy(); r=np.linspace(0,1,b,dtype=np.float32); t=(1,)*(a.ndim-2); u,v=r.reshape((-1,1)+t),r.reshape((1,-1)+t); q[:b]=q[:b]*u+q[c:c+b]*(1-u); q[:,:b]=q[:,:b]*v+q[:,c:c+b]*(1-v); return cv2.resize(q[:c,:c],(N,N),interpolation=cv2.INTER_CUBIC)
lum=lambda a:a@np.array([.3,.59,.11],np.float32); wrap=lambda a,s:cv2.GaussianBlur(np.pad(a,((400,400),(400,400)),'wrap'),(0,0),s)[400:-400,400:-400]; flat=lambda a,s:a/np.maximum(wrap(a,s),1e-3); ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,k:a*(1-k[...,None])+b*k[...,None]
def put(l,c,n,r,m):
    n=n-.5; n[...,:2]-=n[...,:2].mean((0,1)); n[...,2]=np.sqrt(np.clip(.25-(n[...,:2]**2).sum(-1),.01,.25)); n+=.5; c=np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055); u=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); p=f'{R}materials/iron-{l}_'
    cv2.imwrite(p+'c.webp',u(c[:,:,::-1]),[64,88]); cv2.imwrite(p+'n.webp',u(n[:,:,::-1]),[64,90]); cv2.imwrite(p+'orm.webp',u(np.dstack([m,r,np.ones_like(r)])),[64,88])
def main():
    g,gn,gr=[pic('green_metal_rust',k) for k in 'cnr']; f,fn,fr=[pic('PaintedMetal006',k) for k in 'cnr']; k=np.clip((f[...,0]/(f[...,1]+1e-3)-.9)/.8,0,1); deep=wrap(k,14); bare=ss(.5,.62,k)*ss(.62,.72,deep+.10*(k-.5)); rim=ss(.40,.72,deep)*(1-bare); w=flat(lum(pic('rusty_painted_metal','c')),200); t=flat(lum(g),170)
    fade=ss(.35,.65,(lambda a:(a-a.min())/(a.max()-a.min()))(wrap(np.random.default_rng(3).random((N,N)).astype(np.float32),90))); c=mix(np.zeros_like(g)+np.array([.070,.064,.034],np.float32),np.array([.118,.106,.062],np.float32),fade)*np.clip(1+(t-1)*2.6,.4,2.2)[...,None]; dk=np.clip((1-w)*1.2,0,.6); c=mix(c,np.array([.032,.028,.018],np.float32),dk); r=np.clip(.60+(gr-gr.mean())*3.4+.10*fade-.14*dk,.34,.9)
    rc=lum(f)[...,None]*np.array([1.30,.86,.58],np.float32)*.80+f*np.array([.10,.14,.2],np.float32); c=mix(c,np.array([.085,.056,.030],np.float32),rim*.35); c=mix(c,rc*.8,bare); r=r*(1-bare)+.86*bare; hit=ss(.0,.35,np.clip(t-1.25,0,1)); c=mix(c,np.array([.26,.24,.22],np.float32),hit*.8); put('olive',c,.5+(gn-.5)*2.2+(fn-.5)*.8*np.maximum(bare,rim)[...,None],r*(1-hit)+.4*hit,hit*.8)
    a,an,ar=[piece(pic('rusty_metal_04',k),.60,.62,.30) for k in 'cnr']; b=ss(.17,.32,lum(a)); put('rust',a*np.array([.80,.72,.66],np.float32),.5+(an-.5)*1.4,np.clip(ar+.06,.3,1),b*.75*ss(.5,.9,b))
if __name__=='__main__': main()
