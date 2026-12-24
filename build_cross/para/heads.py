"""Eight men. Head shape from anatomy targets, skin from public-domain photographs, then age, weather, stubble, brows and hair painted on."""
from base import *
import cv2; from common import _z
PCS.clear(); SK='/home/claude/dl/HumanGenWeb/data/skins/'
def tg(n): k='targets/'+n; return _z[k+'.index'].astype(int),_z[k+'.vector'].astype(float)*1e-4
Y0=[(n,w) for n,w in(('macrodetails/caucasian-male-young',1),('macrodetails/universal-male-young-averagemuscle-averageweight',1))]
def face(rec,age=0):
    P=V.copy()
    if age:
        for n in('macrodetails/caucasian-male-','macrodetails/universal-male-'):
            suf='-averagemuscle-averageweight' if 'universal' in n else ''; i,v=tg(n+'old'+suf); P[i]+=v*age; i,v=tg(n+'young'+suf); P[i]-=v*age
        hd=S(.66,.74,V[:,1]) if len(V) else 0; P=V+(P-V)*S(.66,.76,V[:,1])[:,None]; 
        c0=np.array([0,.866,.03]); 
    for n,w in rec.items():
        for m in ([n] if not n.startswith('*') else ['cheek/l-'+n[1:],'cheek/r-'+n[1:]] if 'cheek' in n else ['ears/l-'+n[1:],'ears/r-'+n[1:]] if 'ear' in n else ['eyes/l-'+n[1:],'eyes/r-'+n[1:]]):
            i,v=tg(m); P[i]+=v*w
    return V+(P-V)*S(.675,.735,V[:,1])[:,None]
