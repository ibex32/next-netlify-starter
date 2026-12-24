import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *
D=load('truck'); P,N,mi,pi,ao,ed,M=[D[k] for k in('P','N','mi','pi','ao','edge','M')]; MT=['od','steel','black','glass','canvas','plank','seat','dial','rubber','lamp','crate']; I=lambda n:mi==MT.index(n); x,y,z=P[...,0],P[...,1],P[...,2]; W=pi==1; Pn=P+pi[...,None]*3.
n1,n2,n3,n4=fb(Pn,1.6,5),fb(Pn,7,5),fb(Pn,34,4),fb(Pn,160,3); ny=N[...,1]; run=fb(Pn*np.array([1,.10,1]),26,4)
C=np.zeros(P.shape,np.float32); H=np.zeros(M.shape,np.float32); R_=np.full(M.shape,.8,np.float32); Me=np.zeros(M.shape,np.float32)
def lay(m,c,r=None,me=None):
    global C,R_,Me
    m=np.clip(m,0,1); C=mixc(C,c,m); 
    if r is not None: R_=R_*(1-m)+r*m
    if me is not None: Me=Me*(1-m)+me*m
rgb=lambda *a:np.array(a,np.float32)
# ---- paint: olive drab gone chalky, chipped along its edges, bleeding rust
od=I('od'); lay(od*1.,rgb(.082,.075,.041)*(.72+.55*n1+.25*n2)[...,None],.62); lay(od*ss(.45,.75,n2)*.35,rgb(.125,.118,.070),.75); lay(od*ss(.55,.8,run)*.35,rgb(.040,.036,.020))
chip=od*ss(.0,.16,(.013*(.25+1.5*n3)-ed)/.013*ss(.35,.62,n2)); spot=od*ss(.69,.73,n3*.7+n4*.3)*ss(.45,.6,n1); ch=np.clip(chip+spot,0,1); halo=od*np.clip(ss(.030,.0,ed)*ss(.40,.65,n2)*.6+gf(spot,3)*.8,0,1)
lay(halo*.75,rgb(.150,.062,.024)*(.6+.8*n3)[...,None],.85); lay(ch,rgb(.060,.040,.030)*(.7+.7*n4)[...,None],.62,.35); H-=.0005*ch; H+=.0004*(n4-.5)*od; streak=od*ss(.55,.78,fb(Pn*np.array([1,.06,1]),40,3))*ss(.4,.6,fb(Pn,3,3))*(np.abs(ny)<.5); lay(streak*.55,rgb(.120,.050,.020),.85)
st=I('steel'); lay(st*1.,rgb(.030,.027,.024)*(.6+.9*n2)[...,None],.72,.3); lay(st*ss(.45,.7,n2)*.8,rgb(.110,.050,.022)*(.6+.8*n3)[...,None],.9,.05); H+=.0009*(n3-.5)*st
bk=I('black'); lay(bk*1.,rgb(.012,.012,.012),.55); lay(I('dial')*1.,rgb(.02,.02,.02),.25); lay(I('lamp')*1.,rgb(.16,.020,.012),.35)
gl=I('glass'); f1,f2,_=cells(P*np.array([1,1,1]),9); g1,g2,_=cells(P,38); cr=np.maximum(ss(.035,.0,f2-f1),ss(.05,.0,g2-g1)*ss(.45,.6,n1)); lamp=gl&(z>2.4); lay(gl*1.,rgb(.045,.055,.058),.10,.0); lay((gl*cr)*(~lamp),rgb(.50,.54,.55),.5); lay((gl*ss(.4,.75,n2))*.35,rgb(.30,.31,.31),.6); lay(lamp*1.,rgb(.30,.31,.30)*(.7+.5*n3)[...,None],.15,.1)
# ---- timber and cloth
pl=I('plank')|I('crate'); lie=np.abs(ny)>.7; gdir=np.where((I('plank')&(y>1.15)&(y<1.18))[...,None],np.array([1,1,.045]),np.array([1,1,.045])); stake=I('plank')&(np.abs(np.abs(x)-1.045)<.024); q=np.where(stake[...,None],Pn*np.array([1,.045,1]),Pn*gdir); gr=fb(q,95,4); gr2=fb(q,260,3); board=np.floor(x/.17)*I('plank')*(y<1.18)
lay(pl*1.,rgb(.115,.082,.048)*(.45+1.0*gr)[...,None]*(.85+.3*fb(np.stack([board,board,board],-1)*1.7+.5,1,1))[...,None],.88); lay(I('plank')*(y>1.18)*ss(.62,.40,gr*.5+n2*.6),rgb(.070,.066,.034)*(.7+.6*n2)[...,None],.75); lay(I('crate')*1.,rgb(.205,.150,.085)*(.5+.9*gr)[...,None],.9); H+=pl*(.0011*(gr-.5)+.0005*(gr2-.5)); gap=I('plank')*(y<1.18)*(y>1.1)*ss(.006,.002,np.abs((x/.17)%1-.5)*-.17+.085); lay(gap*.9,rgb(.012,.010,.008)); H-=.004*gap; lay(pl*ss(.68,.78,fb(q*.8,60,2))*.7,rgb(.030,.020,.012))
cv=I('canvas'); wv=(np.sin((x+z*.13)*2*np.pi/.0042)*np.sin((y*1.0+z)*2*np.pi/.0042)); crs=(1-np.abs(fb(P*np.array([.5,.16,1.3]),9,4)-.5)*2)**6; lay(cv*1.,rgb(.112,.095,.052)*(.42+.75*n1+.35*n3+.22*crs)[...,None],.95); lay(cv*np.exp(-((P[...,2]+1.24)/.004)**2),rgb(.03,.025,.015)); lay(cv*np.exp(-((P[...,2]+.42)/.004)**2),rgb(.03,.025,.015)); H+=cv*.010*crs; lay(cv*ss(.5,.72,fb(P*np.array([1,.35,1]),4,5))*.75,rgb(.045,.036,.021)); H+=cv*(.00022*wv+.0045*(fb(P,11,4)-.5)); lay(I('seat')*1.,rgb(.052,.036,.020)*(.6+.8*n2)[...,None],.7); H+=I('seat')*.002*(n3-.5)
# ---- the crates' stencils, read in each crate's own frame
for (cx,cy,cz,r),(a,b) in zip(((-.62,1.17,-.42,.05),(-.60,1.17,-.80,-.08),(-.62,1.41,-.55,.22),(.10,1.17,-.45,1.5),(.55,1.17,-1.35,.7),(-.35,1.17,-2.35,.4)),(('CAL .30 M2','BALL  1500 RDS'),('CAL .30 AP','LOT 22417'),('CAL .30 M2','8 RD CLIPS'),('GRENADES','HAND FRAG MK II'),('CAL .30 M2','BALL  1500 RDS'),('BELTED','CAL .30 M1919'))):
    lx=(x-cx)*math.cos(r)-(z-cz)*math.sin(r); lz=(x-cx)*math.sin(r)+(z-cz)*math.cos(r); ly=y-cy; box_=I('crate')&(np.abs(lx)<.26)&(np.abs(lz)<.20)&(ly>-.01)&(ly<.27)
    for s in(1,-1): fc=box_&(np.abs(lz-s*.16)<.02); lay(fc*put(stencil(a,.052),lx*s,ly-.145)*.9*ss(.3,.5,n4+.2),rgb(.018,.016,.014)); lay(fc*put(stencil(b,.026),lx*s,ly-.085)*.9*ss(.3,.5,n4+.2),rgb(.018,.016,.014))
