"""Real scanned surfaces, laid over a model in metres. Nothing here is made-up noise: flaking comes from a photograph of flaking paint."""
import zipfile,numpy as np,cv2,os; S='/tmp/scan/'; _c={}
def pic(n,k):
    """k: c colour (linear), n bumps, r roughness, m metal"""
    if (n,k) in _c: return _c[n,k]
    if os.path.exists(S+n+'.zip'):
        z=zipfile.ZipFile(S+n+'.zip'); e={'c':'_Color.jpg','n':'_NormalGL.jpg','r':'_Roughness.jpg','m':'_Metalness.jpg'}[k]; f=next((x for x in z.namelist() if x.endswith(e)),None); a=cv2.imdecode(np.frombuffer(z.read(f),np.uint8),1) if f else None
    else: a=cv2.imread(S+n+{'c':'_diff','n':'_nor_gl','r':'_rough'}[k]+'.jpg')
    if a is None: return None
    a=a[:,:,::-1].astype(np.float32)/255
    if k=='c': a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
    if k in 'rm': a=a[...,0]
    _c[n,k]=a; return a
def lay3(a,P,N,size,off=(0,0,0),texel=.005):
    """a picture laid from three sides, `size` metres across, blended where the surface turns"""
    H=a.shape[0]; q=max(1,int(texel/(size/H)))        # blur first, so a fine picture does not sparkle on a coarse one
    if q>1: a=cv2.resize(a,(H//q,H//q),interpolation=cv2.INTER_AREA)
    H=a.shape[0]; p=(P+np.asarray(off,np.float32))/size; w=np.abs(N)**5; w/=w.sum(-1,keepdims=True); o=0
    b=cv2.copyMakeBorder(a,0,2,0,2,cv2.BORDER_WRAP)
    for k,(u,v) in enumerate(((2,1),(0,2),(0,1))):
        s=cv2.remap(b,((p[...,u]%1)*H).astype(np.float32),(((-p[...,v])%1)*H).astype(np.float32),cv2.INTER_LINEAR); o=o+(s*w[...,k,None] if s.ndim==3 else s*w[...,k])
    return o
flat=lambda a,s=60:a/np.maximum(cv2.GaussianBlur(a,(0,0),s),1e-3)       # take out the slow light and dark, keep the marks
def flake(n):
    """0 on sound paint, 1 on bare rust, and the soft field between, from a photograph of paint coming off"""
    if (n,'f') not in _c: c=pic(n,'c'); r=c[...,0]/(c[...,1]+1e-3); _c[n,'f']=cv2.GaussianBlur(np.clip((r-(1.6 if n=='PaintedMetal009' else .9))/.8,0,1).astype(np.float32),(0,0),1.2)
    return _c[n,'f']
lum=lambda a:a@np.array([.3,.59,.11],np.float32)
