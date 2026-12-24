"""The foxhole: a wall hacked out with a spade, a trampled floor, and frozen spoil. One picture, three parts."""
import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *
W,Hh=2048,1024; rng=np.random.default_rng(8); LX,LY=4.6,1.36   # metres the wall strip covers; it repeats along its length
rgb=lambda *a:np.array(a,np.float32)
def fbx(X,Y,s,o=4,per=None,z=0):   # noise that joins up along x
    if per is None: return fb(np.stack([X,Y,np.full_like(X,z)],-1),s,o)
    a=X/per*2*np.pi; r=per/(2*np.pi); return fb(np.stack([np.cos(a)*r+3,Y,np.sin(a)*r+3+z],-1),s,o)
def out(C,H,R,ao,n,mpp):
    hx=np.clip(np.gradient(H,axis=1)/mpp[0],-1.4,1.4); hy=np.clip(np.gradient(H,axis=0)/mpp[1],-1.4,1.4); nz=1/np.sqrt(1+hx*hx+hy*hy); return C,np.stack([-hx*nz*.5+.5,hy*nz*.5+.5,nz*.5+.5],-1),np.stack([ao,R,np.zeros_like(R)],-1)
# ---- the wall. Row 0 is the top edge
X,Y=np.meshgrid((np.arange(W)+.5)/W*LX,(np.arange(Hh)+.5)/Hh*LY); H=.040+.030*(fbx(X,Y,2.2,4,LX)-.5)+.016*(fbx(X,Y,9,4,LX)-.5); D=np.zeros_like(H); who=np.zeros_like(H)
for k in range(330):
    cx,cy=rng.uniform(0,LX),rng.uniform(-.05,LY+.05); w,l=rng.uniform(.085,.105),rng.uniform(.10,.20); an=rng.normal(0,.20); d0=rng.uniform(.0,.034); tl=rng.uniform(.04,.22); dx=(X-cx+LX/2)%LX-LX/2; u=dx*np.cos(an)+(Y-cy)*np.sin(an); v=-dx*np.sin(an)+(Y-cy)*np.cos(an)
    m=(np.abs(u)<w)&(np.abs(v)<l); p=d0-tl*(v+l)*.5+.9*u*u*2.2+.0016*np.sin(u*340+k)*(.5+.5*np.sin(k*3)); s=m&(p<H); H=np.where(s,np.maximum(p,-.035),H); who=np.where(s,k,who)
H=gf(H,(1.1,1.0),mode=['nearest','wrap'])+.006*(fbx(X,Y,38,4,LX)-.5)+.0028*(fbx(X,Y,150,3,LX)-.5)
n1,n2,n3=fbx(X,Y,1.7,4,LX,1),fbx(X,Y,8,4,LX,2),fbx(X,Y,60,4,LX,3); dep=Y+(n1-.5)*.22+(n2-.5)*.08
hum,loam,clay=rgb(.040,.029,.020),rgb(.098,.066,.040),rgb(.165,.112,.062); C=mixc(np.broadcast_to(hum,(*H.shape,3)).astype(np.float32),loam,ss(.10,.24,dep)); C=mixc(C,clay,ss(.42,.66,dep)*ss(.30,.60,n2*.6+n1*.4)); C=mixc(C,rgb(.060,.047,.036),ss(.95,1.25,dep)*.85); C=C*(.62+.76*n3)[...,None]*(.88+.24*((who*.618)%1))[...,None]; R=np.full_like(H,.93)-.25*ss(1.0,1.3,dep)
for k in range(74):   # stones in the clay
    cx,cy=rng.uniform(0,LX),rng.beta(2.2,1.6)*LY; a=rng.uniform(.006,.034)*(1.6 if rng.random()<.12 else 1); b=a*rng.uniform(.55,.9); an=rng.uniform(0,3.1); dx=(X-cx+LX/2)%LX-LX/2; u=(dx*np.cos(an)+(Y-cy)*np.sin(an))/a; v=(-dx*np.sin(an)+(Y-cy)*np.cos(an))/b; q=np.sqrt(np.abs(u)**2.5+np.abs(v)**2.5)**.8+(n3-.5)*.35; m=ss(1.02,.93,q); g=rng.uniform(.055,.15); C=mixc(C,rgb(g,g*.90,g*.76)*1.,m) if 0 else C*(1-m[...,None])+(rgb(g,g*.90,g*.76)*(.7+.6*n3)[...,None])*m[...,None]; H=H*(1-m)+(H.mean()+.001+.38*b*np.sqrt(np.clip(1-q*q,0,1)))*m; C=C*(1-.30*ss(1.4,1.0,q)*(1-m))[...,None]