E_='expression/units/caucasian/'
MEN={ # shape, age, (skins and how much of each), hair, beard strength, beard colour, brow weight, redness, eyes, freckles
 'Haney':dict(rec={'head/head-oval':.4,'chin/chin-prominent-incr':.3,'nose/nose-scale-vert-incr':.2,E_+'eyebrows-left-down':.25,E_+'eyebrows-right-down':.25},age=.03,skin=(('young_caucasian_male2',1),),hair=(66,48,32),beard=.45,bc=(70,54,40),brow=1.,red=.7,eye=(96,112,104),fr=0),
 'Kowalski':dict(rec={'head/head-square':.45,'head/head-scale-horiz-incr':.35,'chin/chin-width-incr':.55,'chin/chin-prominent-incr':.5,'chin/chin-cleft-incr':.6,'nose/nose-hump-incr':.75,'nose/nose-width2-incr':.6,'nose/nose-scale-horiz-incr':.35,'nose/nose-volume-incr':.3,'mouth/mouth-laugh-lines-in':.8,'mouth/mouth-upperlip-height-decr':.5,'mouth/mouth-angles-down':.4,'head/head-age-incr':.55,'*ear-scale-incr':.3,'neck/neck-scale-horiz-incr':.6,E_+'eyebrows-left-down':.8,E_+'eyebrows-right-down':.8,E_+'mouth-compression':.35},age=.20,skin=(('middleage_caucasian_male',.45),('old_caucasian_male',.55)),hair=(74,66,58),beard=.95,bc=(86,80,74),brow=1.35,red=.8,eye=(92,108,124),fr=0),
 'Tully':dict(rec={'head/head-invertedtriangular':.7,'head/head-scale-horiz-decr':.35,'head/head-fat-decr':.6,'nose/nose-point-up':.45,'nose/nose-scale-vert-incr':.35,'nose/nose-curve-concave':.5,'chin/chin-triangle':.6,'*ear-wing-incr':1.0,'*ear-scale-incr':.55,'*cheek-volume-decr':.6,'mouth/mouth-scale-horiz-incr':.5,E_+'mouth-corner-puller':.38,E_+'eyebrows-left-extern-up':.5,'mouth/mouth-dimples-in':.4},age=.05,skin=(('young_caucasian_male',.7),('middleage_caucasian_male',.3)),hair=(122,90,56),beard=.38,bc=(120,92,62),brow=.75,red=.95,eye=(110,122,92),fr=.8),
 'Brooks':dict(rec={'head/head-round':.55,'head/head-scale-horiz-incr':.55,'head/head-fat-incr':.45,'chin/chin-width-incr':.7,'chin/chin-height-incr':.35,'nose/nose-width3-incr':.75,'nose/nose-scale-horiz-incr':.5,'nose/nose-flaring-incr':.4,'mouth/mouth-lowerlip-volume-incr':.4,'neck/neck-scale-horiz-incr':1.0,'neck/neck-scale-depth-incr':.6,'eyebrows/eyebrows-trans-down':.6,'forehead/forehead-trans-forward':.3,E_+'eyebrows-left-down':.35,E_+'eyebrows-right-down':.35},age=.09,skin=(('young_caucasian_male2',.55),('middleage_caucasian_male',.45)),hair=(40,30,24),beard=1.25,bc=(42,33,28),brow=1.6,red=.75,eye=(74,58,42),fr=0),
 'Ames':dict(rec={'head/head-round':.35,'head/head-age-decr':.8,'head/head-scale-horiz-decr':.2,'chin/chin-prominent-decr':.45,'chin/chin-width-decr':.3,'chin/chin-bones-decr':.4,'nose/nose-point-up':.3,'nose/nose-scale-depth-decr':.25,'mouth/mouth-lowerlip-volume-incr':.5,'mouth/mouth-upperlip-volume-incr':.4,'*eye-scale-incr':.5,'*cheek-volume-incr':.4,'neck/neck-scale-horiz-decr':.4,E_+'eyebrows-left-inner-up':.6,E_+'eyebrows-right-inner-up':.6,E_+'eye-left-opened-up':.35,E_+'eye-right-opened-up':.35},age=0,skin=(('young_caucasian_male',1),),hair=(140,108,70),beard=.08,bc=(140,110,76),brow=.65,red=1.25,eye=(104,128,146),fr=.2),
 'Vance':dict(rec={'head/head-rectangular':.6,'head/head-scale-vert-incr':.05,'head/head-scale-horiz-decr':.3,'nose/nose-scale-vert-incr':.5,'nose/nose-curve-convex':.5,'nose/nose-point-down':.35,'chin/chin-height-incr':.5,'*cheek-bones-incr':.4,'*cheek-volume-decr':.5,'mouth/mouth-scale-horiz-decr':.25,'mouth/mouth-laugh-lines-in':.4,E_+'eyebrows-left-inner-up':.3,E_+'eyebrows-right-inner-up':.3},age=.10,skin=(('middleage_caucasian_male',.8),('old_caucasian_male',.2)),hair=(58,44,34),beard=.6,bc=(62,50,42),brow=1.0,red=.7,eye=(98,92,70),fr=0),
 'Doyle':dict(rec={'head/head-triangular':.35,'head/head-diamond':.5,'nose/nose-scale-vert-decr':.3,'nose/nose-width1-incr':.6,'nose/nose-compression-compress':.3,'chin/chin-prognathism-incr':.45,'*cheek-bones-incr':.5,'*ear-wing-incr':.5,'mouth/mouth-scale-vert-incr':.25,'*eye-scale-decr':.35,E_+'nose-compression':.2},age=.06,skin=(('young_caucasian_male',.85),('old_caucasian_male',.15)),hair=(134,66,34),beard=.7,bc=(140,74,42),brow=.85,red=1.2,eye=(92,124,110),fr=1.),
 'Petrov':dict(rec={'head/head-diamond':.45,'head/head-scale-horiz-incr':.4,'*cheek-bones-incr':1.0,'nose/nose-width1-incr':.4,'nose/nose-width3-incr':.4,'nose/nose-scale-depth-decr':.3,'*eye-epicanthus-in':.4,'chin/chin-width-incr':.3,'chin/chin-height-decr':.3,'mouth/mouth-lowerlip-height-incr':.25,'head/head-age-incr':.2,'mouth/mouth-laugh-lines-in':.5},age=.12,skin=(('middleage_caucasian_male',.7),('young_caucasian_male2',.3)),hair=(34,28,24),beard=.65,bc=(38,32,28),brow=1.25,red=.8,eye=(66,52,40),fr=0,tash=1)}
