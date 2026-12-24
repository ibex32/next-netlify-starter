import numpy as np,cv2,sys; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
z=np.load('/tmp/glove_bake.npz'); B,M=z['B'],z['M']; X=dict(np.load('/tmp/glove_ax.npz')); T=B.shape[0]; A_='/home/claude/trench/site/art/'; rng=np.random.default_rng(2)
i=edt(~M,return_distances=False,return_indices=True); B=B[i[0],i[1]]     # run the edges out so nothing bleeds
P,N,sl,t,th=B[...,:3],B[...,3:6],B[...,6]>.5,B[...,7],B[...,8]; N=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6); e,ax,L,F0,N0,W0=X['e'],X['ax'],float(X['L']),X['F0'],X['N0'],X['W0']
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
sys.path.insert(0,'/home/claude/trench/guns'); from cnoise import fbm as fb,cells
n1,n2,n3=fb(P,45),fb(P,150),fb(P,420,2); u_,v_,d_=P@F0,P@W0,P@N0; pal=N@N0; ta=(P-e)@ax
# ---- knit: columns of little Vs, seen square-on from the back and from the side
def knit(x,y,w=.0030,h=.0023):
    x=x/w; c=np.floor(x); f=x-c-.5; r=y/h+np.abs(f)*1.15; q=r-np.floor(r)-.5; return np.sqrt(np.clip(1-(q/.56)**2,0,1))*np.clip(1-(np.abs(np.abs(f)-.24)/.30)**2,0,1)
