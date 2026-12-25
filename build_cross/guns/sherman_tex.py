import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *; from scan import *
D=load('sherman'); A3=lambda a,size,off=(0,0,0):lay3(a,Pn,N,size,off); P,N,mi,pi,ao,ed,M=[D[k] for k in('P','N','mi','pi','ao','edge','M')]; MT=['od','steel','black','canvas','plank','strap','cast','glass','lamp','blanket','rubber','pad','gun','pack','net']; I=lambda n:mi==MT.index(n); B0=pi==0; W=pi==1; Lk=pi==2; x,y,z=P[...,0],P[...,1],P[...,2]; Pn=P+pi[...,None]*3.1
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
paint=I('od')|I('cast'); gm=A3(flat(lum(pic('green_metal_rust','c')),160),1.7); gr_=A3(pic('green_metal_rust','r'),1.7); rn=A3(flat(lum(pic('rusty_painted_metal','c')),200),2.3); wash=np.clip(1-rn,0,1)*(np.abs(ny)<.6)
fade=ss(.25,.85,n1*.6+n2*.25+.25*np.clip(ny,0,1)); lay(paint*1.,mixc(np.broadcast_to(rgb(.069,.062,.032),P.shape),rgb(.132,.118,.069),fade)*np.clip(1+(gm-1)*2.4,.35,2.)[...,None],np.clip(.60+(gr_-gr_.mean())*2.2+.16*(n2-.5)+.10*fade,.38,.9))
lay(paint*np.clip(wash*1.5,0,.75),rgb(.030,.027,.017),.50)
cs=I('cast'); H+=cs*(.0085*(fb(Pn,34,4)-.5)+.004*(fb(Pn,60,3)-.5)+.006*(fb(Pn,5,3)-.5)); H+=I('od')*(.010*(fb(Pn,4,3)-.5)+.0010*(n4-.5))
# ---- running gear and tracks: bare, burnt, rusted
st=I('steel'); rc=A3(pic('rust_coarse_01','c'),1.1); r4=A3(pic('rusty_metal_04','c'),.9); r4r=A3(pic('rusty_metal_04','r'),.9); bare=ss(.16,.30,lum(r4)); lay(st*1.,rc*.55,.86,.0); lay(st*.8,r4*np.array([.62,.55,.50],np.float32),np.clip(r4r,.3,.95),bare*.6); pol=st*Lk*ss(.55,.95,np.abs(ny))*ss(.35,.6,n2)+st*W*ss(.020,.004,ed)*.8+st*ss(.012,.002,ed)*.7; lay(np.clip(pol,0,1),g_((.36,.34,.32),.7,.6*n3),.30,.95); H+=.0045*(n3-.5)*st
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
f6=A3(cv2.GaussianBlur(flake('PaintedMetal006'),(0,0),9),1.15); f6s=A3(flake('PaintedMetal006'),1.15); c6=A3(pic('PaintedMetal006','c'),1.15); c6=lum(c6)[...,None]*np.array([1.32,.92,.66],np.float32)*.55+c6*np.array([.42,.45,.5],np.float32); wear=ss(.060,.004,ed)*.75+.55*ss(.48,.72,n1*.55+n2*.45)+.22*(ny>.7); wear=wear*(.45+.9*n3)
v=f6*.62+wear*.70; ch=paint*ss(.75,.785,v); halo=paint*ss(.52,.70,v)*(1-ch); lay(halo*.45,rgb(.098,.058,.032),.80); lay(ch,c6*.85*np.clip(f6s,.35,1)[...,None]+rgb(.060,.030,.016)*(1-np.clip(f6s,.35,1))[...,None],.86,.05); H-=.0016*ch
rub=paint*ss(.011,.002,ed)*ss(.42,.60,n2*.5+n3*.5); lay(rub,g_((.34,.32,.30),.7,.6*n4),.32,.92)
sc_=paint*ss(.0,.35,np.clip(gm-1.28,0,1)); lay(sc_*.8,rgb(.24,.22,.18),.42,.6)
walk=paint*(ny>.75)*ss(.50,.66,n2)*(y>1.6)*(y<1.97); lay(walk*.45,rgb(.085,.070,.050),.7,.2)
streak=paint*.7*ss(.56,.78,fb(Pn*np.array([1,.05,1]),36,3))*ss(.4,.6,fb(Pn,3,3))*(np.abs(ny)<.5); lay(streak*.6,rgb(.125,.052,.021),.88)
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
burn=fire*(paint|I('steel')); m22=A3(pic('Metal022','c'),1.25); lay(burn*.95,m22*np.array([.80,.74,.70],np.float32),np.clip(A3(pic('Metal022','r'),1.25)+.1,.4,1),.12); H+=burn*.004*(lum(m22)-.15); lay(burn*ss(.55,.70,fb(Pn,11,4))*.7,rgb(.050,.030,.022),.95); soft=(I('canvas')|I('blanket')|pl|I('strap')|I('pack'))&B0; lay(fire*soft*.93,g_((.020,.018,.016),.7,.8*n3),.97)
soot=B0*np.clip(ss(.85,.10,np.abs(x+.60)/.35+np.maximum(0,y-1.9)*0+np.abs(z-1.3)/.6)*.0+ss(.30,.0,np.abs(z-.40)+(n3-.5)*.1)*ss(1.30,1.45,y)*ss(1.82,1.6,y)*(nx>.8)+ss(.34,.0,np.abs(z+1.55)+(n3-.5)*.1)*ss(1.16,1.3,y)*(nx>.8),0,1); lay(soot*.75,rgb(.012,.011,.010),.97)
# ---- mud below, then shade in the corners, then two days' snow
md=np.clip(ss(1.10,.35,y+(n2-.5)*.7+(n1-.5)*.4)*B0+W*(.25+.6*ss(.35,.65,n2))+Lk*(.20+.6*ss(.40,.65,n2)),0,1)*(.30+.70*ss(.32,.58,n3)); MU='/home/claude/forge/materials/mud-churned_'; muc=cv2.imread(MU+'c.webp')[:,:,::-1].astype(np.float32)/255; muc=muc**2.2; mc=A3(muc,1.0); wet=ss(.45,.62,fb(Pn,4,3)); lay(md*.92,mc*(np.array([.95,.86,.74],np.float32)*(1-.40*wet[...,None])),.92-.50*wet,0.); H+=.012*md*(n3-.35)*(lum(mc)/lum(mc).mean())
C*=(.26+.74*ao)[...,None]
up=ss(.66,.93,ny+(n2-.5)*.40); sn=up*ss(.32,.60,ao+(n3-.5)*.22)*B0*ss(.72,.44,n1*.42+.24+fire*.24); ledge=B0*ss(.90,.2,ny)*0; fw=ss(.54,.74,n2*.6+n3*.4)*ss(.15,.6,nx*.75+nz*.35+.12)*.36*(ao>.5)*B0*ss(.3,.6,n4); lk=Lk*ss(.7,.95,ny)*0; frost=(W|Lk)*ss(.50,.72,n3*.6+n2*.4)*.22
sm=np.clip(sn+fw+frost,0,1); lay(sm,g_((.60,.645,.715),.86,.22*n3),.86,0.); H+=.012*ss(.2,.9,sn)+.0012*sm*(n4-.5)
metal=np.clip(ch+burn+st*1.+gn*1.,0,1); dirt=np.clip(md+rb*.35,0,1)*(1-.8*(soft|nt)); snw=1-.85*np.clip(sm*1.4,0,1); pw=paint*(1-metal)*(1-dirt)*snw; mask=np.stack([pw,metal*(1-dirt)*snw,dirt*snw],-1).astype(np.float32); Image.fromarray((np.clip(cv2.resize(mask,(512,512),interpolation=cv2.INTER_AREA)[::-1],0,1)*255).astype(np.uint8)).save(A_+'prop_sherman_m.webp',quality=84,method=6)
save('sherman',D,C,H,np.clip(R_,.05,1),Me)
import json; json.dump(mesh('sherman',D,6000),open('/tmp/sherman.json','w'))
