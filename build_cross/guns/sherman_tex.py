import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *
D=load('sherman'); P,N,mi,pi,ao,ed,M=[D[k] for k in('P','N','mi','pi','ao','edge','M')]; MT=['od','steel','black','canvas','plank','strap','cast','glass','lamp','blanket','rubber','pad','gun','pack','net']; I=lambda n:mi==MT.index(n); B0=pi==0; W=pi==1; Lk=pi==2; x,y,z=P[...,0],P[...,1],P[...,2]; Pn=P+pi[...,None]*3.1
n1,n2,n3,n4=fb(Pn,1.4,5),fb(Pn,6,5),fb(Pn,30,4),fb(Pn,140,3); nx,ny,nz=N[...,0],N[...,1],N[...,2]; run=fb(Pn*np.array([1,.09,1]),24,4)
C=np.zeros(P.shape,np.float32); H=np.zeros(M.shape,np.float32); R_=np.full(M.shape,.8,np.float32); Me=np.zeros(M.shape,np.float32)
def lay(m,c,r=None,me=None):
    global C,R_,Me
    m=np.clip(m,0,1); C=mixc(C,c,m)
    if r is not None: R_=R_*(1-m)+r*m
    if me is not None: Me=Me*(1-m)+me*m
rgb=lambda *a:np.array(a,np.float32); g_=lambda a,b,q:rgb(*a)*(b+q)[...,None]
# where things are on a turret that is turned: undo it
a=.30; tx=x*np.cos(a)-(z-.02)*np.sin(a); tz=x*np.sin(a)+(z-.02)*np.cos(a); tnx=nx*np.cos(a)-nz*np.sin(a); T_=B0&(y>1.87)&(np.hypot(x,z)<1.42)&~((z>.9)&(y<2.0))
# ---- paint
paint=I('od')|I('cast'); lay(paint*1.,g_((.078,.073,.038),.70,.50*n1+.30*n2),.66); lay(paint*ss(.45,.78,n2)*.45,rgb(.128,.122,.072),.8); lay(paint*ss(.52,.8,run)*.45*(np.abs(ny)<.6),rgb(.036,.033,.018)); lay(paint*ss(.55,.75,fb(Pn,2.6,4))*.30,rgb(.098,.082,.040))
cs=I('cast'); H+=cs*(.0032*(fb(Pn,48,3)-.5)+.0016*(n4-.5)); H+=I('od')*.0005*(n4-.5)
# ---- running gear and tracks: bare, burnt, rusted
st=I('steel'); lay(st*1.,g_((.040,.032,.026),.55,.9*n2),.75,.25); lay(st*ss(.36,.62,n2*.6+n3*.4)*.92,g_((.135,.058,.024),.50,1.0*n3),.93,.03); lay(st*ss(.62,.75,n3)*.5,rgb(.24,.105,.040),.95,0.); H+=.0016*(n3-.5)*st
rb=I('rubber'); lay(rb*1.,g_((.030,.028,.027),.6,.8*n2),.92); lay(rb*ss(.50,.68,n2)*.7,rgb(.115,.100,.088),.98); H+=rb*(-.007*ss(.52,.70,n2)+.002*(n3-.5))
pd=I('pad'); lay(pd*1.,g_((.030,.027,.024),.6,.9*n3),.9); lay(pd*ss(.45,.65,n2)*.6,rgb(.120,.055,.026),.95); H+=pd*.0018*(n3-.5)
gn=I('gun'); lay(gn*1.,g_((.022,.022,.024),.8,.4*n3),.45,.6); lay(gn*ss(.55,.70,n3)*.7,rgb(.11,.05,.022),.9,.1)
lay(I('black')*1.,rgb(.006,.006,.006),.9); lay(I('lamp')*1.,rgb(.16,.02,.012),.35); gl=I('glass'); f1,f2,_=cells(P,34); lay(gl*1.,rgb(.05,.06,.062),.12); lay(gl*ss(.05,.0,f2-f1),rgb(.5,.53,.54),.5)
# ---- cloth, timber, net
wv=lambda s_:np.sin((x+z*.2)*TAU_/s_)*np.sin((y+z)*TAU_/s_); TAU_=2*np.pi
for nm,c in(('canvas',(.175,.152,.088)),('blanket',(.098,.075,.046)),('pack',(.150,.140,.078)),('strap',(.205,.185,.115))): q=I(nm); lay(q*1.,g_(c,.45,.75*n1+.45*n3),.96); H+=q*(.0009*wv(.006)+.004*(1-np.abs(fb(Pn*np.array([.6,1,1]),17,4)-.5)*2)**5)
nt=I('net'); q1,q2,_=cells(P,60); lay(nt*1.,g_((.066,.076,.034),.35,1.3*n3),.97); lay(nt*ss(.55,.60,fb(Pn,30,2)),rgb(.150,.120,.060),.97); H+=nt*.012*(q1*8-.5); 
pl=I('plank'); gr=fb(Pn*np.array([1,1,.06]),90,4); lay(pl*1.,g_((.190,.140,.080),.40,1.0*gr),.92); H+=pl*.0014*(gr-.5)
# ---- worn edges: bare steel, then rust round it
chip=paint*ss(.0,.16,(.014*(.25+1.5*n3)-ed)/.014*ss(.34,.60,n2)); spot=paint*ss(.70,.74,n3*.7+n4*.3)*ss(.45,.6,n1); ch=np.clip(chip+spot,0,1); halo=paint*np.clip(ss(.032,.0,ed)*ss(.42,.66,n2)*.6+gf(spot,3)*.8,0,1); lay(halo*.75,g_((.150,.062,.024),.6,.8*n3),.88); lay(ch,g_((.070,.050,.038),.7,.7*n4),.62,.35); H-=.0006*ch
walk=paint*(ny>.75)*ss(.50,.66,n2)*(y>1.6)*(y<1.97); lay(walk*.45,rgb(.085,.070,.050),.7,.2)
streak=paint*ss(.56,.78,fb(Pn*np.array([1,.05,1]),36,3))*ss(.4,.6,fb(Pn,3,3))*(np.abs(ny)<.5); lay(streak*.6,rgb(.125,.052,.021),.88)
# ---- markings: white stars, the number, the crew's name for her
wh=rgb(.56,.55,.49); scf=ss(.32,.52,n2*.45+n4*.55); hull=cs&B0&(y<1.87)&(~T_)
for s in(1,-1):
    sd=hull&(nx*s>.55)&(np.abs(x)>.95); lay(sd*star(-(z+(.95 if s>0 else 1.05))*s,y-1.40,.215)*scf*.93,wh,.75); lay(sd*put(stencil('U.S.A. 3067302',.070),-(z+2.02)*s,y-1.42)*scf*.9,wh,.75); lay(sd*put(stencil('IVANHOE',.120),-(z-(1.00 if s>0 else 1.15))*s,y-1.36)*scf*.93,wh,.75)
