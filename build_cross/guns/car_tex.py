"""The armoured car keeps its shape and its picture. This lays a winter's campaign over the top of it."""
import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *; import json,subprocess
g=json.load(open('/home/claude/trench/guns/car.json')); B=lambda s,t:np.frombuffer(base64.b64decode(s),t); Q=B(g['p'],'<i2').reshape(-1,3)/g['scale']; Nn=B(g['n'],'i1').reshape(-1,3)/127.; U=B(g['u'],'<u2').reshape(-1,2)/65535.; I=B(g['i'],'<u2').astype(int).reshape(-1,3); pt=np.zeros(len(I)); [pt.__setitem__(slice(a//3,(a+n)//3),k) for k,(a,n) in enumerate(g['parts'])]
R=2048; vi=I.ravel(); at=np.c_[Q[vi],Nn[vi],np.repeat(pt,3)].astype(np.float32); o,m=raster(at,np.arange(len(vi)).reshape(-1,3),U[vi].reshape(-1,3,2)*R,R,R)[:2]; D_=o.reshape(R,R,-1); M=np.asarray(m).reshape(R,R)>0; ii=edt(~M,return_distances=False,return_indices=True); D_=D_[ii[0],ii[1]]; P,N,pi=D_[...,:3],D_[...,3:6],np.round(D_[...,6]); N=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6)
import os
for k in('','_n','_o'):
    if not os.path.exists(f'/tmp/car0{k}.png'): Image.open(A_+f'gun_car{k}.webp').convert('RGB').save(f'/tmp/car0{k}.png')
rd=lambda k:cv2.resize(np.asarray(Image.open(f'/tmp/car0{k}.png')).astype(np.float32)/255,(R,R),interpolation=cv2.INTER_CUBIC)[::-1]
s=rd(''); C=np.where(s<=.04045,s/12.92,((np.clip(s,0,1)+.055)/1.055)**2.4).astype(np.float32); orm=rd('_o'); ao,Rr,Me=[np.clip(orm[...,k],0,1).copy() for k in range(3)]; nm=rd('_n'); rgb=lambda *a:np.array(a,np.float32); x,y,z=P[...,0],P[...,1],P[...,2]; Pn=P+pi[...,None]*3.; n1,n2,n3,n4=fb(Pn,2.2,5),fb(Pn,9,5),fb(Pn,40,4),fb(Pn,170,3); H=np.zeros(M.shape,np.float32); wh=pi==2; ny=N[...,1]; body=~wh
C*=(.72+.5*n1+.15*(n4-.5))[...,None]
# whitewash slapped on with a broom, wearing back to the paint
br=fb(Pn*np.array([1,.22,1]),30,4); ww=body*ss(.40,.56,n1*.55+br*.45+.06*(y-1))*ss(.9,1.25,y+(n2-.5)*.5)*ss(.30,.48,n3*.4+n4*.25+n2*.35); C=mixc(C,rgb(.40,.41,.40)*(.75+.4*br)[...,None],ww*.62); Rr=Rr*(1-ww)+.9*ww; Me*=1-ww
# numbers, a cross on each side, and a tally
wt=rgb(.50,.50,.46); bk=rgb(.012,.012,.012)
for sd in(1,-1):
    f=body*(N[...,0]*sd>.45)*(np.abs(x)>.55)*(pi==0); u,v=-(z-.28)*sd,y-1.17; ar=lambda w,l:((np.abs(u)<w)&(np.abs(v)<l))|((np.abs(v)<w)&(np.abs(u)<l)); sc=ss(.30,.48,n2*.5+n4*.5); C=mixc(C,wt,f*(ar(.052,.150)&~ar(.030,.150))*sc*.95); C=mixc(C,bk,f*ar(.030,.150)*sc*.9)
# chips, rust and streaks
ch=body*ss(.66,.72,n3*.6+n4*.4)*ss(.42,.6,n2); C=mixc(C,rgb(.055,.034,.024),ch); st=body*ss(.55,.78,fb(Pn*np.array([1,.07,1]),42,3))*(np.abs(ny)<.75)*ss(.4,.6,n1); C=mixc(C,rgb(.105,.046,.020),st*.55); C=mixc(C,rgb(.03,.026,.02),body*ss(.55,.75,fb(Pn*np.array([1,.10,1]),18,4))*(np.abs(ny)<.75)*.35)
so=body*np.exp(-((z+1.9)/.35)**2)*ss(.4,.6,n2)*(np.abs(x)>.35); C=mixc(C,rgb(.02,.018,.016),so*.7)
# where it has been hit and nothing went through
rng=np.random.default_rng(9); cand=np.argwhere(M&(pi<2)&(ao>.5)&(np.abs(ny)<.8)&(y>.7))
for a in cand[rng.choice(len(cand),26,False)]: c=P[a[0],a[1]]; nn=N[a[0],a[1]]; d=np.linalg.norm(P-c,axis=2)+.006*(n4-.5); w=(np.abs((P-c)@nn)<.03)&(pi==pi[a[0],a[1]]); r=rng.uniform(.012,.024); C=mixc(C,rgb(.10,.045,.02),w*ss(r*3,r*1.2,d)*.6); C=mixc(C,rgb(.27,.26,.25),w*ss(r*1.25,r*.8,d)); Me=np.where(w&(d<r),.85,Me); Rr=np.where(w&(d<r),.35,Rr); H-=w*.006*ss(r,r*.2,d); H+=w*.003*np.exp(-((d-r*1.15)/(r*.25))**2)
# mud thrown up from below, caked in the arches, dried on the tyres
rr=np.hypot(y,z); md=np.where(wh,ss(.25,.60,n2*.6+n3*.4+.10*ss(.2,.45,rr)),ss(1.08,.50,y+(n2-.5)*.75+(n1-.5)*.5+.10*(1-np.exp(-((np.abs(z)-1.35)/.75)**2)))*(.35+.65*ss(.3,.55,n3))); C=mixc(C,rgb(.080,.055,.034)*(.55+.9*n3)[...,None],md*.92); Rr=Rr*(1-md)+.95*md; Me*=1-md; H+=.005*md*(n3-.3)
sp=body*ss(.70,.76,fb(Pn,34,3))*ss(1.5,.8,y); C=mixc(C,rgb(.085,.060,.038),sp*.85); H+=.002*sp
C*=(.40+.60*ao)[...,None]
# snow that has settled, and more packed on the side the wind came from
sn=body*ss(.45,.85,ny+(n2-.5)*.5)*ss(.35,.65,ao+(n3-.5)*.2)*ss(.40,.56,n1*.55+n2*.30+n3*.15); C=mixc(C,rgb(.74,.79,.86)*(.92+.1*n3)[...,None],sn); wd=body*ss(.52,.74,n2*.55+n3*.45)*ss(.1,.6,N[...,2]*.7-N[...,0]*.4)*.5*(ao>.45); C=mixc(C,rgb(.66,.71,.78),wd); k=np.clip(sn+wd,0,1); Rr=Rr*(1-k)+.93*k; Me*=1-k; H+=.006*gf(sn.astype(np.float32),2.5)
dl=lambda axx:np.linalg.norm(np.stack([np.gradient(P[...,k],axis=axx) for k in range(3)],-1),axis=2); du,dv=dl(1),dl(0); mq=np.median(du[M]); inn=cv2.erode(M.astype(np.uint8),np.ones((3,3)))>0; hx=np.where(inn,np.clip(np.gradient(H,axis=1)/np.clip(du,mq*.3,mq*4),-1.3,1.3),0); hy=np.where(inn,np.clip(np.gradient(H,axis=0)/np.clip(dv,mq*.3,mq*4),-1.3,1.3),0); print('mm per texel',mq*1000)
v=nm*2-1; keep=(1-.75*k)[...,None]; v=v*np.concatenate([keep,keep,np.ones_like(keep)],2); v[...,0]-=hx; v[...,1]-=hy; v/=np.linalg.norm(v,axis=2,keepdims=True)
sv=lambda a,f,q,sz=None:Image.fromarray((np.clip((a if sz is None else cv2.resize(a.astype(np.float32),(sz,sz),interpolation=cv2.INTER_AREA))[::-1],0,1)*255+.5).astype(np.uint8)).save(A_+f,quality=q,method=6)
sv(np.where(C<=.0031308,C*12.92,1.055*np.clip(C,0,1)**(1/2.4)-.055),'gun_car.webp',86); sv(v*.5+.5,'gun_car_n.webp',88); sv(np.stack([ao,Rr,Me],-1),'gun_car_o.webp',84,1024)
