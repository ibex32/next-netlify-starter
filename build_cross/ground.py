"""Paints the Crossroads ground once, from the map itself: what the snow is doing, where feet and wheels have been, what the trees have dropped.
art/ground.webp  R litter, G bare and wet, B old soot and thrown earth.   art/ground_n.webp  RG the lie of it, B shade.   art/litter.webp, art/road.webp  close-up surfaces."""
import json,numpy as np,cv2
from scipy.ndimage import gaussian_filter as gf, map_coordinates
D=json.load(open('/tmp/map.json')); A='/home/claude/trench/site/art/'; N=2048; W=140.; X0,Z0=-70.,-92.; P=W/N; rng=np.random.default_rng(1944)
zz,xx=np.mgrid[0:N,0:N].astype(np.float32); X=X0+(xx+.5)*P; Z=Z0+(zz+.5)*P
px=lambda x,z:((x-X0)/P,(z-Z0)/P)
def noise(m,s=0,sx=None):              # smooth noise with features about m metres across
    k=max(1,m/P); r=np.random.default_rng(s); n=max(4,int(N/k)+3); g=r.standard_normal((n,int(N/((sx or m)/P))+3 if sx else n)).astype(np.float32); return cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)
def fb(m,s): return noise(m,s)*.6+noise(m/2.1,s+1)*.3+noise(m/4.3,s+2)*.16
H=np.zeros((N,N),np.float32); L=np.zeros_like(H); M=np.zeros_like(H); B=np.zeros_like(H)
hg=np.array(D['h'],np.float32).reshape(D['S'],D['S'])
# wind out of the north-east: long low ridges across it, crust between
t=np.radians(38); U=X*np.cos(t)+Z*np.sin(t); V=-X*np.sin(t)+Z*np.cos(t); wob=fb(6,3)*1.1
H+=.030*np.sin((U+wob)*2.1+1.3*fb(4,9))*np.clip(.5+.7*fb(9,12),0,1.3)+.045*fb(3.2,20)+.012*fb(.7,30)+.10*fb(11,40)
def stamp(A_,x,z,r,f):                 # f(dx,dz) over a patch
    cx,cz=px(x,z); k=int(r/P)+2; i0,i1,j0,j1=max(0,int(cx)-k),min(N,int(cx)+k),max(0,int(cz)-k),min(N,int(cz)+k)
    if i0>=i1 or j0>=j1: return
    s=np.s_[j0:j1,i0:i1]; f(s,X[s]-x,Z[s]-z)
n1=fb(.9,50); n2=fb(.28,60); n3=fb(.11,70)
# ---- under the trees: a hollow round the foot, a drift trailing downwind, and everything the tree has let go
for x,z,k,s,low,own in D['trees']:
    big=k in(0,1,2); r=(1.75 if big else 1.0 if k in(3,4) else 1.25 if k==6 else .8)*s*rng.uniform(.75,1.25); ex=rng.uniform(.8,1.25); a=rng.uniform(0,3.1); amt=rng.uniform(.62,1.05)*(1 if big else .62 if k in(3,4) else .7)
    def f(q,dx,dz):
        u=dx*np.cos(a)+dz*np.sin(a); v=-dx*np.sin(a)+dz*np.cos(a); d=np.hypot(u*ex,v/ex); d0=np.hypot(dx,dz)
        L[q]=np.maximum(L[q],amt*np.clip(1.25-d/r+.42*n1[q]+.30*n2[q],0,1)*np.clip((r*1.5-d)/.5,0,1))
        fo=(.11 if big else .05 if not low else .025)*rng.uniform(.6,1.2); H[q]-=fo*np.exp(-((d0*(1+.28*n1[q]+.22*n2[q]))/.45)**2)*(1+.3*n2[q]); H[q]+=fo*.28*np.exp(-((d0-.8+.2*n1[q])/.3)**2)
        dn=dx*np.cos(t)+dz*np.sin(t); cr=-dx*np.sin(t)+dz*np.cos(t); H[q]+=(.11 if big else .06)*np.exp(-(cr/.38)**2)*np.clip(-dn/.5,0,1)*np.exp(np.minimum(0,dn+.4)/.9)
        B[q]=np.maximum(B[q],.0)
    stamp(None,x,z,r*1.6+1.,f)
# ---- walls: snow banked against the weather side, thin and dirty on the other
for x,z,w,h,d,ry,kind,low in D['walls']:
    if min(np.hypot(x-q[0],z-q[1]) for q in D['holes'])<2.6: continue
    c,s_=np.cos(ry),np.sin(ry)
    def f(q,dx,dz):
        u=dx*c-dz*s_; v=dx*s_+dz*c; e=np.clip((w+.35-abs(u))/.5,0,1); wd=(-np.sin(t)*c*0+1); H[q]+=.19*e*np.exp(-np.clip(v-d,0,9)/.42)*(v>0)*np.clip(1+.5*n1[q],0,2); H[q]-=.03*e*np.exp(-np.clip(-v-d,0,9)/.3)*(v<0); M[q]=np.maximum(M[q],.55*e*np.exp(-np.clip(-v-d,0,9)/.22)*(v<0)*np.clip(.7+.6*n2[q],0,1))
    stamp(None,x,z,w+1.6,f)