# ---- white stars and numbers, scuffed
wh=rgb(.50,.49,.43); scf=ss(.30,.50,n2*.5+n4*.5)
for s in(1,-1):
    sd=od&(N[...,0]*s>.6); lay(sd*(np.abs(np.abs(x)-.86)<.04)*star(-(z-.56)*s,y-.80,.145)*scf*.9,wh,.7); lay(sd*(z>1.25)*(z<2.7)*(np.abs(x)<.66)*put(stencil('U.S.A. 4367219',.050),-(z-1.95)*s,y-1.405)*scf*.9,wh,.7)
    lay(sd*(np.abs(np.abs(x)-1.06)<.03)*(y<1.47)*put(stencil('T I R E  45',.030),-(z+.42)*s,y-1.20)*scf*.7,wh,.7)
fr=od&(N[...,2]>.7)&(z>2.95); lay(fr*put(stencil('101AB  506-I',.085),x-.55,y-.735)*scf*.9,wh,.7); lay(fr*put(stencil('HQ 14',.085),x+.72,y-.735)*scf*.9,wh,.7)
bk_=od&(N[...,2]<-.6)&(z<-3.3)&(y<1.2); lay(bk_*star(-x,y-.86,.17)*scf*.85,wh,.7)
# ---- hit by something: holes with bare lips
rng=np.random.default_rng(11); cand=np.argwhere(M&od&(~W)&(np.abs(N[...,0])>.75)&(y>.7)&(y<1.7)&(ao>.45)); cand2=np.argwhere(M&od&(~W)&(N[...,2]>.75)&(z>2.5)&(ao>.4))
for a in np.r_[cand[rng.choice(len(cand),34,False)],cand2[rng.choice(len(cand2),7,False)]]:
    d=np.linalg.norm(P-P[a[0],a[1]]+rng.normal(0,.0,3),axis=2)+.004*(n4-.5); r=rng.uniform(.007,.012); same=(P-P[a[0],a[1]])@N[a[0],a[1]]; w=np.abs(same)<.02; lay(w*ss(r*4.2,r*1.3,d)*.7,rgb(.130,.055,.022),.85); lay(w*ss(r*2.3,r*1.7,d),rgb(.21,.19,.17),.45,.8); lay(w*ss(r*1.15,r*.85,d),rgb(.004,.004,.004),1.,0.); H+=w*(.0016*np.exp(-((d-r*1.5)/(r*.45))**2)-.004*ss(r*1.15,r*.8,d))
