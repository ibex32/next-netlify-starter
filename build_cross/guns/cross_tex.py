import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *; import json
D=load('cross'); P,N,mi,ao,ed,M=[D[k] for k in('P','N','mi','ao','edge','M')]; x,y,z=P[...,0],P[...,1],P[...,2]; rgb=lambda *a:np.array(a,np.float32); n1,n2,n3,n4=fb(P,3,5),fb(P,14,5),fb(P,70,4),fb(P,300,3); st=mi==0
C=rgb(.215,.200,.165)*(.55+.55*n1+.35*n2)[...,None]*(.82+.36*n4)[...,None]; H=.0020*(n3-.5)+.0009*(n4-.5); f1,_,_=cells(P,85); pit=ss(.30,.12,f1)*ss(.45,.65,n2); H-=.0030*pit; C*=(1-.45*pit)[...,None]
run=ss(.48,.72,fb(P*np.array([1,.10,1]),24,4))*(np.abs(N[...,1])<.6); C=mixc(C,rgb(.055,.052,.045),run*.62); lay=lambda m,c:mixc(C,np.asarray(c),np.clip(m,0,1))
f1,f2,i_=cells(P*np.array([1,1.25,1])+(n3-.5)[...,None]*.03+(n2-.5)[...,None]*.05,30); li=ss(.40,.22,f1+(n4-.5)*.5+(n3-.5)*.5)*(i_>.52)*ss(.45,.60,fb(P,4.5,3)); C=mixc(C,rgb(.36,.37,.30)*(.8+.4*n4)[...,None],li*(i_<.86)*.6); C=mixc(C,rgb(.30,.20,.055)*(.7+.6*n4)[...,None],li*(i_>=.86)*.65); H+=.0010*li
mo=ss(.52,.70,fb(P,7,5)+.18*ss(.6,.0,y))*ss(-.3,.5,N[...,1]+.2)*ss(1.1,.1,y); C=mixc(C,rgb(.050,.062,.022)*(.6+.9*n3)[...,None],mo*.9); H+=.0025*mo*n3
fr=(N[...,2]>.75)&(np.abs(z-.29)<.06)&(y>.3)&(y<.9)
for s,h,yy in(('GELOBT SEI','.052',.74),('JESUS  CHRISTUS','.044',.665),('IN EWIGKEIT','.040',.60),('AMEN','.044',.535),('ANNO  1871','.050',.435)): t=fr*put(stencil(s,float(h),'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'),x,y-yy)*ss(.25,.45,n2*.5+n3*.5+.1); H-=.0045*t; C=mixc(C,rgb(.035,.032,.028),t*.75)
rng=np.random.default_rng(3); cand=np.argwhere(M&st&(ao>.6)&(y>.3)&(N[...,2]>.4))
for a in cand[rng.choice(len(cand),9,False)]: d=np.linalg.norm(P-P[a[0],a[1]],axis=2)*(1+.5*(n3-.5)); r=rng.uniform(.018,.040); C=mixc(C,rgb(.40,.385,.34)*(.8+.4*n4)[...,None],ss(r,r*.8,d)); H-=.010*ss(r,r*.2,d)
C=np.where((mi==1)[...,None],rgb(.05,.045,.035)*(.7+.6*n3)[...,None],C); C=mixc(C,rgb(.35,.30,.16),(mi==1)*put(stencil('INRI',.045,'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'),x,y-2.36)*.9)
C*=(.28+.72*ao)[...,None]; sp=ss(.45,.10,y+(n2-.5)*.3)*(np.abs(N[...,1])<.7)*ss(.35,.6,n3); C=mixc(C,rgb(.080,.056,.036),sp*.6); sn=ss(.42,.82,N[...,1]+(n2-.5)*.5)*ss(.3,.6,ao); C=mixc(C,rgb(.74,.79,.86)*(.92+.1*n3)[...,None],sn); wl=ss(.52,.72,n2*.55+n3*.45)*ss(.1,.6,N[...,0])*.45*(ao>.4); C=mixc(C,rgb(.62,.67,.74),wl); H+=.003*gf(sn,2)
save('cross',D,C.astype(np.float32),H,np.full(M.shape,.93)-.4*(mi==1),(mi==1)*.6); json.dump(mesh('cross',D,11000),open('/tmp/cross.json','w'))