nose=cs&B0&(z>2.6)&(y<1.12); lay(nose*(nz>.2)*put(stencil('3',.11),(x+.60),y-.86)*scf*.92,wh,.75); lay(nose*(nz>.2)*put(stencil('I-12',.11),(x-.52),y-.86)*scf*.92,wh,.75); tr=np.abs(-(x-.24))/.075+np.abs(y-.86)*0; tri=(y-.80>0)&(y-.80<.11)&(np.abs(x+.36)<.07*(1-(y-.80)/.11)); lay(nose*(nz>.2)*tri*scf*.92,wh,.75)
ts=cs&T_; [lay(ts*(tnx*s>.6)*star(-(tz+.20)*s,y-2.20,.20)*scf*.9,wh,.75) for s in(1,-1)]; st2=hull&(nz<-.7)&(z<-2.6); lay(st2*put(stencil('3   I-12',.10),-(x+.0),y-1.36)*scf*.9,wh,.75)
top=(cs&T_)*0; 
# ---- the shot that did it: through the left side, low behind the wheel arch, and one that glanced off the turret
def hole(cx,cy,cz,r,m):
    global H
    d=np.sqrt((x-cx)**2+(y-cy)**2+(z-cz)**2)+.010*(n3-.5); lay(m*ss(r*4.8,r*1.4,d)*.75,rgb(.130,.056,.024),.9); lay(m*ss(r*2.2,r*1.5,d),g_((.23,.20,.17),.7,.5*n4),.42,.8); lay(m*ss(r*1.12,r*.92,d),rgb(.003,.003,.003),1.,0.); H+=m*(.012*np.exp(-((d-r*1.25)/(r*.22))**2)-.02*ss(r*1.1,r*.8,d))
