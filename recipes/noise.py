"""Noise that repeats at the edges, and the last steps every material shares. All sizes in metres."""
import numpy as np, cv2
def tile(h,w,H,W,seed=0):
    a=np.random.default_rng(seed).random((h,w),np.float32); p=3; a=np.pad(a,p,mode='wrap'); sy,sx=H/h,W/w
    b=cv2.resize(a,(int(round((w+2*p)*sx)),int(round((h+2*p)*sy))),interpolation=cv2.INTER_CUBIC); y,x=int(round(p*sy)),int(round(p*sx)); return np.clip(b[y:y+H,x:x+W],0,1)
def fbm(f,H,W,seed=0,oct=4,asp=1.):
    s=np.zeros((H,W),np.float32); a=.5; t=0
    for o in range(oct): s+=a*tile(max(2,int(f*2**o)),max(2,int(f*asp*2**o)),H,W,seed+o*17); t+=a; a*=.5
    s/=t; return np.clip((s-.5)*1.5+.5,0,1)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hx(s): return (np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255)**2.2
def mix(a,b,t): t=t[...,None] if getattr(t,'ndim',0)==2 else t; return a*(1-t)+b*t
def blur(x,s):
    k=int(s*4)+2; return cv2.GaussianBlur(np.pad(x,k,mode='wrap'),(0,0),s)[k:-k,k:-k]
def cells(n,H,W,seed=0):
    """distance to the nearest and second nearest of n wrapped points, and which one it is"""
    r=np.random.default_rng(seed); g=int(round(n**.5)); P=np.array([((i+.15+.7*r.random())/g,(j+.15+.7*r.random())/g) for i in range(g) for j in range(g)],np.float32)
    y,x=np.mgrid[0:H,0:W].astype(np.float32); y/=H; x/=W; d1=np.full((H,W),9,np.float32); d2=d1.copy(); w=np.zeros((H,W),np.int32)
    for k,(a,b) in enumerate(P):
        dy=(y-a+.5)%1-.5; dx=(x-b+.5)%1-.5; d=np.sqrt(dx*dx+dy*dy); c=d<d1; d2=np.where(c,d1,np.minimum(d2,d)); w=np.where(c,k,w); d1=np.where(c,d,d1)
    return d1*g,d2*g,w
def save(name,C,Hm,Ro,size,metal=0,cav=6,cavk=1.,nk=1.,out='materials/'):
    """C linear colour, Hm height in metres, Ro roughness; size (along, across) in metres. Writes colour, normal and occlusion/roughness/metal."""
    H,W=Hm.shape; o=np.clip(1+(Hm-blur(Hm,cav))*cavk*230,.25,1.1); C=C*np.clip(o,0,1.1)[...,None]
    gx=(np.roll(Hm,-1,1)-np.roll(Hm,1,1))/(2*size[0]/W); gy=(np.roll(Hm,-1,0)-np.roll(Hm,1,0))/(2*size[1]/H); n=np.dstack([-gx*nk,gy*nk,np.ones_like(Hm)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    q=[cv2.IMWRITE_WEBP_QUALITY,84]; cv2.imwrite(out+name+'_c.webp',(np.clip(C,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],q); cv2.imwrite(out+name+'_n.webp',((n*.5+.5)*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,90])
    M=np.full_like(Hm,metal) if np.isscalar(metal) else metal; cv2.imwrite(out+name+'_orm.webp',(np.dstack([np.clip(o,0,1),np.clip(Ro,.04,1),M])*255).astype(np.uint8)[...,::-1],q)