def root(P,r0,r1,col,lift):
    global C,H
    n=len(P); best=np.full_like(H,9.); rad=np.full_like(H,r0)
    for i in range(n-1):
        (ax,ay),(bx,by)=P[i],P[i+1]; dx=(X-ax+LX/2)%LX-LX/2; dy=Y-ay; ex,ey=bx-ax,by-ay; t=np.clip((dx*ex+dy*ey)/(ex*ex+ey*ey+1e-9),0,1); d=np.hypot(dx-ex*t,dy-ey*t); s=d<best; best=np.where(s,d,best); rad=np.where(s,r0+(r1-r0)*(i+t)/(n-1),rad)
    q=best/rad; m=ss(1.05,.88,q); C=C*(1-.6*ss(2.4,1.0,q)*(1-m))[...,None]; C=C*(1-m[...,None])+(np.array(col)*(.65+.7*n3)[...,None])*m[...,None]; H=np.where(m>.02,H*(1-m)+(np.maximum(H,gf(H,6))+lift+rad*1.1*np.sqrt(np.clip(1-q*q,0,1)))*m,H)
for k in range(46):
    x,y=rng.uniform(0,LX),abs(rng.normal(.05,.20)); a=rng.uniform(-.5,3.6) if k%3 else rng.uniform(1.0,2.1); P=[(x,y)]; L=rng.uniform(.10,.55) if k>9 else rng.uniform(.5,1.1); st=.03
    for _ in range(int(L/st)): a+=rng.normal(0,.28); x+=math.cos(a)*st; y+=math.sin(a)*st*.9; P.append((x,y))
    r=rng.uniform(.0014,.004) if k>9 else rng.uniform(.006,.014); root(P,r,r*.35,(.20,.135,.080) if k%2 else (.27,.20,.125),.002)
ao=1-.75*np.clip((gf(H,(14,12),mode=['nearest','wrap'])-H)/.022,0,1)-.25*np.clip((gf(H,3,mode=['nearest','wrap'])-H)/.004,0,1); up=np.gradient(H,axis=0)/(LY/Hh); fr=ss(.12,.5,up)*ss(.45,.65,n2)*ss(.9,.1,Y); top=ss(.070,.0,Y+(n2-.5)*.10+(n3-.5)*.03); C=C*(.35+.65*ao)[...,None]; C=mixc(C,rgb(.52,.56,.62),np.clip(fr*.45,0,1)); C=mixc(C,rgb(.70,.75,.82),top*.9); H+=.006*top; wall=out(C,H,R,ao,'w',(LX/W,LY/Hh))
# ---- the floor, 2.9 m square: trodden, half frozen, with boot marks, needles and brass
S=1024; F=2.9; X,Y=np.meshgrid((np.arange(S)+.5)/S*F,(np.arange(S)+.5)/S*F); n1,n2,n3=fbx(X,Y,1.3,4),fbx(X,Y,6,5),fbx(X,Y,50,4); H=.05*(n1-.5)+.030*(n2-.5)+.008*(n3-.5); C=(rgb(.070,.050,.034)*(.55+.9*n3)[...,None]*(.8+.4*n1)[...,None]).astype(np.float32); R=np.full_like(H,.9)
for k in range(34):
    cx,cy,an=rng.uniform(.3,F-.3),rng.uniform(.3,F-.3),rng.uniform(0,6.3); u=(X-cx)*np.cos(an)+(Y-cy)*np.sin(an); v=-(X-cx)*np.sin(an)+(Y-cy)*np.cos(an); wd=.050+.010*np.sin(v*16+1); so=ss(.004,-.004,np.abs(u)-wd)*ss(.004,-.004,np.abs(v+.0)-.145)*(1-.8*ss(.012,.0,np.abs(v+.055)-.008)); lug=.5+.5*np.sign(np.sin((np.abs(u)*1.0+v)*2*np.pi/.022)); H=H-so*(.013+.006*lug)*rng.uniform(.4,1); H+=.010*np.exp(-((np.maximum(np.abs(u)/wd,np.abs(v)/.145)-1.12)/.10)**2)*(np.abs(v)<.18)
