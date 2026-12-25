import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *; import coat; MM=.003
D=load('yard'); P,N,mi,pi,ao,ed,M=[D[k] for k in('P','N','mi','pi','ao','edge','M')]; MT=['stone','milestone','iron','wood','ice','zinc','share','rubber','coach','hide','chrome','bone','linen','wool','card','photo','rush']; I=lambda n:mi==MT.index(n); PN=('pump','kmstone','plough','pram','case','chair','churn'); W=lambda n:pi==PN.index(n); x,y,z=P[...,0],P[...,1],P[...,2]; Pn=P+pi[...,None]*3.1
n1,n2,n3,n4=fb(Pn,2.4,5),fb(Pn,9,5),fb(Pn,42,4),fb(Pn,190,3); nx,ny,nz=N[...,0],N[...,1],N[...,2]; TAU=2*np.pi
C=np.zeros(P.shape,np.float32); H=np.zeros(M.shape,np.float32); R_=np.full(M.shape,.85,np.float32); Me=np.zeros(M.shape,np.float32)
def lay(m,c,r=None,me=None):
    global C,R_,Me
    m=np.clip(m,0,1); C=mixc(C,c,m)
    if r is not None: R_=R_*(1-m)+r*m
    if me is not None: Me=Me*(1-m)+me*m
