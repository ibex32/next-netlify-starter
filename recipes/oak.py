# Trim sheet: one 2048 sheet, 8 rows, repeats every 4 m along the grain. Each row is .3 m tall.
# 0-2 tarred outer strakes with rivets, 3-5 bare inner oak, 6 worn rail, 7 rope (top half) and forged iron (bottom half)
import numpy as np, cv2
N=2048; R=N//8; rng=np.random.default_rng(7)
def tile(h,w,H=N,W=N,seed=0):            # smooth periodic noise from a small random lattice
    r=np.random.default_rng(seed); a=r.random((h,w),np.float32); p=3
    a=np.pad(a,p,mode='wrap'); sy,sx=H/h,W/w
    big=cv2.resize(a,(int((w+2*p)*sx),int((h+2*p)*sy)),interpolation=cv2.INTER_CUBIC); y,x=int(p*sy),int(p*sx)
    return np.clip(big[y:y+H,x:x+W],0,1)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def warp(img,dx,dy):
    y,x=np.mgrid[0:img.shape[0],0:img.shape[1]].astype(np.float32); return cv2.remap(img,(x+dx)%img.shape[1],np.clip(y+dy,0,img.shape[0]-1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
H=np.zeros((N,N),np.float32); C=np.zeros((N,N,3),np.float32); G=np.zeros((N,N),np.float32)
u=np.arange(N,dtype=np.float32)[None,:]/N*4; vv=(np.arange(R,dtype=np.float32)[:,None]+.5)/R
hexc=lambda s:(np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255)**2.2
for r in range(7):
    s=100*r+11
    fine=tile(R//2,24,R,N,s); mid=tile(40,10,R,N,s+1); wide=tile(9,5,R,N,s+2); hair=tile(R,90,R,N,s+3); blot=tile(5,14,R,N,s+4); spk=tile(R//3,N//6,R,N,s+5)
    # knots push the grain round themselves
    dy=np.zeros((R,N),np.float32); kn=np.zeros((R,N),np.float32); q=np.random.default_rng(s)
    for k in range(q.integers(2,5)):
        cx,cy=q.random()*4,.2+.6*q.random(); rad=.009+.017*q.random(); dx=(u-cx+2)%4-2; d=np.sqrt((dx/2.6)**2+((vv-cy)*.3)**2)*(1+.5*(mid-.5)+.3*(wide-.5)); g=np.exp(-(d/(rad*1.7))**2); dy+=g*np.sign(vv-cy+1e-4)*-rad*900*(1-np.exp(-(np.abs(vv-cy)*.3/rad)**2)); kn=np.maximum(kn,sm(rad,rad*.55,d)); kn=np.where(d<rad,np.maximum(kn,.6+.4*np.sin(d/rad*22)),kn)
    dy+=(wide-.5)*26
    gr=warp(fine*.35+mid*.45+hair*.2,0*dy,dy)
    ring=.5+.5*np.sin((warp(np.repeat(vv,N,1),0*dy,dy)*11+wide*5+mid*1.2)*6.283)
    # cracks: long thin splits that follow the grain
    cr=warp((np.abs(tile(26,5,R,N,s+7)-.5)<.012).astype(np.float32),0*dy,dy)*sm(.52,.7,tile(8,9,R,N,s+8)); cr=cv2.GaussianBlur(cr,(0,0),.8)
    edge=np.minimum(vv,1-vv)*.3+(tile(3,60,R,N,s+9)-.5)*.006; round_=sm(0,.012,edge)
    h=.0011*gr+.0007*ring*sm(.3,.7,mid)-.0032*cr-.0012*kn*(.5+.5*gr)+.006*(round_-1)+.0012*(blot-.5)
    pale,deep=(hexc('#8f8069'),hexc('#4d3f31')) if r in(3,4,5) else (hexc('#a08c6c'),hexc('#5f4a33')) if r==6 else (hexc('#6f6250'),hexc('#3a3027'))
    t=np.clip(.15+.6*gr+.35*ring*.6-.6*cr-.5*kn,0,1)[...,None]; c=deep*(1-t)+pale*t; c*=(.82+.36*blot)[...,None]
    grey=c.mean(-1,keepdims=True)*np.array([1.03,1.02,.98]); c=c*.62+grey*.38 if r<6 else c
    ro=.84-.1*gr+.08*cr
    if r<3:   # tar, worn through on the high grain, thick in the hollows
        wear=sm(.50,.86,gr*.55+blot*.3+tile(24,70,R,N,s+12)*.3)*.85; tar=1-wear*.82; tar=np.maximum(tar,sm(.3,0,round_)); tc=hexc('#17130f')*(1+.5*spk[...,None]); c=c*(1-tar[...,None])+tc*tar[...,None]; ro=ro*(1-tar)+tar*(.36+.3*spk+.15*blot); h+=.0006*tar
        salt=sm(.6,.85,tile(12,30,R,N,s+13))*sm(.45,.9,vv+.25*(blot-.5))*sm(.42,.62,tile(60,90,R,N,s+14)*.5+gr*.5)*.27; c=c*(1-salt[...,None])+hexc('#8f8c80')*salt[...,None]; ro+=salt*.25
    else:
        mud=sm(.5,.8,blot)*.35; c=c*(1-mud[...,None])+hexc('#3b372c')*mud[...,None]
    if r==6: ro-=.3*sm(.3,.7,blot); c*=1.08
    if r!=6:  # iron rivets every 25 cm along the lap, with rust run below
        for i in range(16):
            cx=(i+.5)*.25+(q.random()-.5)*.02; cy=.86 if r<3 else .12; dx=(u-cx+2)%4-2; dyy=(vv-cy)*.3; d=np.sqrt(dx**2+dyy**2); head=sm(.0135,.0115,d); h+=head*.0042*np.sqrt(np.clip(1-(d/.0135)**2,0,1))-.0016*sm(.021,.0135,d)*(1-head)
            run=np.exp(-(dx/.008)**2)*sm(-.004,.01,dyy)*np.exp(-np.clip(dyy,0,1)/.05)*(.5+.5*hair)*.85+np.exp(-(d/.02)**2)*.5; rc=hexc('#5a2a14'); c=c*(1-run[...,None]*.75)+rc*run[...,None]*.75
            ic=hexc('#33241c')*(.6+.9*spk[...,None]); c=c*(1-head[...,None])+ic*head[...,None]; ro=ro*(1-head)+head*.62
    H[r*R:(r+1)*R]=h; C[r*R:(r+1)*R]=c; G[r*R:(r+1)*R]=ro
# row 7: rope (three strands, repeating) and iron
h2=R//2; v2=(np.arange(h2,dtype=np.float32)[:,None]+.5)/h2; ph=(u*14+v2*1.0)%1; strand=np.sqrt(np.clip(1-(ph*2-1)**2,0,1)); fib=tile(h2,400,h2,N,901); yarn=.5+.5*np.sin((u*14*7-v2*5)*6.283)
H[7*R:7*R+h2]=.009*strand+.0009*yarn+.0008*fib; rc=hexc('#8d7a58')*(.25+.75*strand[...,None])*(.72+.5*fib[...,None]); C[7*R:7*R+h2]=rc; G[7*R:7*R+h2]=.95
a=tile(30,200,h2,N,911); b=tile(9,60,h2,N,912); H[7*R+h2:]=.0014*a+.002*b; ir=sm(.45,.7,b*.6+a*.4)[...,None]; C[7*R+h2:]=hexc('#2c2a29')*(1-ir)+hexc('#43291c')*ir*(.7+.6*a[...,None]); G[7*R+h2:]=.55+.35*ir[...,0]
# height -> cavity shade and normals (metres; pixel is 4/N m along, 2.4/N m across)
cav=np.clip(1+(H-cv2.GaussianBlur(H,(0,0),9,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT))*230,.25,1.12); C*=cav[...,None]**1.2
gx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*4/N); gy=np.gradient(H,2.4/N,axis=0); K=1.15; n=np.dstack([-gx*K,gy*K,np.ones_like(H)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
cv2.imwrite('sheets/oak_c.png',(np.clip(C,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]); cv2.imwrite('sheets/oak_n.png',((n*.5+.5)*255).astype(np.uint8)[...,::-1])
orm=np.dstack([np.clip(cav,0,1),np.clip(G,.05,1),np.zeros_like(G)]); cv2.imwrite('sheets/oak_orm.png',(orm*255).astype(np.uint8)[...,::-1])
for k in 'c','n','orm': cv2.imwrite(f'sheets/oak_{k}.webp',cv2.imread(f'sheets/oak_{k}.png'),[cv2.IMWRITE_WEBP_QUALITY,86 if k!='n' else 92])

