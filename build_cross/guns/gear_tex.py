import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *; import json; rng_=lambda n:np.zeros(n)
D=load('gear'); P,N,mi,pi,ao,ed,M=[D[k] for k in('P','N','mi','pi','ao','edge','M')]; MT=['wood','karton','rope','od','handle','wool','tin','web','brass','needle']; I=lambda n:mi==MT.index(n); x,y,z=P[...,0],P[...,1],P[...,2]; Pn=P+pi[...,None]*2.; rgb=lambda *a:np.array(a,np.float32)
n1,n2,n3,n4=fb(Pn,4,5),fb(Pn,22,5),fb(Pn,110,4),fb(Pn,600,3); C=np.zeros(P.shape,np.float32); H=np.zeros(M.shape,np.float32); R_=np.full(M.shape,.8,np.float32); Me=np.zeros(M.shape,np.float32)
def lay(m,c,r=None,me=None):
    global C,R_,Me
    m=np.clip(m,0,1); C=mixc(C,c,m); 
    if r is not None: R_=R_*(1-m)+r*m
    if me is not None: Me=Me*(1-m)+me*m
g=fb(Pn*np.array([.06,1,1]),210,4); lay(I('wood')*1.,rgb(.215,.155,.088)*(.45+1.0*g)[...,None]*(.75+.5*n1)[...,None],.9); H+=I('wood')*.0008*(g-.5); lay(I('wood')*ss(.55,.75,n2)*.5,rgb(.075,.052,.032))
for s in(1,-1): f=I('wood')&(N[...,2]*s>.7)&(np.abs(np.abs(z)-.15)<.012); lay(f*put(stencil('U.S. ARMY FIELD RATION K',.026),x*s,y-.19)*.85*ss(.3,.5,n4),rgb(.02,.02,.018)); lay(f*put(stencil('36 RATIONS   WT. 43',.020),x*s,y-.14)*.85*ss(.3,.5,n4),rgb(.02,.02,.018))
lay(I('karton')*1.,rgb(.235,.180,.105)*(.7+.5*n2)[...,None],.85); lay(I('karton')*(np.abs(N[...,1])>.6)*ss(.55,.6,fb(Pn*np.array([1,1,3.]),70,2)),rgb(.05,.06,.075)); lay(I('rope')*1.,rgb(.20,.15,.085),.95)
od=I('od'); lay(od*1.,rgb(.086,.080,.043)*(.65+.65*n1+.2*n2)[...,None],.58); ch=od*np.clip(ss(.0,.2,(.0024*(.3+1.4*n3)-ed)/.0024*ss(.3,.6,n2)),0,1); lay(ch,rgb(.16,.15,.14),.42,.8); bl=od&(pi==1)&(y<-.06); lay(bl*ss(-.06,-.13,y+(n2-.5)*.05),rgb(.20,.19,.175)*(.6+.6*n3)[...,None],.38,.85); lay(bl*ss(.45,.7,n2)*.7,rgb(.075,.052,.034),.95,.0); lay(od*ss(.55,.75,n3*.5+n2*.5)*.45,rgb(.13,.055,.024),.9,.0)
f=od&(pi==2)&(np.abs(N[...,0])>.7); lay(f*put(stencil('CAL .30',.036),z*np.sign(N[...,0])*-1,y-.115)*.9*ss(.3,.5,n4),rgb(.48,.38,.06),.7,0); lay(f*put(stencil('BALL M2  250 RDS',.022),z*np.sign(N[...,0])*-1,y-.075)*.9*ss(.3,.5,n4),rgb(.48,.38,.06),.7,0)
lay(I('handle')*1.,rgb(.150,.098,.052)*(.55+.8*fb(Pn*np.array([1,.05,1]),420,3))[...,None],.6); lay(I('handle')*(pi==5),rgb(.060,.040,.024)*(.7+.6*n3)[...,None],.9)
wl=I('wool'); wv=fb(Pn,900,2); lay(wl*1.,rgb(.118,.098,.052)*(.55+.6*n1+.25*wv)[...,None],.97); H+=wl*(.0008*(wv-.5)+.003*(n2-.5)); band=ss(.045,.040,np.abs(np.abs(x)-.44)); lay(wl*band*.55,rgb(.045,.036,.020)); lay(wl*ss(.52,.7,n2)*.45,rgb(.060,.045,.029)); f=wl&(N[...,1]>.4); lay(f*put(stencil('U S',.17),x,-(z-.12))*.8*ss(.35,.55,n4*.5+n2*.5),rgb(.030,.026,.016))
tn=I('tin'); lay(tn*1.,rgb(.33,.33,.32)*(.6+.6*n2)[...,None],.36,.9); inn=tn&(((np.hypot(x,z)<.0645)|(np.hypot(x+.17,z-.04)<.0475))&(y<.08)); lay(inn*ss(.35,.6,n2)*.75,rgb(.035,.026,.018),.7,.1); lay(tn*ss(.020,.0,y)*ss(.3,.6,n3)*.8,rgb(.018,.016,.015),.9,.0); lay(inn*(y<.012)*ss(.4,.5,n1),rgb(.075,.045,.022),.25,0)
wb=I('web'); wq=np.sin(x*2*np.pi/.0016)*np.sin(z*2*np.pi/.0016); lay(wb*1.,rgb(.165,.150,.088)*(.6+.6*n2)[...,None]*(.9+.12*wq)[...,None],.95); H+=wb*.0002*wq; br=I('brass'); lay(br*1.,rgb(.42,.28,.095)*(.7+.5*n3)[...,None],.32,.9); lay(br*(z<-.275),rgb(.34,.14,.07),.35,.9)
nd=I('needle'); lay(nd*1.,rgb(.040,.066,.030)*(.45+1.1*n2)[...,None],.75); lay(nd*ss(.6,.8,n3),rgb(.095,.085,.036))
T_=np.load('/tmp/twigs.npy'); al=np.ones(M.shape,np.float32); k=np.argwhere(nd); dd,jj=cKDTree(T_[:,:3]).query(P[nd],workers=-1); q_=T_[jj]; sp=((q_[:,3]-dd*.75+rng_(len(dd))*0)/.0058)%1; a_=((np.abs(sp-.5)<.30)&(dd<q_[:,4]*(.72+.30*n4[nd])))|(dd<.0032); al[nd]=a_; C[nd]*=(.55+.75*np.clip(dd/q_[:,4],0,1))[:,None]
C*=(.25+.75*ao)[...,None]; lay(ss(.35,.9,N[...,1])*ss(.55,.75,n2*.6+n1*.4)*.35*(~nd)*(~tn),rgb(.62,.66,.72),.95,0); lay(ss(.52,.75,fb(Pn+4,9,4))*.40*(~nd),rgb(.070,.050,.033),.95,0)
save('gear',D,C,H,np.clip(R_,.05,1),Me,alpha=al); json.dump(mesh('gear',D,30000),open('/tmp/gear.json','w'))
