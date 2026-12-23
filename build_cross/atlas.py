import cv2,numpy as np
from scipy.ndimage import distance_transform_edt as edt
rng=np.random.default_rng(3); A='../site/art/'
def bleed(im):
    a=im[...,3]; ix=edt(a<200,return_distances=False,return_indices=True); o=im.copy(); o[...,:3]=im[...,:3][ix[0],ix[1]]; k=a>=200; o[k]=im[k]; return o
T={k:cv2.imread(f't_{k}.png',-1) for k in 'abcdefg'}
at=np.zeros((2048,2048,4),np.uint8)
for i,k in enumerate('abcefdg'): at[(i//4)*1024:(i//4)*1024+1024,(i%4)*512:(i%4)*512+512]=T[k][:1024,:512]
cv2.imwrite(A+'trees.webp',bleed(at),[cv2.IMWRITE_WEBP_QUALITY,86])
# treelines: three ranks of the same trees, each paler, on a strip that joins end to end
W,H=4096,512; out=np.zeros((H,W,4),np.float32); 
for rank,(hh,n,haze,base) in enumerate([(210,420,.62,300),(290,300,.40,150),(400,230,.16,0)]):
    lay=np.zeros((H,W,4),np.float32); xs=np.sort(rng.uniform(0,W,n))
    for x in rng.permutation(xs):
        k=rng.choice(list('aaabbbccedf')); h=hh*rng.uniform(.78,1.15)*(.6 if k in 'd' else 1); im=cv2.resize(T[k],(int(h/2),int(h)),interpolation=cv2.INTER_AREA).astype(np.float32)/255; 
        if rng.random()<.5: im=im[:,::-1]
        gr=int(26*np.sin(x/W*2*np.pi*2+rank)+16*np.sin(x/W*2*np.pi*5+1.7*rank)); y1=H-18-gr*(1 if rank<2 else .4)-(60 if rank==0 else 26 if rank==1 else 0); y1=int(y1); y0=y1-im.shape[0]; x0=int(x-im.shape[1]/2)
        if y0<0: im=im[-y0:]; y0=0
        c=(np.arange(im.shape[1])+x0)%W; a=im[...,3:4]; d=lay[y0:y1,c]; f=im[...,:3]*rng.uniform(.75,1.05); d[...,:3]=d[...,:3]*(1-a)+f*a; d[...,3:4]=d[...,3:4]*(1-a)+a; lay[y0:y1,c]=d
    # the ground they stand on
    for x in range(W):
        gr=26*np.sin(x/W*2*np.pi*2+rank)+16*np.sin(x/W*2*np.pi*5+1.7*rank); y=int(H-20-gr*(1 if rank<2 else .4)-(60 if rank==0 else 26 if rank==1 else 0)); s=lay[y:,x]; s[:,:3]=s[:,:3]*s[:,3:4]*.5+np.array([.80,.76,.72])*(1-s[:,3:4]*.5); s[:,3]=1
    # stored as: colour, with haze in blue-free form baked toward mid grey; the game tints it by the light of the day
    a=lay[...,3:4]; c=lay[...,:3]; c=c*(1-haze)+np.array([.80,.76,.72])*haze; out[...,:3]=out[...,:3]*(1-a)+c*a; out[...,3:4]=np.maximum(out[...,3:4],a)
o=(np.clip(out,0,1)*255).astype(np.uint8); cv2.imwrite(A+'treeline.webp',bleed(o),[cv2.IMWRITE_WEBP_QUALITY,84])
b=np.full((H,2048,3),(178,168,160),np.float32); a=out[:,:2048,3:4]; cv2.imwrite('/tmp/tl.png',(b*(1-a)+out[:,:2048,:3]*255*a).astype(np.uint8))