# ---- roads: distance along and across, to the nearest line
best=np.full((N,N),1e9,np.float32); al=np.zeros_like(best); ac=np.zeros_like(best); rid=np.zeros((N,N),np.int8)
for ri,Rd in enumerate(D['roads']):
    s0=0
    for (ax,az),(bx,bz) in zip(Rd[:-1],Rd[1:]):
        dx,dz=bx-ax,bz-az; l=np.hypot(dx,dz)
        if max(ax,bx)<X0-8 or min(ax,bx)>X0+W+8 or max(az,bz)<Z0-8 or min(az,bz)>Z0+W+8: s0+=l; continue
        i0,i1=[int(np.clip(v,0,N)) for v in(px(min(ax,bx)-7,0)[0],px(max(ax,bx)+7,0)[0])]; j0,j1=[int(np.clip(v,0,N)) for v in(px(0,min(az,bz)-7)[1],px(0,max(az,bz)+7)[1])]
        if i0>=i1 or j0>=j1: s0+=l; continue
        q=np.s_[j0:j1,i0:i1]; u=np.clip(((X[q]-ax)*dx+(Z[q]-az)*dz)/(l*l),0,1); ox=X[q]-ax-dx*u; oz=Z[q]-az-dz*u; d=np.hypot(ox,oz); sg=np.sign(ox*dz-oz*dx); m=d<best[q]; best[q]=np.where(m,d,best[q]); al[q]=np.where(m,s0+u*l,al[q]); ac[q]=np.where(m,d*sg,ac[q]); rid[q]=np.where(m,ri,rid[q]); s0+=l
road=np.clip((3.1-best+.5*n1)/.7,0,1); jd=np.hypot(X-3,Z+44); fade=np.clip((jd-5.5)/4,0,1)
def ruts(off,half,wid,dep,seed,wv):    # a pair of wheels that wander a little
    r=np.random.default_rng(seed); w=wv*np.sin(al*.11+r.uniform(0,6))+wv*.6*np.sin(al*.31+r.uniform(0,6)); o=np.zeros_like(H); wet=np.zeros_like(H)
    for sd in(-1,1):
        e=ac-(off+w+sd*half); g=np.exp(-(e/wid)**4); o-=dep*g; o+=dep*.45*np.exp(-((abs(e)-wid*1.45)/(wid*.42))**2); o+=g*.008*np.sin(al*24+np.sign(e)*abs(e)*22); wet+=g
    return o*fade*road,wet*fade*road
for a in((-.9,.88,.17,.085,1,.22),(.95,.88,.17,.07,2,.25),(.05,1.02,.24,.05,3,.55),(.35,.66,.12,.035,4,.7)): o,w=ruts(*a); H+=o; M=np.maximum(M,w*(1.0 if a[3]>.06 else .66))
H-=road*(.10+.0*H); H+=road*(.02*n2+.012*n3); 
# the snow left down the middle and along the edges of the road, and slush at the crossing
mid=np.exp(-((ac-.0)/.33)**2)*np.clip(.35+.9*fb(3.5,81),0,1)*fade; keep=road*mid; M=np.maximum(M,road*np.clip(.62+.38*n1-.75*mid,0,1)); M=np.maximum(M,np.clip((7.2-jd+1.2*n1)/2.2,0,1)*np.clip(.72+.3*n2,0,1))
for _ in range(9):                     # the crossing itself: turned over by everything that ever turned here
    a0=rng.uniform(0,6.28); R=rng.uniform(5,11); cx,cz=3+np.cos(a0)*R*.95,-44+np.sin(a0)*R*.95; d=abs(np.hypot(X-cx,Z-cz)-R); g=(np.exp(-((d-.85)/.16)**4)+0)*np.clip((8.5-jd)/2,0,1); H-=.05*g; M=np.maximum(M,g*.9)
# ---- feet: trodden ways between the holes, and single lines of prints through the wood
def print_(x,z,a,dep=.05,sz=1.):
    def f(q,dx,dz): u=(dx*np.cos(a)+dz*np.sin(a))/(.155*sz); v=(-dx*np.sin(a)+dz*np.cos(a))/(.062*sz); g=np.exp(-(u*u+v*v)**2); H[q]-=dep*g; H[q]+=dep*.35*np.exp(-((np.sqrt(u*u+v*v)-1.35)/.28)**2); B[q]=np.maximum(B[q],.18*g)
    stamp(None,x,z,.4,f)
