from kit import *
PCS.clear()
# ---------------------------------------------------------------- jump boots: a last, a shaft, a toe cap, twelve rows of lacing
for s,sg in(('.L',1),('.R',-1)):
    an,kn,toe=j('foot'+s),j('lowerleg01'+s),TAIL[BI['toe1-1'+s]]; hd=np.array([(toe-an)[0],0,(toe-an)[2]]); hd/=np.linalg.norm(hd); hd=np.array([hd[0]*.55,0,1.0]); hd/=np.linalg.norm(hd); rt=np.array([hd[2],0,-hd[0]]); FL=V[body][:,1].min(); heel=np.array([an[0],FL,an[2]])-hd*.062
    loc=lambda P:np.stack([(P-heel)@rt*sg,P[:,1]-FL,(P-heel)@hd],1)     # x outwards, y up, z heel to toe. The boot is 29 cm long
    kx=np.array([-.004,.0,.03,.08,.13,.18,.23,.262,.284]); wd=np.array([.012,.027,.034,.033,.037,.047,.049,.040,.012]); hg=np.array([.030,.060,.090,.098,.094,.075,.058,.050,.030]); cxx=np.array([0,0,0,-.001,.002,.006,.004,-.004,-.010])
    ax=u_=None
    def boot(P):
        q=loc(P); z_=q[:,2]; w=np.interp(z_,kx,wd); h=np.interp(z_,kx,hg); c=np.interp(z_,kx,cxx); zc=np.clip(z_,-.002,.282); e=np.sqrt(((q[:,0]-c)/np.maximum(w,.004))**2.0+(np.maximum(q[:,1]-.030,0)/np.maximum(h-.030,.004))**2); low=np.where(q[:,1]<.030,np.abs(q[:,0]-c)/np.maximum(w,.004),e); foot=(low-1)*np.minimum(w,.045)*.8; foot=np.maximum(foot,np.abs(z_-.140)-.146); foot=np.maximum(foot,.010-q[:,1])
        t=(an[1]+.02-P[:,1])/(an[1]-kn[1]); cx=an[0]+(kn[0]-an[0])*-t*1.0*-1*-1 if False else np.interp(P[:,1],[an[1],kn[1]],[an[0],kn[0]]); cz=np.interp(P[:,1],[an[1],kn[1]],[an[2]-.012,kn[2]-.018]); yy=q[:,1]; ra=np.interp(yy,[.05,.09,.14,.20,.26,.37],[.040,.043,.047,.055,.062,.066]); sh=np.hypot((P[:,0]-cx)*1.10,P[:,2]-cz+.0)-ra; sh=np.maximum(sh,yy-.362); sh=np.maximum(sh,.045-yy); return smin(foot,sh,.032)
    lo=np.array([an[0]-.10,FL,an[2]-.10]); hi=np.array([an[0]+.12*1,FL+.38,an[2]+.27]); P,F=sdf(boot,lo,hi,.0024,3); P,F=big(P,F); P,F=fine(P,F,1); N=nr(P,F); q=loc(P); H=np.zeros(len(P)); Hf=cavity(P,F,40)
    cr=.0024*fbm(P,42,2)*S(.10,.14,q[:,2])*S(.23,.17,q[:,2])+.0030*np.sin(q[:,1]*150+3*fbm(P,16,5))*S(.08,.12,q[:,1])*S(.24,.15,q[:,1])*S(.05,.02,np.abs(q[:,2]-.055)); H+=cr
    cap_=0*S(.2105,.2125,q[:,2]+.010*(q[:,0]/.05)**2); H+=cap_*.0016-.0009*bump(q[:,2]+.010*(q[:,0]/.05)**2-.217,.0009); hc=S(.052,.050,q[:,2])*S(.075,.072,q[:,1]); H+=hc*.0014; H-=.0010*bump(q[:,2]-.105+.25*(q[:,1]-.03),.0011)*(q[:,1]<.095); top=q[:,1]-.362; H-=.0010*(bump(top+.018,.0012)+bump(top+.022,.0012))
    t_front=np.interp(P[:,1],[an[1],kn[1]],[an[0],kn[0]]); fx=np.where(q[:,1]<.10,q[:,0]-np.interp(q[:,2],kx,cxx),(P[:,0]-t_front)*sg); throat=(N@hd+N[:,1]*.6>.35)&(q[:,2]<.175)&(q[:,1]>.055); tongue=np.where(throat,S(.0125,.0105,np.abs(fx)),0); H+=.0016*fbm(P,26,7)*S(.10,.2,q[:,1])
    PP=P+N*H[:,None]; col=LEA*(1+.22*fbm(P,24,3)+.10*vn(P,170,5))[:,None]*(1-.25*np.clip(-(H+Hf)/.004,0,1))[:,None]; sc=S(.12,.5,fbm(P,50,7))*(cap_*.8+.35); col=col*(1-sc[:,None]*.45)+rgb(74,66,58)*sc[:,None]*.45; mud=np.clip(S(.075,.01,q[:,1])*.9+.6*fbm(P,20,9)-.25,0,1); snow=np.clip(S(.03,.012,q[:,1])*.7+S(.35,.6,N[:,1]+.4*fbm(P,30,4))*S(.10,.05,q[:,1])*.8+.4*fbm(P,40,8)-.45,0,1); col=col*(1-mud[:,None]*.8)+rgb(70,58,46)*mud[:,None]*.8; col=col*(1-snow[:,None])+rgb(206,214,224)*snow[:,None]; rg=.52+.35*np.maximum(mud,snow)
    LPx,LFx=np.zeros((0,3)),np.zeros((0,3),int)
    # sole and heel
    def sole(P): q=loc(P); z_=q[:,2]; w=np.interp(z_,kx,wd)+.0045; c=np.interp(z_,kx,cxx); e=np.maximum((np.abs(q[:,0]-c)-w),np.abs(z_-.140)-.149); th_=np.where(z_<.075,.0,.0085); return np.maximum(e,np.maximum(q[:,1]-.0165,th_-q[:,1]-0.002*0))
    SP,SF=sdf(lambda P:sole(P+[0,.0065,0]),lo-[0,.03,0],np.array([hi[0],FL+.03,hi[2]]),.0022,2); SC=rgb(48,40,34)*(1+.2*vn(SP,120,3))[:,None]; q2=loc(SP); sn=S(.0,.5,fbm(SP,40,2)); SC=SC*(1-sn[:,None]*.6)+rgb(190,196,204)*sn[:,None]*.6
    HPa=np.concatenate([PP,LPx,SP]); HFa=np.concatenate([F,LFx+len(PP),SF+len(PP)+len(LPx)]); ca=np.concatenate([col,np.tile(rgb(62,42,28),(len(LPx),1)),SC]); ra_=np.concatenate([rg,np.full(len(LPx),.8),np.full(len(SP),.9)])
    l1,f1=dec(P+N*(lap(H[:,None],F,8)+.0004),F,900,.3); l2,f2=dec(SP,SF,150,.3); L_=np.concatenate([l1,l2]); LF_=np.concatenate([f1,f2+len(l1)]); q=loc(L_); w=np.zeros((len(L_),B),np.float32); tt=S(.165,.215,q[:,2])*(q[:,1]<.09); up_=S(.07,.13,q[:,1])*S(.13,.07,q[:,2]); w[:,BI['toe1-1'+s]]=tt*.85; w[:,BI['lowerleg02'+s]]=up_*(1-tt*.85); w[:,BI['foot'+s]]=np.clip(1-w.sum(1),0,1); add('boot'+s[1],HPa,HFa,ca,ra_,0,L_,LF_,w,0,.9)