wob=(n2-.5)*.0010; kb=knit(v_+wob,u_+wob*.7); ks=knit(d_+wob,u_+wob*.7); bw=ss(.35,.62,np.abs(pal)); K=kb*bw+ks*(1-bw)
rib=np.cos(np.arctan2(P@X['y_']-e@X['y_'],P@X['x_']-e@X['x_'])*34)*.5+.5; cuff=1-ss(L-.012,L-.002,ta); K=K*(1-cuff)+cuff*(rib**.7*.75+.25*knit(np.arctan2((P-e)@X['y_'],(P-e)@X['x_'])*.030,ta,.0030,.0020))
fz=fb(P,900,2)
# ---- the leather: palm, the inside of the fingers, the thumb
edge=(pal-.16+(n1-.5)*.05)*np.clip((ta-(L+.002))/.004,-9,9).clip(-1,1); LE=ss(-.03,.03,np.where(ta<L+.002,-1,pal-.16)); rim=np.exp(-((pal-.24)/.055)**2)*(ta>L+.002); st=((np.floor((u_+v_*.5)/.0021)%2)<1)*np.exp(-((pal-.27)/.022)**2)*(ta>L+.004)
Pc=np.stack([u_*.55,v_*1.25,d_],-1); f1,f2,_=cells(Pc+(n2-.5)[...,None]*.004,420); g1,g2,_=cells(Pc+(n2-.5)[...,None]*.006,150); cr=np.clip(.55*(1-ss(0,.10,f2-f1))+.9*(1-ss(0,.07,g2-g1))*ss(.42,.62,fb(P,55,2)),0,1); grain=fb(P,1500,2); wear=ss(.50,.68,fb(P,60,4)); grime=ss(.45,.7,fb(P,38,3))
H_l=.0009+.0004*rim-.00030*cr*(1-rim)+.0004*(n2-.5)+.00022*grain-.0005*np.exp(-((pal-.16)/.03)**2)+.0004*st; H_w=.0008*K+.00012*fz
wool=np.stack([.128+.05*n1,.112+.04*n1,.058+.02*n1],-1)*(.42+.72*K)[...,None]*(.86+.28*fz)[...,None]
lea=np.array([.098,.050,.021])*(.62+.75*n1)[...,None]; lea=lea*(1-.45*cr[...,None]); lea=lea*(1-wear[...,None]*.55)+np.array([.200,.118,.056])*wear[...,None]*.55; lea=lea*(1-grime[...,None]*.6)+np.array([.024,.016,.010])*grime[...,None]*.6; lea=lea*(1-st[...,None]*.6)+np.array([.30,.25,.15])*st[...,None]*.6
mud=ss(.56,.74,fb(P,28,4))*(.35+.65*ss(.02,.09,(P-(e+ax*L))@F0)); wool=wool*(1-.7*mud[...,None])+np.array([.070,.050,.033])*.7*mud[...,None]
sn=ss(.52,.80,fb(P,95,4))*(1-LE)*ss(.1,.7,-pal)*K**2; wool=wool*(1-.20*sn[...,None])+np.array([.55,.58,.62])*.20*sn[...,None]
gc=wool*(1-LE[...,None])+lea*LE[...,None]; gh=H_w*(1-LE)+H_l*LE; gr=.96*(1-LE)+LE*(.66-.18*wear+.15*cr)
# ---- the sleeve: windproof cotton, sewn cuff, one button, creases that catch the light
arc=th*.052; tw=np.sin((arc+t)*2*np.pi/.0011)*.5+.5; cs=np.stack([np.cos(th)*.05,np.sin(th)*.05,t],-1); wr=0
for k in range(3): q=cs*[1,1,1.6+.5*k]+k*3; wr=wr+(1-np.abs(fb(q,[34,70,135][k],3)-.5)*2)**5*[1.,.45,.2][k]
cu=L-.047; seam=np.exp(-((t-cu)/.0011)**2); lip=np.exp(-((t-(L-.021))/.0016)**2); s1=lambda c,w=.00045:np.exp(-((t-c)/w)**2)*((np.floor(arc/.0019)%2)<1); stc=s1(cu+.0032)+s1(cu-.0030)+s1(L-.0245); us=np.exp(-(np.angle(np.exp(1j*(th-4.4)))*.05/.0011)**2)
da=np.angle(np.exp(1j*(th-1.1)))*.05; dt=t-(L-.034); br=np.hypot(da,dt); but=ss(.0076,.0068,br); hole=sum(np.exp(-((da-a)**2+(dt-b)**2)/.0007**2) for a in(-.0014,.0014) for b in(-.0014,.0014)); tab=(ss(.021,.0195,np.abs(da+.010))*ss(.0115,.0105,np.abs(dt)))*(t>cu)
sh=.00016*tw+.00025*fb(cs,1500,2)+.0007*gf(wr,1.6)*np.clip((L-.05-t)/.02,.25,1)-.0008*seam+.0004*lip-.0003*np.clip(stc,0,1)-.0006*us+.0005*tab*(1-but)+but*(.0016-.0008*hole-.0005*ss(.0045,.006,br))
pn=fb(cs,26,4); hi=ss(.5,1.3,wr)*.35; rg=X['rr'][:, :-1]; from scipy.ndimage import map_coordinates as mc; dv_=(gf(rg,[2.2,3.2],mode=['nearest','wrap'])-rg); ti=np.interp(t,X['TT'][:-2],np.arange(len(X['TT'])-2)); fc=mc(np.pad(dv_,((0,0),(0,2)),mode='wrap'),[ti,th/(2*np.pi)*rg.shape[1]],order=1,mode='nearest'); low=np.clip(fc/.0030,0,1); high=np.clip(-fc/.0030,0,1); wv=fb(cs,1500,2); sc=np.array([.118,.098,.050])*(.62+.75*pn)[...,None]*(.70+.6*wv)[...,None]*(1-.62*low+.42*high)[...,None]*(.90+.14*tw)[...,None]; sc=sc*(1+.30*hi[...,None]); worn=ss(L-.030,L-.020,t)*ss(.4,.65,fb(cs,90,3)); sc=sc*(1-.35*worn[...,None])+np.array([.30,.28,.20])*.35*worn[...,None]
sm=ss(.50,.72,fb(cs+5,20,4))*ss(.05,.2,t); sc=sc*(1-.62*sm[...,None])+np.array([.078,.056,.036])*.62*sm[...,None]; sc=sc*(1-.45*np.clip(seam+us+.6*stc,0,1)[...,None]); sc=sc*(1-but[...,None])+np.array([.045,.036,.024])*(1-.6*hole)[...,None]*but[...,None]
ins=(B[...,7]<L-.0215)*(th*0) 
C=np.where(sl[...,None],sc,gc); Hh=np.where(sl,sh,gh); Rr=np.where(sl,.93-.35*but,gr)
# height to normals, by the true size of each texel
def dl(a,axis): return np.stack([np.gradient(a[...,k],axis=axis) for k in range(a.shape[2])],-1)
PP=P; du=np.linalg.norm(dl(PP,1),axis=2); dv=np.linalg.norm(dl(PP,0),axis=2); md=np.median(du[M]); du=np.clip(du,md*.3,md*4); dv=np.clip(dv,md*.3,md*4); print('mm per texel',md*1000)
inn=cv2.erode(M.astype(np.uint8),np.ones((3,3)))>0; hx=np.gradient(Hh,axis=1)/du; hy=np.gradient(Hh,axis=0)/dv; hx,hy=[np.where(inn,np.clip(a,-1.6,1.6),0) for a in(hx,hy)]
nz=1/np.sqrt(1+hx**2+hy**2); NM=np.stack([-hx*nz,-hy*nz,nz],-1)
# shade the folds a little: low places dark
cav=np.clip((gf(Hh,9)-Hh)/.0011,0,1)*M; aoS=1-.55*cav; aoS*=np.where(sl,1-.55*np.clip((L-.0215-t)*0,0,1),1); aoS=np.where(~sl,aoS*(.35+.65*ss(L-.040,L-.024,ta)),aoS)   # dark where the wrist goes up the sleeve
C=C*(.55+.45*aoS)[...,None]
np.savez_compressed('/tmp/glove_h.npz',H=Hh.astype(np.float32)); srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
out=lambda a,f,q=88:Image.fromarray((np.clip(a[::-1],0,1)*255+.5).astype(np.uint8)).save(A_+f,quality=q,method=6)
FLIP=-1 if '--ydown' in sys.argv else 1
out(srgb(C),'gun_hand.webp',86); out(np.stack([NM[...,0]*.5+.5,NM[...,1]*FLIP*.5+.5,NM[...,2]*.5+.5],-1),'gun_hand_n.webp',88); o=np.stack([aoS,Rr,np.zeros_like(Rr)],-1); out(cv2.resize(o,(T//2,T//2),interpolation=cv2.INTER_AREA),'gun_hand_o.webp',84)