def trail(pts,dep=.055,step=.74,sz=1.,wd=.13):
    pts=np.array(pts,float); seg=np.hypot(*np.diff(pts,axis=0).T); c=np.r_[0,np.cumsum(seg)]; s=0; k=0
    while s<c[-1]:
        x,z=np.interp(s,c,pts[:,0]),np.interp(s,c,pts[:,1]); x2,z2=np.interp(s+.3,c,pts[:,0]),np.interp(s+.3,c,pts[:,1]); a=np.arctan2(z2-z,x2-x); sd=wd*(1 if k%2 else -1); print_(x-np.sin(a)*sd+rng.normal(0,.03),z+np.cos(a)*sd+rng.normal(0,.03),a+rng.normal(0,.12),dep*rng.uniform(.7,1.2),sz); s+=step*rng.uniform(.85,1.12); k+=1
def way(a,b,w=1.2,n=5):
    n=max(3,int(np.hypot(a[0]-b[0],a[1]-b[1])/w)); u=np.linspace(0,1,n)[:,None]; q=np.array(a)*(1-u)+np.array(b)*u; q[1:-1]+=rng.normal(0,.35,(n-2,2)); return q
for q in D['paths']:
    if not isinstance(q,list): continue
    a,b=q[:2],q[2:]
    for _ in range(7): trail(way(a,b),.045)
    w=way(a,b); 
    for x,z in np.concatenate([np.linspace(w[i],w[i+1],7) for i in range(len(w)-1)]): stamp(None,x,z,1.1,lambda s,dx,dz:(M.__setitem__(s,np.maximum(M[s],.62*np.clip(1.05-np.hypot(dx,dz)/.62+.5*n2[s],0,1))),H.__setitem__(s,H[s]-.004*np.exp(-(np.hypot(dx,dz)/.4)**2))))
for a,b in(((-40,20),(-14,-20)),((36,24),(18,-22)),((-50,-20),(-20,-52)),((40,-70),(22,-45)),((22,-45),(8,-40)),((8,-40),(0,-9)),((-13,-52),(-2,-42)),((-30,38),(8,30)),((8,30),(4,18)),((52,-10),(34,14)),((-24,-66),(-13,-54)),((-22,-6),(-46,6)),((20,8),(44,30))):
    for _ in range(int(rng.integers(1,4))): trail(way(a,b,4.),.06)
for _ in range(9):                     # hare and fox, small and quick
    p=np.array([rng.uniform(-60,60),rng.uniform(-80,40)]); a=rng.uniform(0,6.28); L_=[p]
    for _ in range(14): a+=rng.normal(0,.35); L_.append(L_[-1]+np.array([np.cos(a),np.sin(a)])*2.2)
    trail(L_,.03,.42,.36,.04)
# ---- shell holes from before: filled with snow, blackened at the lip. And the odd fresh one
for i in range(26):
    x,z=rng.uniform(-62,62),rng.uniform(-86,42); r=rng.uniform(.6,1.35); old=rng.random()<.6
    if min(np.hypot(x-h[0],z-h[1]) for h in D['holes'])<4.5: continue
    def f(q,dx,dz): d=np.hypot(dx,dz)/r*(1+.12*n1[q]); H[q]-=(.16 if old else .26)*r*np.exp(-(d/.72)**4); H[q]+=.10*r*np.exp(-((d-1.12)/.24)**2); g=np.clip(1.5-d+.45*n1[q]+.35*n2[q],0,1)*np.clip((2.3-d),0,1); B[q]=np.maximum(B[q],g*(.45 if old else .95)); M[q]=np.maximum(M[q],0 if old else .85*np.clip(1.15-d+.3*n2[q],0,1))
    stamp(None,x,z,r*2.6,f)
    for _ in range(int(60*r)): a=rng.uniform(0,6.28); q=r*(1+rng.exponential(1.1)); cv2.circle(B,tuple(int(v) for v in px(x+np.cos(a)*q,z+np.sin(a)*q)),int(rng.integers(0,2)),float(rng.uniform(.4,.95)*(.6 if old else 1)),-1)
for h in D['holes']:                   # clods thrown out of our own
    for _ in range(260): a=rng.uniform(0,6.28); q=h[2]*(1.1+rng.exponential(.55)); cv2.circle(B,tuple(int(v) for v in px(h[0]+np.cos(a)*q,h[1]+np.sin(a)*q)),int(rng.integers(0,2)),float(rng.uniform(.4,1)),-1)