# ---------------------------------------------------------------- wool gloves
for s,sg in(('.L',1),('.R',-1)):
    hw=VW[body][:,[BI[n] for n in BN if n.startswith(('wrist','metacarpal','finger')) and n.endswith(s)]].sum(1); wr=j('wrist'+s); d=j('lowerarm02'+s)-wr; d/=np.linalg.norm(d); ok=(hw>.4)|(((V[body]-wr)@d<.085)&((V[body]-wr)@d>-.03)&(np.linalg.norm(V[body]-wr,axis=1)<.10)); f=BMf[ok[BMf].all(1)]; u_=np.unique(f); r=-np.ones(len(V),int); r[u_]=np.arange(len(u_)); P,F=V[u_],r[f]; P=P+nr(P,F)*.0030; P=lap(P,F,2,.3); L0,LF0=P,F; HP,HF=fine(P,F,2); N=nr(HP,HF); tt=(HP-wr)@d; H=.0006*np.sin(tt*2600)+.0007*np.sin(HP[:,0]*1900+HP[:,2]*900)*0+.0012*fbm(HP,60,3)+.0010*np.sin(np.arctan2(HP[:,2]-wr[2],HP[:,1]-wr[1])*34)*(tt>.012); c=rgb(92,94,88)*(1+.10*np.sin(tt*2600)+.16*fbm(HP,40,4))[:,None]; pal=S(.2,.7,N@PALM_ if False else -(N@d)*0)
    LP_,LF_=dec(L0,LF0,1050,.4); add('glove'+s[1],HP+N*H[:,None],HF,c,.96,0,LP_,LF_,skin(LP_,4),2,1.0)
