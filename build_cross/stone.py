"""Rubble stone wall, tileable, 2.4 m square: colour and bumps."""
import numpy as np,cv2
from scipy import ndimage as nd
N=1024; rg=np.random.default_rng(5); H=np.zeros((N,N),np.float32); C=np.zeros((N,N,3),np.float32); D=np.full((N,N),9.,np.float32); I=np.zeros((N,N),int); yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def noise(s,seed): r=np.random.default_rng(seed).normal(size=(N,N)).astype(np.float32); f=nd.gaussian_filter(r,s,mode='wrap'); return f/f.std()
wx=xx+noise(26,1)*7+noise(7,2)*1.6; wy=yy+noise(26,3)*7+noise(7,4)*1.6; y=0; k=0; rows=[]; 
while y<N: h=int(rg.integers(52,112)); h=N-y if N-y-h<52 else h; rows.append((y,h)); y+=h
for y,h in rows:
    x=int(rg.integers(0,60)); x0=x; 
    while x<x0+N:
        w=int(rg.integers(62,190)); w=x0+N-x if x0+N-x-w<62 else w; sub=[(y,h)] if h<82 or rg.random()<.55 else [(y,int(h*rg.uniform(.42,.58)))]; 
        if len(sub)==1 and sub[0][1]<h: sub.append((y+sub[0][1],h-sub[0][1]))
        for (yy0,hh) in sub:
            dx=(wx-x-w/2+N/2)%N-N/2; dy=(wy-yy0-hh/2+N/2)%N-N/2; g=rg.uniform(5,8); r_=min(w,hh)*rg.uniform(.22,.34); qx=np.abs(dx)-(w/2-g-r_); qy=np.abs(dy)-(hh/2-g-r_); d=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r_; m=d<D; D=np.where(m,d,D); I=np.where(m,k,I); k+=1
        x+=w
base=np.array([(132,122,104),(120,113,102),(146,134,112),(108,102,94),(128,112,92),(138,130,118),(98,94,90)],float); col=base[rg.integers(0,len(base),k)]*rg.uniform(.82,1.12,(k,1)); tilt=rg.normal(0,1,(k,2)); hi=rg.uniform(.55,1,k)
ins=np.clip(-D/15,0,1); dome=ins**.55*hi[I]; f1,f2,f3=noise(12,6),noise(3.5,7),noise(1.1,8); H=dome*1.0+ins*(.13*f1+.07*f2+.030*f3)+(1-ins)*(.05*f2+.05*f3)
C=col[I]*(1+.10*f1+.08*f2+.05*f3)[...,None]*(.80+.20*dome)[...,None]; mort=np.clip((D+3)/5,0,1)[...,None]; C=C*(1-mort)+np.array([92,86,76])*(1+.10*f2+.08*f3)[...,None]*mort; moss=np.clip(noise(30,9)*.5+f2*.25-.75,0,1)[...,None]; C=C*(1-moss*.6)+np.array([70,74,48])*moss*.6; ao=np.clip(1-(nd.gaussian_filter(H,9,mode='wrap')-H)*.75,.45,1.1); C*=ao[...,None]
frost=np.clip((np.roll(nd.gaussian_filter(H,2,mode='wrap'),6,0)-H)*-1.6+.25*f1-.75,0,1)[...,None]; 
gx=(np.roll(H,-1,1)-np.roll(H,1,1)); gy=(np.roll(H,-1,0)-np.roll(H,1,0)); n=np.stack([-gx*5.5,gy*5.5,np.ones_like(H)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
W=lambda f,a,q:cv2.imwrite('/home/claude/trench/site/art/'+f,np.clip(a,0,255).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q]); W('stone.jpg',C,86); W('stone_n.jpg',(n*.5+.5)*255,88); cv2.imwrite('/tmp/st.jpg',np.hstack([C[:,:,::-1],(n*.5+.5)[:,:,::-1]*255])[:700])