# ---- wheels: lugs, a dished rim with six holes
rr=np.hypot(y,z); an=np.arctan2(y,z); rb=W&I('rubber'); lay(rb*1.,rgb(.022,.021,.020)*(.7+.6*n2)[...,None],.86); k=an/(2*np.pi)*30+np.sign(x)*.25+np.abs(x)*5.; lug=ss(.30,.36,np.abs(k%1-.5))*ss(.012,.018,np.abs(x))*ss(.415,.425,rr); H+=rb*(.012*lug+.002*np.exp(-((rr-.385)/.004)**2)+.0015*np.exp(-((rr-.33)/.003)**2)); lay(rb*(1-lug)*ss(.42,.44,rr)*.8,rgb(.050,.035,.022),.95)
rim=W&od; ha=np.abs(((an+np.pi/6)%(np.pi/3))-np.pi/6)*.175; hole=rim*ss(.036,.032,np.hypot(ha,(rr-.175)*1.0)); lay(hole,rgb(.004,.004,.004),1.); H-=.006*hole; lay(rim*ss(.40,.65,n2)*.45,rgb(.10,.048,.022),.9)
# ---- mud below, snow above
md=np.clip(ss(1.15,.45,y+(n2-.5)*.7+(n1-.5)*.5)*(~W)+W*(.30+.75*ss(.35,.65,n2)),0,1)*(.35+.65*ss(.30,.55,n3)); lay(md*(~cv)*.86,rgb(.082,.056,.034)*(.6+.8*n3)[...,None],.96,0.); H+=.0022*md*(n3-.35)*(~cv)
C*=(.30+.70*ao)[...,None]
up=ss(.35,.80,ny+(n2-.5)*.55); sn=up*ss(.30,.62,ao+(n3-.5)*.25)*(~W)*ss(.62,.40,n1*.35+.25+(y<.9)*.12-(cv)*.1); fw=ss(.52,.75,n2*.6+n3*.4)*ss(.15,.6,N[...,0]*.8+N[...,2]*.3+.15)*.34*(ao>.5)*(~W)*ss(.3,.6,n4); sm=np.clip(sn+fw,0,1); sm=np.where(I('canvas')&(y>2.0),np.maximum(sm,ss(.45,.8,ny)*ss(.25,.5,n2)*(ao>.4)),sm); lay(sm,rgb(.74,.79,.86)*(.90+.12*n3)[...,None],.92,0.); H+=.0030*gf(sn,2.)+.0010*sn*(n3-.5)
save('truck',D,C,H,np.clip(R_,.05,1),Me)
import json; json.dump(mesh('truck',D,9000),open('/tmp/truck.json','w'))