# ---------------------------------------------------------------- what hangs off him
def item(name,fn,lo,hi,h,at,rotv,col,n,wt,rough=.93,metal=0,dens=1.,cl=0,det=None):
    from scipy.spatial.transform import Rotation as Ro
    P,F=sdf(fn,lo,hi,h); M=Ro.from_euler('YXZ',rotv).as_matrix(); lp,lf=dec(P,F,n,.3); N=nr(P,F); c=col(P,N,F) if callable(col) else cloth(P,F,col,len(name),.7); H=np.zeros(len(P)); mt=np.full(len(P),float(metal)); rg=np.full(len(P),float(rough))
    if det: H,c,rg,mt=det(P,N,H,c,rg,mt)
    T_=lambda Q:Q@M.T+np.asarray(at); L_=T_(lp); add(name,T_(P+N*H[:,None]),F,c,rg,mt,L_,lf,wt(L_) if callable(wt) else one(wt,len(L_)),cl,dens)
hang=lambda P:mix(len(P),spine05=.35,root=.65)
def bagdet(w,h,d,fl,straps=(0,)):
    def f(P,N,H,c,rg,mt):
        fr=P[:,2]>d*.35; H=H-.0010*(bump(np.abs(P[:,0])-w/2+.007,.0011)+bump(P[:,1]-(h/2-fl),.0014)*1.4)*fr+.0022*fbm(P,26,3)
        for sx in straps: st=S(.0125,.0112,np.abs(P[:,0]-sx))*(P[:,2]>0); H=H+st*.0030; c=c*(1-st[:,None]*.3)+WEB*.9*st[:,None]*.3; bk=S(.0105,.009,np.maximum(np.abs(P[:,0]-sx)*.62,np.abs(P[:,1]-(h/2-fl-.022))))*(P[:,2]>d*.3); hole=S(.006,.005,np.maximum(np.abs(P[:,0]-sx)*.62,np.abs(P[:,1]-(h/2-fl-.022))))*bk; H=H+bk*.0022-hole*.0018; c=np.where((bk>.5)[:,None]&(hole<.5)[:,None],rgb(96,84,54),c); mt=np.where((bk>.5)&(hole<.5),.7,mt); rg=np.where((bk>.5)&(hole<.5),.45,rg)
        return H,c*(1+weave(P,1100))[:,None],rg,mt
    return f