# single bits blown about everywhere in the wood
wood=cv2.resize((gf((cv2.resize(L,(256,256))>.2).astype(np.float32),7)),(N,N)); sp=(rng.random((N,N))<.012*np.clip(wood*2.2,0,1)); L=np.maximum(L,gf(sp.astype(np.float32),.6)*2.2*rng.uniform(.4,1,(N,N))); L=np.clip(L*(1-road),0,1)
gx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*P); gz=(np.roll(H,-1,0)-np.roll(H,1,0))/(2*P); sh=np.clip(.5+(H-gf(H,7))*5.5,0,1)
edge=np.clip(np.minimum.reduce([xx,N-1-xx,zz,N-1-zz])/90,0,1); L*=edge; M*=np.where(road>0,1,edge); B*=edge
c8=lambda v:(np.clip(v,0,1)*255+.5).astype(np.uint8)
cv2.imwrite(A+'ground.webp',np.dstack([c8(B),c8(M),c8(L)]),[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite(A+'groundn.webp',np.dstack([c8(.5+(sh-.5)*edge),c8(.5+gz*edge*.62),c8(.5+gx*edge*.62)]),[cv2.IMWRITE_WEBP_QUALITY,90])
# ---- what lies under a spruce, close up: 1.7 m of it, joining at the edges
S='/home/claude/dl/surf/'; T=1024; b=cv2.imread(S+'forrest_ground_03_d.jpg').astype(np.float32); g=b.mean(2,keepdims=True); im=np.clip(b*.18+g*np.array([.10,.13,.17]),0,255)
def dash(x,y,a,l,c,w=1):
    x1,y1=x+np.cos(a)*l,y+np.sin(a)*l
    for ox in(-T,0,T):
        for oy in(-T,0,T):
            if -40<x+ox<T+40 and -40<y+oy<T+40: cv2.line(im,(int((x+ox)*8),int((y+oy)*8)),(int((x1+ox)*8),int((y1+oy)*8)),c,w,cv2.LINE_AA,3)
im=im.copy(); C=[(38,62,96),(30,48,74),(52,84,122),(24,36,54),(64,98,136),(40,58,50),(20,28,40)]
for _ in range(26000): c=np.array(C[int(rng.integers(7))])*rng.uniform(.55,1.25); dash(*rng.uniform(0,T,2),rng.uniform(0,6.28),rng.uniform(5,13),tuple(float(v) for v in c))
for _ in range(120):
    x,y=rng.uniform(0,T,2); a=rng.uniform(0,6.28); l=rng.uniform(30,130); c=np.array((38,46,58))*rng.uniform(.6,1.5)
    for k in range(4): dash(x,y,a,l/4,tuple(float(v) for v in c),int(rng.integers(2,4))); x+=np.cos(a)*l/4; y+=np.sin(a)*l/4; a+=rng.normal(0,.25)
for _ in range(16):                    # cones
    x,y=rng.uniform(60,T-60,2); a=rng.uniform(0,180); cv2.ellipse(im,(int(x),int(y)),(int(rng.uniform(24,34)),9),a,0,360,(34,50,74),-1,cv2.LINE_AA)
    for k in range(26): u=rng.uniform(-28,28); v=rng.uniform(-7,7); ca,sa=np.cos(np.radians(a)),np.sin(np.radians(a)); cv2.circle(im,(int(x+u*ca-v*sa),int(y+u*sa+v*ca)),2,tuple(float(q) for q in np.array((52,76,106))*rng.uniform(.5,1.3)),-1,cv2.LINE_AA)
cv2.imwrite(A+'litter.webp',np.clip(im,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
r=cv2.resize(cv2.imread('/home/claude/forge/materials/mud-stony_c.webp'),(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32); g=r.mean(2,keepdims=True); r=np.clip((g*.7+r*.3)*np.array([.86,.93,1.0])*1.05,0,255); cv2.imwrite(A+'road.webp',r.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82])
rn=cv2.resize(cv2.imread('/home/claude/forge/materials/mud-stony_n.webp'),(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(A+'roadn.webp',rn,[cv2.IMWRITE_WEBP_QUALITY,86])
lt=np.clip(.62+gx*1.2-gz*.8,0,1)[...,None]; v=np.ones((N,N,3))*np.array([.86,.80,.77]); v=v*(1-L[...,None])+np.array([.10,.14,.20])*L[...,None]; v=v*(1-M[...,None]*.8)+np.array([.2,.24,.3])*M[...,None]*.8; v=v*(1-B[...,None]*.7); cv2.imwrite('/tmp/gr.jpg',cv2.resize(np.clip(v*lt*1.5,0,1)*255,(1200,1200),interpolation=cv2.INTER_AREA)); q=np.s_[1100:1500,800:1300]; cv2.imwrite('/tmp/gr2.jpg',cv2.resize(np.clip(v*lt*1.5,0,1)[q]*255,(1250,1000)))
import os; print([(f,os.path.getsize(A+f)//1024) for f in('ground.webp','groundn.webp','litter.webp','road.webp','roadn.webp')])