Q=QUADS['body']; QT_=QT['body']; uvq=TC[QT_]; hd_=(uvq[...,0].min(1)>.60)&(uvq[...,1].min(1)>.12)&(V[Q][...,1].mean(1)>.66); print('head quads',hd_.sum(), 'uv',uvq[hd_].reshape(-1,2).min(0),uvq[hd_].reshape(-1,2).max(0)); U0,U1=uvq[hd_].reshape(-1,2).min(0)-.004,uvq[hd_].reshape(-1,2).max(0)+.004
HQ_=Q[hd_]; HT=QT_[hd_]; HF_=np.vstack([HQ_[:,[0,1,2]],HQ_[:,[0,2,3]]]); HTF=np.vstack([HT[:,[0,1,2]],HT[:,[0,2,3]]])
# the picture is stored sideways; keep it so, 1024 tall by 512 wide
TW,TH=640,1280
def uvpx(t): return np.stack([(t[...,0]-U0[0])/(U1[0]-U0[0])*TW,(1-(t[...,1]-U0[1])/(U1[1]-U0[1]))*TH],-1)
import triras
def paint(nm,m,P):
    base=0
    for s,w in m['skin']:
        im=cv2.imread(SK+s+'.jpg')[:,:,::-1].astype(np.float32)/255; h=im.shape[0]; x0,x1=U0[0]*h,U1[0]*h; y0,y1=(1-U1[1])*h,(1-U0[1])*h; mp=np.meshgrid(np.linspace(x0,x1,TW,dtype=np.float32),np.linspace(y0,y1,TH,dtype=np.float32)); base=base+cv2.remap(im,mp[0],mp[1],cv2.INTER_CUBIC)*w
    pos,msk=triras.raster(P,HF_,uvpx(TC[HTF]),TW,TH); b0,_=triras.raster(V,HF_,uvpx(TC[HTF]),TW,TH); N=triras.raster(nr(P,HF_),HF_,uvpx(TC[HTF]),TW,TH)[0]; f=lambda a:a.reshape(TH,TW); p=b0.reshape(-1,3); X,Y,Z=p.T; ax=np.abs(X); im=base.copy(); lum=im.mean(2); 
    im=np.clip(im,0,1); g=im.mean(2,keepdims=True); im=g+(im-g)*.86; im=im*np.array([.93,.90,.90])
    # brows, lids and lips sit where they do on every face; the shape moves under them
    red=(1.0*np.exp(-((ax/.016)**2+((Y-.790)/.016)**2))*(Z>.12)+.55*np.exp(-(((ax-.040)/.020)**2+((Y-.788)/.016)**2))*(Z>.07)+.95*S(.070,.080,ax)*bump(Y-.822,.036)+.45*np.exp(-((ax/.016)**2+((Y-.728)/.013)**2))*(Z>.1))*m['red']; red=f(red)[...,None]*(1+.5*f(fbm(p,90,2))[...,None]); im=im*(1-red*.42*np.array([.12,.60,.52]))
    im*=1-.22*f(np.exp(-(((ax-.030)/.017)**2+((Y-.806)/.0085)**2))*(Z>.08))[...,None]*np.array([.7,1,.8])     # nobody has slept
    if m['fr']: fk=f(((vn(p,420,3)>.52)|(vn(p,300,5)>.60))*np.exp(-((ax/.055)**2+((Y-.798)/.026)**2))*(Z>.07))[...,None]; im=im*(1-cv2.GaussianBlur(fk.astype(np.float32),(0,0),.8)[...,None]*.42*m['fr']*np.array([.5,.8,1]))
    top_=.770+.036*S(.112,.045,Z); jaw=S(top_+.007,top_-.012,Y+.004*fbm(p,70,8))*S(.698,.716,Y)*S(.034,.046,Z); side=S(.060,.066,ax)*S(.782,.795,Y)*S(.858,.840,Y)*S(.030,.036,Z)*S(.058,.050,Z); ear_=np.exp(-(((ax-.086)/.013)**2+((Y-.818)/.036)**2+((Z-.022)/.026)**2)*1.2); jaw=jaw*(1-np.clip(ear_*1.6,0,1)); side=side*(1-np.clip(ear_*1.6,0,1)); lip=np.exp(-((ax/.0275)**4+((Y-.7625)/.0085)**4)); mous=np.exp(-((ax/.028)**4+((Y-.7765)/.0065)**4))*(Z>.1); br=np.clip(np.maximum(np.maximum(jaw,mous),side*.9)*(1-lip),0,1)*np.where((np.abs(Y-.786)<.0075)&(ax<.012),0,1); rg_=np.random.default_rng(len(nm)*7+ord(nm[0])); dens=f(br*(1+.35*fbm(p,60,3)))*m['beard']; dots=rg_.random((TH,TW)); st=(dots<np.clip(dens*.30,0,.5)).astype(np.float32); st=cv2.GaussianBlur(cv2.filter2D(st,-1,np.array([[0,0,0],[.5,1,.5],[0,0,0]],np.float32)),(0,0),.55); bc=np.array(m['bc'])/255.; und=np.clip(dens*.42,0,.60)[...,None]; im=im*(1-und)+(im*.35+bc*.45)*und; im=im*(1-np.clip(st*.42,0,.55)[...,None])+bc*.62*np.clip(st*.42,0,.55)[...,None]
    hm=np.zeros((TH,TW),np.float32); T_=cKDTree(p[msk.ravel()]); idx=np.where(msk.ravel())[0]
    def px(q): i=idx[T_.query(q)[1]]; return np.array([i%TW,i//TW],float)
    def hairs(L,col,w,layer,a=.8):
        S_=4; 
        for q0,q1,al in L:
            a0,a1=px(q0),px(q1)
            if np.hypot(*(a1-a0))>60: continue
            cv2.line(layer,tuple(int(v*16) for v in a0),tuple(int(v*16) for v in a1),float(al*a),w,cv2.LINE_AA,4)
    t=np.clip((ax-.0105)/.040,0,1); yc=.8395+.0052*np.sin(np.clip(t*1.12,0,1)*np.pi*.66)-.0030*S(.62,1,t); hw_=(.0050-.0030*t**1.3)*m['brow']**.6; an_=np.radians(68-62*t); al_=ax*np.cos(an_)+Y*np.sin(an_); cr_=-ax*np.sin(an_)+Y*np.cos(an_); hs=vn(np.stack([al_*170,cr_*1500,X*0+3],1),1,2)*.6+vn(np.stack([al_*260,cr_*2600,X*0+9],1),1,4)*.4; d_=(Y-yc)/hw_; lay=np.clip(S(1.25,.45,np.abs(d_)+.35*hs)*S(-.06,.05,(ax-.0105)/.04)*S(1.10,.93,(ax-.0105)/.04)*(.80+.45*hs)*m['brow']**.3,0,1)*(Z>.08); lay=f(lay).astype(np.float32)
    if m.get('tash'): u_=ax/.0275; ym=.7765-.0050*u_**2; mw=.0058*(1-.45*u_**2); hs=vn(np.stack([ax*300,(Y+ax*.9)*0+ax*0,Y*150],1),1,2)*.3+vn(np.stack([(ax-.55*Y)*1500,Y*160,X*0],1),1,6)*.7; lay=np.maximum(lay,f(np.clip(S(1.2,.55,np.abs(Y-ym)/mw+.3*hs)*S(1.05,.92,u_)*(.85+.4*hs),0,1)*(Z>.10)).astype(np.float32))
    lay=np.clip(cv2.GaussianBlur(lay,(0,0),.5)*.86,0,.74)[...,None]; hc=np.array(m['hair'])/255.; im=im*(1-lay)+hc*.62*lay
    scalp=np.clip(f(np.maximum(S(.893,.905,Y+.35*np.clip(.05-Z,0,1)),np.maximum(np.maximum(S(.040,.026,Z)*S(.795,.815,Y),S(.835,.849,Y+.004*fbm(p,80,6))*S(.094,.078,Z+.25*(.85-Y))*S(.048,.058,ax)),.85*S(.812,.832,Y)*S(.064,.056,Z)*S(.040,.047,Z)*S(.056,.063,ax)))*(1-np.exp(-(((ax-.078)/.020)**2+((Y-.822)/.034)**2+((Z-.03)/.022)**2)))),0,1)[...,None]; tx=(.72+.5*np.clip((lum-cv2.GaussianBlur(lum,(0,0),5))*9+.3*f(vn(p*[1,.35,1],700,2)),-.6,.6))[...,None]; im=im*(1-scalp*.93)+hc*tx*scalp*.93
    dirt_=np.clip(f(.5*fbm(p,34,ord(nm[1]))+.35*fbm(p,90,4)-.12)*1.2,0,.5)[...,None]; im=im*(1-dirt_*.62)+np.array([.25,.20,.16])*dirt_*.62; li=f(lip*(Z>.1))[...,None]; im=im*(1-li*.25)+np.array([.62,.42,.38])*li*.25
    hgt_=(lum-cv2.GaussianBlur(lum,(0,0),7))*2.2+.25*(cv2.GaussianBlur(lum,(0,0),7)-cv2.GaussianBlur(lum,(0,0),26))*1.0+.05*st+.35*lay[...,0]*.5+rg_.normal(size=(TH,TW)).astype(np.float32)*.012
    return np.clip(im,0,1),cv2.GaussianBlur(hgt_.astype(np.float32),(0,0),.7),msk,scalp[...,0]
def eyes(P):
    out=[]
    for g in('helper-l-eye','helper-r-eye'):
        q=QUADS[g]; u=np.unique(q); c=P[u].mean(0); r=np.linalg.norm(P[u]-c,axis=1).max(); out.append((c,r))
    return out
if __name__=='__main__':
    names=sys.argv[1].split(',') if len(sys.argv)>1 else list(MEN); R={}
    if os.path.exists(OUT+'heads.pkl'): R=pickle.load(open(OUT+'heads.pkl','rb'))
    for nm in names: m=MEN[nm]; P=face(m['rec'],m['age']); im,h,msk,sc=paint(nm,m,P); R[nm]=dict(P=P,im=im.astype(np.float32),h=h,msk=msk,scalp=sc,eyes=eyes(P),eye=m['eye']); print(nm,'done',flush=True)
    R['geo']=dict(F=HF_,uv=uvpx(TC[HTF])/[TW,TH],quads=HQ_); pickle.dump(R,open(OUT+'heads.pkl','wb'))
