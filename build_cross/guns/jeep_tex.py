import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *
D=load('jeep'); P,N,mi,pi,ao,ed,M=[D[k] for k in('P','N','mi','pi','ao','edge','M')]; MT=['od','steel','black','canvas','plank','strap','glass','lamp','rubber','seat','dial']; I=lambda n:mi==MT.index(n); B0=pi==0; W=pi==1; x,y,z=P[...,0],P[...,1],P[...,2]; Pn=P+pi[...,None]*3.1
n1,n2,n3,n4=fb(Pn,1.4,5),fb(Pn,6,5),fb(Pn,30,4),fb(Pn,140,3); nx,ny,nz=N[...,0],N[...,1],N[...,2]; run=fb(Pn*np.array([1,.09,1]),24,4)
C=np.zeros(P.shape,np.float32); H=np.zeros(M.shape,np.float32); R_=np.full(M.shape,.8,np.float32); Me=np.zeros(M.shape,np.float32)
def lay(m,c,r=None,me=None):
    global C,R_,Me
    m=np.clip(m,0,1); C=mixc(C,c,m)
    if r is not None: R_=R_*(1-m)+r*m
    if me is not None: Me=Me*(1-m)+me*m
rgb=lambda *a:np.array(a,np.float32); g_=lambda a,b,q:rgb(*a)*(b+q)[...,None]
# ---- paint
paint=I('od'); lay(paint*1.,g_((.078,.073,.038),.70,.50*n1+.30*n2),.66); lay(paint*ss(.45,.78,n2)*.45,rgb(.128,.122,.072),.8); lay(paint*ss(.52,.8,run)*.45*(np.abs(ny)<.6),rgb(.036,.033,.018)); lay(paint*ss(.55,.75,fb(Pn,2.6,4))*.30,rgb(.098,.082,.040))
H+=I('od')*.0004*(n4-.5)
# ---- running gear and tracks: bare, burnt, rusted
st=I('steel'); lay(st*1.,g_((.040,.032,.026),.55,.9*n2),.75,.25); lay(st*ss(.36,.62,n2*.6+n3*.4)*.92,g_((.135,.058,.024),.50,1.0*n3),.93,.03); lay(st*ss(.62,.75,n3)*.5,rgb(.24,.105,.040),.95,0.); H+=.0016*(n3-.5)*st
rb=I('rubber'); lay(rb*1.,g_((.030,.028,.027),.6,.8*n2),.92); H+=rb*.0012*(n3-.5)
lay(I('dial')*1.,rgb(.018,.018,.018),.25)
lay(I('black')*1.,rgb(.006,.006,.006),.9); lay(I('lamp')*1.,rgb(.16,.02,.012),.35); gl=I('glass'); f1,f2,_=cells(P,14); lay(gl*1.,rgb(.05,.06,.062),.12); lay(gl*ss(.05,.0,f2-f1),rgb(.5,.53,.54),.5)
# ---- cloth, timber, net
wv=lambda s_:np.sin((x+z*.2)*TAU_/s_)*np.sin((y+z)*TAU_/s_); TAU_=2*np.pi
for nm,c in(('canvas',(.175,.152,.088)),('seat',(.130,.115,.066)),('strap',(.205,.185,.115))): q=I(nm); lay(q*1.,g_(c,.45,.75*n1+.45*n3),.96); H+=q*(.0009*wv(.006)+.004*(1-np.abs(fb(Pn*np.array([.6,1,1]),17,4)-.5)*2)**5)
pl=I('plank'); gr=fb(Pn*np.array([1,1,.06]),90,4); lay(pl*1.,g_((.190,.140,.080),.40,1.0*gr),.92); H+=pl*.0014*(gr-.5)
# ---- worn edges: bare steel, then rust round it
chip=paint*ss(.0,.16,(.014*(.25+1.5*n3)-ed)/.014*ss(.34,.60,n2)); spot=paint*ss(.70,.74,n3*.7+n4*.3)*ss(.45,.6,n1); ch=np.clip(chip+spot,0,1); halo=paint*np.clip(ss(.032,.0,ed)*ss(.42,.66,n2)*.6+gf(spot,3)*.8,0,1); lay(halo*.75,g_((.150,.062,.024),.6,.8*n3),.88); lay(ch,g_((.070,.050,.038),.7,.7*n4),.62,.35); H-=.0006*ch
walk=paint*(ny>.8)*ss(.45,.62,n2)*(y<.56)*B0; lay(walk*.45,rgb(.085,.070,.050),.7,.2)
streak=paint*ss(.56,.78,fb(Pn*np.array([1,.05,1]),36,3))*ss(.4,.6,fb(Pn,3,3))*(np.abs(ny)<.5); lay(streak*.6,rgb(.125,.052,.021),.88)
# ---- markings
wh=rgb(.56,.55,.49); scf=ss(.32,.52,n2*.45+n4*.55); hull=I('od')&B0
bon=hull&(ny>.8)&(y>.95)&(z>.46); hx_,hz_=x,z-.98; rr=np.hypot(hx_,hz_); lay(bon*star(hx_,-hz_*-1.,.20)*scf*.93,wh,.75); lay(bon*ss(.012,.006,np.abs(rr-.225))*(((np.arctan2(hx_,hz_)/TAU_*3)%1)>.06)*scf*.9,wh,.75)
for s in(1,-1):
    sd=hull&(nx*s>.85)&(np.abs(np.abs(x)-.743)<.012); lay(sd*star(-(z+.62+.0)*s,y-.60,.0001)*0,wh); lay(sd*(z<-.40)*put(stencil('20394817',.050),-(z+.95)*s,y-.865)*scf*.9,wh,.75); lay(hull&False,wh) if 0 else None
    hs=hull&(nx*s>.8)&(z>.5)&(z<1.44)&(np.abs(x)>.37)&(y>.78); lay(hs*put(stencil('U.S.A. 20394817-S',.052),-(z-.96)*s,y-.885)*scf*.9,wh,.75)