rgb=lambda *a:np.array(a,np.float32); g_=lambda a,b,q:rgb(*a)*(b+q)[...,None]
# blue stone, tooled in slanting strokes, green where the wet runs
st=I('stone')|I('milestone'); lay(st*1.,g_((.150,.155,.158),.62,.55*n2+.35*n3),.92); lay(st*ss(.52,.70,n1)*.5,rgb(.225,.222,.205),.95); lay(st*ss(.56,.70,n3)*.35,rgb(.070,.072,.074)); face=np.abs(ny)<.6; u=np.where(np.abs(nx)>.7,z,x); tl=np.abs(((u*.8+y*1.0)*46+n2*1.6)%1-.5)*2; H+=st*face*(.0022*ss(.55,.95,tl)*ss(.35,.6,n1+.1))+st*(.0030*(n2-.5)+.0014*(n3-.5)); pit=st*ss(.70,.76,fb(Pn,75,3)); H-=.002*pit; lay(pit*.5,rgb(.05,.05,.05))
moss=st*ss(.50,.68,n2*.6+n1*.4+.22*ss(.35,.0,y)-.12*ny); lay(moss*.75,g_((.060,.072,.024),.6,.9*n3),.98); H+=.0018*moss*n3; lich=st*ss(.60,.64,fb(Pn,13,4))*ss(.45,.6,n1); lay(lich*.65,g_((.33,.335,.27),.8,.4*n4),.97); lay(lich*ss(.66,.72,n3)*.8,rgb(.36,.24,.06),.97)
wet=W('pump')&I('stone')&(np.abs(x)<.35); lay(wet*ss(.30,.05,np.abs(x+(n2-.5)*.2))*ss(.40,.6,n2)*.6,rgb(.045,.050,.040),.45)
# the milestone: a painted cap long gone yellow, letters cut and blacked
ms=I('milestone'); cap=ms*ss(.50,.515,y+(n3-.5)*.01); lay(cap*ss(.62,.42,n2*.6+n3*.4)*.85,g_((.42,.27,.055),.75,.4*n3),.8); lay(ms*(y<.505)*ss(.60,.40,n2*.6+n3*.4)*.62,g_((.52,.51,.47),.8,.3*n3),.85); f=ms&(nz>.75)
for t,h,yy in(('BASTOGNE',.056,.415),('3 K',.085,.300),('N 15',.070,.585)): q=f*put(stencil(t,h,'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),x,y-yy); H-=.0055*q; lay(q*ss(.70,.45,n3*.7+n4*.3)*.92,rgb(.020,.020,.022),.85)
b=ms&(nx*1.>.75); lay(b*0,rgb(0,0,0))
for s in(1,-1): q=(ms&(nx*s>.75))*put(stencil('LONGCHAMPS' if s>0 else 'NOVILLE',.030),-z*s,y-.40); H-=.004*q; lay(q*.8,rgb(.02,.02,.022))
# iron, polished share, zinc
ir=I('iron'); coat.steel(globals(),ir,.7); gp=ir&W('pump')&(y>.55)&(y<1.40)&~((np.abs(x)<.13)&(np.abs(z+.12)<.13)); lay(gp*ss(.60,.42,n2*.6+n3*.4)*.75,g_((.028,.060,.045),.7,.5*n2),.6,.1)
sh=I('share'); lay(sh*1.,g_((.20,.19,.18),.5,.6*n2),.42,.85); scr=fb(Pn*np.array([4,1.2,.5]),60,3); lay(sh*ss(.50,.62,n2*.7+n1*.3)*.9,g_((.150,.066,.028),.5,1.0*n3),.92,.05); H+=sh*.0006*(scr-.5)
zn=I('zinc'); f1,f2,_=cells(Pn,42); zc=coat.on(globals(),coat.flat(coat.lum(coat.pic('metal_plate_02','c')),120),.6); lay(zn*1.,g_((.20,.21,.22),.55,.05*(f1*42)+.35*n2)*np.clip(1+(zc-1)*.9,.5,1.5)[...,None],np.clip(.48+.25*(n2-.5)+.2*(1-zc),.3,.8),.75); lay(zn*ss(.45,.75,n1*.6+n2*.4)*.45,rgb(.150,.155,.158),.80,.2); lay(zn*ss(.0,.14,(.008*(.3+1.4*n3)-ed)/.008*ss(.4,.62,n2))*.8,rgb(.125,.055,.024),.92,.05); lay(zn*ss(.60,.72,n3*.5+n2*.5)*.7,rgb(.135,.062,.028),.93,.05); q=zn&W('churn')&(nz>.35); lay(q*put(stencil('LAITERIE',.040),np.arctan2(x,z)*.17,y-.30)*ss(.3,.5,n4+.1)*.75,rgb(.030,.028,.026),.7); lay(q*put(stencil('BASTOGNE  114',.026),np.arctan2(x,z)*.17,y-.24)*ss(.3,.5,n4+.1)*.75,rgb(.030,.028,.026),.7)
# timber
wd=I('wood'); lng=np.where((W('pump')&(y<1.33))[...,None],np.array([1,.055,1]),np.where(W('pump')[...,None],np.array([.06,1,1]),np.array([1,.35,.09]))); lng=np.where(W('chair')[...,None],np.array([.30,1,.10]),lng); gr=fb(Pn*lng,85,4); g2=fb(Pn*lng,240,3); base=np.where(W('pump')[...,None],rgb(.155,.140,.118),np.where(W('chair')[...,None],rgb(.150,.090,.045),rgb(.190,.145,.092))); lay(wd*1.,base*(.38+.85*gr+.30*g2)[...,None],.9); H+=wd*(.0016*(gr-.5)+.0008*(g2-.5))*np.where(W('pump'),1.6,.6); crk=wd*W('pump')*ss(.70,.76,fb(Pn*np.array([1,.03,1]),40,3)); lay(crk*.9,rgb(.015,.012,.010)); H-=.003*crk; lay(wd*W('pump')*ss(.55,.75,n2)*ss(.5,.0,y)*.6,rgb(.055,.065,.028),.95); hdl=wd*W('plough')*ss(-1.30,-1.42,z); lay(hdl*.6,rgb(.115,.075,.040),.45)
# ice
ic=I('ice'); c1,c2,_=cells(Pn,7); lay(ic*1.,g_((.20,.27,.30),.7,.6*n2),.16); lay(ic*ss(.018,.0,c2-c1)*.8,rgb(.62,.68,.72),.35); lay(ic*ss(.52,.68,n2)*.55,rgb(.50,.56,.60),.4)
# the pram: navy coach paint gone dull, lined in cream; perished leather; pitted plate
co=I('coach'); lay(co*1.,g_((.014,.022,.052),.7,.6*n2),.30); lay(co*ss(.0,.2,(.010*(.25+1.5*n3)-ed)/.010*ss(.3,.55,n2)),rgb(.17,.13,.085),.8); lay(co*ss(.55,.75,n2)*.5,rgb(.045,.055,.080),.7); lay(co*ss(.64,.72,n3*.6+n4*.4)*.6,rgb(.12,.09,.06),.85)
hd=I('hide'); wr=(1-np.abs(fb(Pn,34,4)-.5)*2)**7; lay(hd*1.,g_((.034,.022,.016),.6,.8*n2),.62); lay(hd*wr*.55,rgb(.105,.070,.045),.85); H-=.0022*hd*wr; lay(hd*ss(.60,.75,n2)*.45,rgb(.10,.075,.055),.9)
cr=I('chrome'); lay(cr*1.,g_((.42,.43,.44),.6,.5*n2),.28,1.); lay(cr*ss(.50,.64,n3*.6+n2*.4)*.92,g_((.150,.070,.030),.6,.8*n4),.9,.1); lay(I('bone')*1.,g_((.52,.46,.34),.7,.4*n3),.35); rb=I('rubber'); lay(rb*1.,g_((.060,.052,.045),.6,.7*n2),.9)
# cloth
wv=np.sin((x+z*.2)*TAU/.0032)*np.sin((y+z)*TAU/.0032); ln=I('linen'); lay(ln*1.,g_((.50,.475,.42),.62,.35*n1+.25*n3),.97); fl=ss(.62,.66,fb(Pn,26,2))*W('case'); lay(ln*fl*.6,rgb(.24,.07,.065),.97); lay(ln*ss(.50,.72,n1)*.5,rgb(.30,.27,.22)); wo=I('wool'); lay(wo*1.,g_((.085,.040,.034),.6,.6*n1+.4*n3),.98); tt=((np.abs((x+.4)*22%1-.5)<.10)|(np.abs(z*22%1-.5)<.10)); lay(wo*tt*.6,rgb(.16,.135,.075),.98); H+=(ln|wo)*(.0007*wv+.0045*(1-np.abs(fb(Pn,20,4)-.5)*2)**5)
cd=I('card'); lay(cd*1.,g_((.135,.066,.030),.6,.6*n2+.2*n3),.72); lay(cd*ss(.0,.2,(.007*(.25+1.5*n3)-ed)/.007*ss(.3,.55,n2))*.9,rgb(.27,.19,.11),.95); lay(cd*ss(.55,.75,n1)*.4,rgb(.06,.03,.015)); H+=cd*.0005*(n3-.5); ph=I('photo'); c_,s_=np.cos(.5),np.sin(.5); X,Z=x-.06,z-.48; U_,V_=X*c_-Z*s_,X*s_+Z*c_; lay(ph*1.,rgb(.42,.36,.26),.35)
for cx,h in((-.030,.0),(.022,-.006)): lay(ph*ss(.026,.020,np.hypot(U_-cx,(V_+.020+h)*.9))*.9,rgb(.20,.155,.10)); lay(ph*ss(.042,.034,np.hypot(U_-cx,(V_-.055)*.62))*.9,rgb(.085,.062,.040)); lay(ph*ss(.017,.013,np.hypot(U_-cx,V_+.020+h)),rgb(.36,.29,.20))
ru=I('rush'); ang=np.where(np.abs(x)>np.abs(y*0+z),z,x); lay(ru*1.,g_((.27,.205,.095),.50,.55*np.abs(((np.maximum(np.abs(x),np.abs(y-.18)))*95)%1-.5)*2+.3*n3),.95); H+=ru*.0022*np.abs(((np.maximum(np.abs(x),np.abs(y-.18)))*95)%1-.5)*2
# earth below, shade, snow
md=np.clip(ss(.30,.0,y+(n2-.5)*.30),0,1)*(.25+.75*ss(.35,.6,n3))*(~I('ice'))*np.where(W('case')|W('pram'),.35,1); lay(md*.7,g_((.080,.058,.038),.6,.8*n3),.97,0.)
C*=(.26+.74*ao)[...,None]
up=ss(.45,.82,ny+(n2-.5)*.45); sn=up*ss(.34,.62,ao+(n3-.5)*.22)*ss(.70,.46,n1*.45+.26+I('ice')*.20*ss(.40,.6,n2)+(W('case')&(ln|wo))*.14); fw=ss(.56,.76,n2*.6+n3*.4)*ss(.15,.6,nx*.75+nz*.2+.12)*.30*(ao>.5)*ss(.3,.6,n4); sm=np.clip(sn+fw,0,1); lay(sm,g_((.60,.645,.715),.86,.22*n3),.86,0.); H+=.007*ss(.2,.9,sn)+.0008*sm*(n4-.5)
soft=(ln|wo|I('rush'))*1.; coat.mask('yard',np.clip(zn+co+cd+hd*.6+wd*.5,0,1),ir+sh+cr*ss(.4,.7,n3),md*.8+st*.45,soft,np.maximum(sm,I('ice')*.7+ph*.7))
save('yard',D,C,H,np.clip(R_,.05,1),Me)
import json; json.dump(mesh('yard',D,15000),open('/tmp/yard.json','w'))