def can(P): e=np.hypot(P[:,0]/.068,(P[:,2]+.014*(P[:,0]/.068)**2)/.034); return np.maximum((e-1)*.034,np.abs(P[:,1])-.082)-.010
item('bottle',can,(-.09,-.10,-.06),(.09,.10,.06),.0024,bp(np.pi-.62,.046,BY-.098),(np.pi-.62,0,0),rgb(74,62,46),220,hang,det=bagdet(.15,.19,.06,.30,(0,)))
def spade(P): bl=np.maximum(np.maximum(np.abs(P[:,0])-.078*S(-.18,-.06,P[:,1])-.012,np.abs(P[:,1]+.075)-.095),np.abs(P[:,2]-.010*(P[:,0]/.08)**2)-.012)-.004; return bl
item('spade',spade,(-.11,-.20,-.04),(.11,.05,.05),.0026,bp(np.pi+.62,.022,BY-.035),(np.pi+.62,.04,0),WEB*1.05,200,lambda P:mix(len(P),root=.7,**{'upperleg01_R':.3}),det=bagdet(.17,.19,.03,.10,(0,)))
item('spadeshaft',lambda P:np.maximum(np.hypot(P[:,0],P[:,2])-.0155,np.abs(P[:,1]+.02)-.20),(-.03,-.23,-.03),(.03,.19,.03),.0024,bp(np.pi+.62,.040,BY-.17),(np.pi+.62,.04,0),lambda P,N,F:rgb(118,92,58)*(1+.2*np.sin(P[:,0]*900+3*fbm(P*[1,.1,1],60,2)))[:,None],70,lambda P:mix(len(P),root=.55,**{'upperleg01_R':.45}),.7)
def hol(P): return np.minimum(rb(P,(0,-.045,0),(.052,.215,.030),.012),rb(P,(.008,.052,.002),(.088,.080,.038),.014))
item('holster',hol,(-.06,-.17,-.03),(.07,.11,.04),.0022,bp(-1.55,.030,BY-.115),(-1.55,0,-.05),lambda P,N,F:LEA*(1.02+.22*fbm(P,30,2)-.3*bump(np.abs(P[:,1]-.012),.003))[:,None],190,lambda P:mix(len(P),root=.5,**{'upperleg01_R':.5}),.5,det=lambda P,N,H,c,rg,mt:(H-.0012*bump(P[:,1]-.012,.0016)+.0008*fbm(P,60,3),c,rg-.1*S(0,.5,fbm(P,40,4)),mt))
BR=rgb(92,82,62)
item('buckle',lambda P:rb(P,(0,0,.002),(.062,.046,.006),.003),(-.035,-.03,-.004),(.035,.03,.01),.0011,bp(0,.0045,BY),(0,0,0),lambda P,N,F:rgb(120,122,116)*(1-.3*S(.016,.012,np.hypot(P[:,0],P[:,1]))*(np.sin(np.arctan2(P[:,1],P[:,0])*9)>.2))[:,None],36,hang,.45,.6)
def tri3(P): return np.minimum.reduce([rb(P,(x_,0,.020),(.040,.074,.036),.007) for x_ in(-.043,0,.043)])
for a_,nm in((.62,'pouchL'),(-.62,'pouchR')): item(nm,tri3,(-.066,-.04,0),(.066,.04,.042),.0017,bp(a_,.003,BY-.012),(a_,0,0),lambda P,N,F:WEB*1.05*(1+.25*fbm(P,60,2)-.35*bump(P[:,1]-.012,.0022)+.5*(np.hypot(((P[:,0]+.0215)%.043)-.0215,P[:,1]+.020)<.0035))[:,None],150,hang,.55,det=lambda P,N,H,c,rg,mt:(H-.0012*bump(P[:,1]-.012,.0016)+.0015*S(.0045,.003,np.abs(((P[:,0]+.0215)%.043)-.0215))*(P[:,2]>.02),c,rg,mt))
def mag3(P): return np.minimum.reduce([rb(P,(x_,-.045,.017),(.034,.215,.030),.007) for x_ in(-.036,0,.036)])
for a_,nm in((.66,'magL'),(-.66,'magR')): item(nm,mag3,(-.058,-.16,0),(.058,.07,.036),.0022,bp(a_,.004,BY-.01),(a_,0,.10*np.sign(a_)),lambda P,N,F:rgb(96,90,66)*(1+.22*fbm(P,40,2)+weave(P,1000)-.3*bump(P[:,1]-.030,.0025))[:,None],140,lambda P:mix(len(P),root=.7,**{'upperleg01_'+('L' if a_>0 else 'R'):.3}),det=lambda P,N,H,c,rg,mt:(H-.0012*bump(P[:,1]-.030,.0016),c,rg,mt))
def gas(P): r=.060+.0018*np.sin(np.arctan2(P[:,0],P[:,2])*18)*(np.abs(P[:,1]+.01)<.085); e=np.hypot(P[:,0],P[:,2]); return np.minimum(np.maximum(e-r,np.abs(P[:,1]+.01)-.105)-.003,np.maximum(e-.0645,np.abs(P[:,1]-.108)-.016)-.003)
item('gascan',gas,(-.075,-.13,-.075),(.075,.135,.075),.0026,bp(np.pi+.30,.072,BY+.045),(np.pi+.30,0,1.05),lambda P,N,F:rgb(66,70,58)*(1+.2*fbm(P,30,2)-.3*(vn(P,60,3)>.55))[:,None],230,lambda P:mix(len(P),spine05=.7,root=.3),.6,.15,.7)
item('breadbag',lambda P:rb(P,(0,0,0),(.24,.20,.055),.022),(-.13,-.11,-.035),(.13,.11,.035),.0028,bp(np.pi-.95,.030,BY-.115),(np.pi-.95,0,0),rgb(98,98,78),230,hang,det=bagdet(.24,.20,.055,.12,(-.075,.075)))
item('zelt',lambda P:np.maximum(np.hypot(P[:,1],P[:,2])-.048-.003*np.sin(P[:,0]*60),np.abs(P[:,0])-.155)-.008,(-.17,-.065,-.065),(.17,.065,.065),.003,(0,.470,-.150),(0,0,0),lambda P,N,F:np.where((fbm(P,16,3)>.12)[:,None],rgb(84,72,48),np.where((fbm(P,16,8)>.10)[:,None],rgb(70,80,52),rgb(112,108,80)))*(1+.15*fbm(P,60,4)-.4*(np.abs(np.abs(P[:,0])-.095)<.008))[:,None],200,lambda P:mix(len(P),spine03=.4,spine02=.6),.95)
pickle.dump(PCS,open(OUT+'kit2.pkl','wb'))