hole(1.33,1.34,.40,.046,(cs&B0)&(nx>.6)); hole(-1.29,1.40,-1.65,.046,hull&(nx<-.6)); hole(1.31,1.20,-1.55,.044,hull&(nx>.6))
u=(tz-.1)*1.; gg=cs&T_&(tnx>.5); d=np.abs(y-2.30-(u)*.10)+.012*(n3-.5); lay(gg*ss(.030,.012,d)*ss(.26,.20,np.abs(u)),g_((.26,.23,.20),.7,.5*n4),.4,.85); H-=gg*.010*ss(.03,.0,d)*ss(.26,.18,np.abs(u))
# ---- fire: it took the engine and came up through the hatches. Paint gone to rust and pale ash, soot above
def dist(cx,cy,cz,sx=1,sy=1,sz=1): return np.sqrt(((x-cx)/sx)**2+((y-cy)/sy)**2+((z-cz)/sz)**2)
fire=np.maximum.reduce([ss(1.25,.45,dist(0,1.75,-1.75,1.05,.55,.95)+(n2-.5)*.7+(n1-.5)*.4),.9*ss(.62,.22,dist(-.55,1.95,1.36,1,1,1)+(n2-.5)*.4),.9*ss(.66,.28,dist(-.40,2.70,-.20,1,1,1)+(n2-.5)*.4),.8*ss(.42,.12,dist(1.33,1.34,.40)+(n2-.5)*.2)])*B0
burn=fire*(paint|I('steel')); lay(burn*.92,g_((.140,.066,.034),.45,.95*n2),.95,.05); lay(burn*ss(.50,.66,n2*.5+n3*.5)*.75,g_((.27,.25,.23),.7,.5*n3),.98,0.); lay(burn*ss(.55,.70,fb(Pn,11,4))*.7,rgb(.050,.030,.022),.95); soft=(I('canvas')|I('blanket')|pl|I('strap')|I('pack'))&B0; lay(fire*soft*.93,g_((.020,.018,.016),.7,.8*n3),.97)
soot=B0*np.clip(ss(.85,.10,np.abs(x+.60)/.35+np.maximum(0,y-1.9)*0+np.abs(z-1.3)/.6)*.0+ss(.30,.0,np.abs(z-.40)+(n3-.5)*.1)*ss(1.30,1.45,y)*ss(1.82,1.6,y)*(nx>.8)+ss(.34,.0,np.abs(z+1.55)+(n3-.5)*.1)*ss(1.16,1.3,y)*(nx>.8),0,1); lay(soot*.75,rgb(.012,.011,.010),.97)
# ---- mud below, then shade in the corners, then two days' snow
md=np.clip(ss(1.10,.35,y+(n2-.5)*.7+(n1-.5)*.4)*B0+W*(.25+.6*ss(.35,.65,n2))+Lk*(.20+.6*ss(.40,.65,n2)),0,1)*(.30+.70*ss(.32,.58,n3)); lay(md*.82,g_((.088,.062,.040),.6,.8*n3),.97,0.); H+=.003*md*(n3-.35)
C*=(.26+.74*ao)[...,None]
up=ss(.66,.93,ny+(n2-.5)*.40); sn=up*ss(.32,.60,ao+(n3-.5)*.22)*B0*ss(.72,.44,n1*.42+.24+fire*.24); ledge=B0*ss(.90,.2,ny)*0; fw=ss(.54,.74,n2*.6+n3*.4)*ss(.15,.6,nx*.75+nz*.35+.12)*.36*(ao>.5)*B0*ss(.3,.6,n4); lk=Lk*ss(.7,.95,ny)*0; frost=(W|Lk)*ss(.50,.72,n3*.6+n2*.4)*.22
sm=np.clip(sn+fw+frost,0,1); lay(sm,g_((.60,.645,.715),.86,.22*n3),.86,0.); H+=.012*ss(.2,.9,sn)+.0012*sm*(n4-.5)
save('sherman',D,C,H,np.clip(R_,.05,1),Me)
import json; json.dump(mesh('sherman',D,6000),open('/tmp/sherman.json','w'))