lo=ss(.0,-.022,gf(H,10)); ice=lo*ss(.4,.6,n2+.1); H=H*(1-ice*.9)+ice*(-.020); C=mixc(C,rgb(.060,.062,.062),ice*.8); R=R*(1-ice)+.16*ice
im=np.zeros((S,S,3),np.uint8); hm=np.zeros((S,S),np.uint8); px=S/F
for k in range(5200):
    x,y=rng.uniform(0,S,2); 
    if fb(np.array([[x/px,y/px,5.]]),1.8,3)[0]<rng.uniform(.38,.62): continue
    a=rng.uniform(0,6.3); l=rng.uniform(4,9); c=[(46,58,30),(70,62,36),(96,74,44),(34,46,24)][rng.integers(4)]; cv2.line(im,(int(x*16),int(y*16)),(int((x+math.cos(a)*l)*16),int((y+math.sin(a)*l)*16)),c,1,cv2.LINE_AA,4); cv2.line(hm,(int(x*16),int(y*16)),(int((x+math.cos(a)*l)*16),int((y+math.sin(a)*l)*16)),255,1,cv2.LINE_AA,4)
for k in range(24):
    x,y=rng.normal(S*.56,S*.17),rng.normal(S*.30,S*.12); a=rng.uniform(0,6.3); l=63*.001*px*.5; cv2.line(im,(int(x*16),int(y*16)),(int((x+math.cos(a)*l*2)*16),int((y+math.sin(a)*l*2)*16)),(108,84,46),3,cv2.LINE_AA,4); cv2.line(hm,(int(x*16),int(y*16)),(int((x+math.cos(a)*l*2)*16),int((y+math.sin(a)*l*2)*16)),255,3,cv2.LINE_AA,4)
m=hm.astype(np.float32)/255; lin=(im.astype(np.float32)/255)**2.2; C=C*(1-m[...,None])+lin*np.clip(m*1.2,0,1)[...,None]*(m[...,None]>0); H+=.004*m; br=(im[...,0]>120)*m; R=R*(1-br)+.35*br
ao=1-.7*np.clip((gf(H,9)-H)/.018,0,1); floor=out(C*(.45+.55*ao)[...,None],H,R,ao,'f',(F/S,F/S))
# ---- the spoil: frozen clods with snow blown between them, 2 m square and good for joining up
F2=2.0; X,Y=np.meshgrid((np.arange(S)+.5)/S*F2,(np.arange(S)+.5)/S*F2); a,b=X/F2*2*np.pi,Y/F2*2*np.pi; r=F2/(2*np.pi); 
p4=np.stack([X+9,Y+4,np.full_like(X,2.)],-1); n1,n2,n3=fb(p4,2.2,4),fb(p4,9,5),fb(p4,55,4); H=np.zeros_like(X)
for s_,h_ in((7,.070),(15,.045),(34,.020),(70,.009)): f1,f2,idd=cells(p4+ (n2-.5)[...,None]*.05,s_); H=np.maximum(H,h_*(.45+.55*idd)*ss(1.05,.30,f1)*ss(.0,.22,f2-f1))
H+=.012*(n2-.5)+.005*(n3-.5); C=mixc(np.broadcast_to(rgb(.062,.044,.030),(*H.shape,3)).astype(np.float32),rgb(.110,.078,.048),ss(.45,.65,n1*.5+n2*.5))*(.40+1.2*n3)[...,None]; ao=1-.8*np.clip((gf(H,9,mode='wrap')-H)/.022,0,1); C=C*(.35+.65*ao)[...,None]; sn=ss(.62,.74,n2*.6+n3*.4)*ss(.3,.6,n1)*ss(.45,.8,ao); C=mixc(C,rgb(.50,.54,.60),sn*.55); R=np.full_like(H,.94); spoil=out(C,H,R,ao,'s',(F2/S,F2/S))
A=[np.concatenate([w,np.concatenate([f,s],1)],0) for w,f,s in zip(wall,floor,spoil)]; sr=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
for a,k,q in((sr(A[0]),'',84),(A[1],'_n',86),(cv2.resize(A[2].astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA),'_o',80)): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(A_+f'prop_dig{k}.webp',quality=q,method=6)