fr=hull&(nz>.6)&(z>1.5)&(y<.72); lay(fr*put(stencil('101AB',.085),(x+.47),y-.545)*scf*.92,wh,.75); lay(fr*put(stencil('502-I  27',.085),(x-.30),y-.56)*scf*.92,wh,.75)
bk=hull&(nz<-.8)&(z<-1.40); lay(bk*star(-(x+.30)*0+9,y,.1)*0,wh); lay(bk*put(stencil('101AB',.07),-(x-.12),y-.60)*scf*.9,wh,.75)
def hole(cx,cy,cz,r,m):
    global H
    d=np.sqrt((x-cx)**2+(y-cy)**2+(z-cz)**2)+.010*(n3-.5); lay(m*ss(r*4.8,r*1.4,d)*.75,rgb(.130,.056,.024),.9); lay(m*ss(r*2.2,r*1.5,d),g_((.23,.20,.17),.7,.5*n4),.42,.8); lay(m*ss(r*1.12,r*.92,d),rgb(.003,.003,.003),1.,0.); H+=m*(.012*np.exp(-((d-r*1.25)/(r*.22))**2)-.02*ss(r*1.1,r*.8,d))
# ---- the mine: earth and splinters thrown up and back from the left front, the paint scorched off
bl=np.sqrt((x-.70)**2+(y-.15)**2+(z-1.05)**2); rng=np.random.default_rng(5); cand=np.argwhere(M&hull&(bl<1.35)&(ao>.35)&(((np.array([.70,.15,1.05])-P)*N).sum(-1)>0))
for a_ in cand[rng.choice(len(cand),46,False)]:
    p0=P[a_[0],a_[1]]; n0=N[a_[0],a_[1]]; d=np.linalg.norm(P-p0,axis=2)+.003*(n4-.5); r=rng.uniform(.004,.013); w=(np.abs((P-p0)@n0)<.012)*hull; lay(w*ss(r*4,r*1.3,d)*.7,rgb(.130,.056,.024),.9); lay(w*ss(r*2,r*1.5,d),rgb(.21,.19,.17),.42,.8); lay(w*ss(r*1.1,r*.85,d),rgb(.004,.004,.004),1.,0.)
fire=ss(1.05,.35,bl+(n2-.5)*.6+(n1-.5)*.35)*B0; lay(fire*(paint|I('steel'))*.85,g_((.105,.050,.027),.45,.95*n2),.95,.05); lay(fire*ss(.45,.62,n3*.6+n2*.4)*.6,rgb(.020,.017,.015),.97); spl_=ss(1.6,.6,bl)*ss(.52,.60,fb((P-np.array([.7,.15,1.05],np.float32))/np.maximum(bl,.2)[...,None],16,3))*B0; lay(spl_*.8,rgb(.050,.036,.026),.97)
# ---- mud below, then shade in the corners, then two days' snow
md=np.clip(ss(.85,.30,y+(n2-.5)*.7+(n1-.5)*.4)*B0+W*(.25+.6*ss(.35,.65,n2)),0,1)*(.30+.70*ss(.32,.58,n3)); lay(md*.82,g_((.088,.062,.040),.6,.8*n3),.97,0.); H+=.003*md*(n3-.35)
C*=(.26+.74*ao)[...,None]
up=ss(.40,.80,ny+(n2-.5)*.5); sn=up*ss(.32,.60,ao+(n3-.5)*.22)*B0*ss(.72,.44,n1*.40+.22+fire*.22); fw=ss(.54,.74,n2*.6+n3*.4)*ss(.15,.6,nx*.75+nz*.35+.12)*.36*(ao>.5)*B0*ss(.3,.6,n4); frost=W*ss(.50,.72,n3*.6+n2*.4)*.22
sm=np.clip(sn+fw+frost,0,1); lay(sm,g_((.60,.645,.715),.86,.22*n3),.86,0.); H+=.012*ss(.2,.9,sn)+.0012*sm*(n4-.5)
save('jeep',D,C,H,np.clip(R_,.05,1),Me)
import json; json.dump(mesh('jeep',D,15000),open('/tmp/jeep.json','w'))
