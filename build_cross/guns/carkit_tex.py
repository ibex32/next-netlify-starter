import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *; import json
D=load('carkit'); P,N,mi,ao,ed,M=[D[k] for k in('P','N','mi','ao','edge','M')]; MT=['panzer','can','dark','glass','white','cable','wood','canvas','wool','strap','plate']; I=lambda n:(mi==MT.index(n)).astype(np.float32); x,y,z=P[...,0],P[...,1],P[...,2]; rgb=lambda *a:np.array(a,np.float32); n1,n2,n3,n4=fb(P,3,5),fb(P,12,5),fb(P,55,4),fb(P,240,3); C=np.zeros(P.shape,np.float32); H=.0010*(n4-.5); R_=np.full(M.shape,.8,np.float32); Me=np.zeros(M.shape,np.float32)
def lay(m,c,r=None,me=None):
    global C,R_,Me
    m=np.clip(m,0,1); C=mixc(C,c,m); 
    if r is not None: R_=R_*(1-m)+r*m
    if me is not None: Me=Me*(1-m)+me*m
pz=I('panzer'); lay(pz,rgb(.105,.105,.082)*(.6+.8*n1)[...,None],.6,.1); br=fb(P*np.array([1,.22,1]),30,4); lay(pz*ss(.40,.56,n1*.5+br*.5)*ss(.8,1.1,y)*.65,rgb(.40,.41,.40)*(.75+.4*br)[...,None],.9,0)
lay(I('can'),rgb(.115,.098,.052)*(.6+.8*n2)[...,None],.55,.05); metal=np.clip(pz+I('can'),0,1); lay(metal*ss(0,.2,(.007*(.3+1.4*n3)-ed)/.007*ss(.32,.6,n2)),rgb(.075,.045,.030),.6,.4); lay(metal*ss(.55,.78,fb(P*np.array([1,.07,1]),42,3))*.5*(np.abs(N[...,1])<.7),rgb(.105,.046,.020),.9)
lay(I('dark'),rgb(.022,.021,.020)*(.7+.7*n2)[...,None],.6,.4); lay(I('dark')*ss(.45,.7,n3)*.6,rgb(.09,.042,.02),.9,0); lay(I('glass'),rgb(.10,.12,.13),.12,.2); lay(I('white'),rgb(.45,.45,.42),.6)
cb=I('cable'); tw=np.sin(z*2*np.pi/.030+np.arctan2(y-.985,x)*1.0)*.5+.5; lay(cb,rgb(.055,.048,.040)*(.35+1.1*tw)[...,None],.6,.4); H+=cb*.004*tw; g=fb(P*np.array([.1,1,.1]),160,4); lay(I('wood'),rgb(.170,.115,.062)*(.45+.95*g)[...,None],.85)
cv=np.clip(I('canvas')+I('wool')+I('strap'),0,1); f=fb(P*np.array([.35,1,1]),24,4); lay(I('canvas'),rgb(.105,.098,.066)*(.5+.9*f)[...,None],.95); lay(I('wool'),rgb(.095,.092,.088)*(.55+.8*f)[...,None],.97); lay(I('strap'),rgb(.075,.045,.022),.7); H+=np.clip(I('canvas')+I('wool'),0,1)*.012*(f-.5)
pl=I('plate'); lay(pl,rgb(.55,.55,.52),.6); lay(pl*(N[...,2]>.7)*put(stencil('WH 324817',.052),x,y-.735),rgb(.012,.012,.012))
md=ss(1.05,.55,y+(n2-.5)*.6)*(.35+.65*ss(.3,.55,n3)); lay(md*.85,rgb(.080,.055,.034)*(.55+.9*n3)[...,None],.95,0); H+=.003*md*n3; C*=(.32+.68*ao)[...,None]
sn=ss(.45,.85,N[...,1]+(n2-.5)*.5)*ss(.35,.65,ao+(n3-.5)*.2)*(1-I('glass')); lay(sn,rgb(.74,.79,.86)*(.92+.1*n3)[...,None],.93,0); wd=ss(.52,.74,n2*.55+n3*.45)*.35*(ao>.45); lay(wd,rgb(.66,.71,.78),.93,0); H+=.004*gf(sn.astype(np.float32),2)
save('carkit',D,C,H,np.clip(R_,.05,1),Me,osize=1); json.dump(mesh('carkit',D,9000),open('/tmp/carkit.json','w'))
