"""Writes the German set (../ger) from the paratrooper scripts: same methods, different tailoring."""
import os,re,shutil
S='/home/claude/trench/para/'; D='/home/claude/trench/ger/'; os.makedirs(D+'w',exist_ok=True)
rd=lambda f:open(S+f).read()
def wr(f,s): open(D+f,'w').write(s)
def rp(s,*prs):
    for a,b in prs: assert a in s,('missing',a[:80]); s=s.replace(a,b)
    return s
for f in('jacket','trousers'): shutil.copy(S+f'w/{f}.npz',D+f'w/{f}.npz')
wr('common.py',rp(rd('common.py'),("/para/w/","/ger/w/"))); wr('triras.py',rd('triras.py')); 
COL=("OD=rgb(86,88,60); OD2=rgb(83,81,56); WEB=rgb(110,104,70); WEB2=rgb(86,88,60); LEA=rgb(56,39,28);","OD=rgb(88,93,80); OD2=rgb(80,82,75); WEB=rgb(38,34,30); WEB2=rgb(42,38,33); LEA=rgb(36,32,29);")
b=rd('base.py'); wr('base.py',b.replace(*COL))
p=rd('pieces.py'); p=rp(p,COL,("(.092,.468,.126,.150,.052,.010,1)","(.090,.470,.116,.138,.046,.007,1)"),
 ("for yy in(.62,.53,.43,.33,.13): b=S(.0095,.0080,np.hypot(x-.024,y-yy)); H+=np.where(fr,b*.0016,0)","for yy in(.615,.530,.445,.360,.275,.125): b=S(.0095,.0080,np.hypot(x-.024,y-yy)); H+=np.where(fr,b*.0026,0); btn=np.maximum(btn,np.where(fr,b,0))"),
 ("rgb(52,50,34)*(1+.1*vn(HP,200,2))[:,None],col)","rgb(112,114,106)*(1+.1*vn(HP,200,2))[:,None],col)"),
 ("H+=np.where(m,d,0); btn=np.maximum(btn,np.where(m,bt,0))","pass"),("st=np.where(side,S(.0125,.011,np.abs(y+.222+.012*np.cos(th))),0)","st=np.zeros(len(HP))"),("H+=np.where(kn,.0016*S(.085,.081,np.abs(y+.335))-.0008*bump(np.abs(y+.335)-.077,.0012),0)","pass"))
i=p.index("q=(at>.0)&(x>0); pu="); k=p.index("\n",i)
p=p[:i]+"""str_=ep>.5; col[str_]=rgb(68,74,62); pip=(ep>.03)&(ep<=.6); col[pip]=rgb(104,108,96); dx,dy=x+.090,y-.566; wing=fr&(np.abs(dx)<.034)&(np.abs(dy-.004+.06*np.abs(dx))<.0045+.02*np.abs(dx)*(np.abs(dx)<.03))|(fr&(np.hypot(dx,(dy+.006)*.8)<.0065)); col[wing]=rgb(128,130,120); HQ=HQ+N*(wing*.0009)[:,None]"""+p[k:]
wr('pieces.py',p)
k_=rd('kit.py').replace("('Tully','Petrov')","('Mann','Vogt','Brandt')"); 
i=k_.index("fr=np.cos(u); sn=np.abs"); j=k_.index("\n",i)
k_=k_[:i]+"""fr=np.cos(u); vv=np.clip(v/.70,0,1)*np.pi/2; r=np.sin(vv)**.92; y=.106*np.cos(vv)**.95; t=np.clip((v-.70)/.30,0,1); side=1-S(.35,.86,fr); r=r+t**1.15*(.105*side+.150*(1-side)*np.clip(fr,0,1)); y=y-t**.9*(.021+.040*side+.006*np.clip(-fr,0,1)); P=np.stack([np.sin(u)*r*A*.985,y,np.cos(u)*r*Bz],-1); return P"""+k_[j:]
i=k_.index("\nscr=(fbm(P,34,3)"); k_=k_[:i]+"\nnet=net*0;st=st*0"+k_[i:]
k_=rp(k_,("C0=np.array([0,.851,.041])","C0=np.array([0,.862,.041])"),("H=np.maximum(net,sc)+.0004*vn(P,120,3)","H=.0004*vn(P,120,3)+.0012*sum(S(.0052,.0040,np.linalg.norm(P-helm(np.array([a_]),np.array([.60])),axis=1)) for a_ in(1.45,-1.45,np.pi))+.0011*bump(v-.985,.012); scr=scr*0>1"),("band=S(.9,.8,np.abs(P[:,1]+.0-.006)/.0085)","band=np.zeros(len(P))"),("paint=rgb(64,67,46)*(1","paint=rgb(60,65,56)*(1"),
 ("add('helmet',HP_+C0,HF_,np.r_[col,np.tile(rgb(58,54,42),(ex,1))],np.r_[rg,np.full(ex,.8)],0,LP_+C0,LF_,np.tile(W1,(len(LP_),1)),0,1.25)","""ug=col*(1+.10*fbm(P,70,6))[:,None]; rg=np.full(len(P),.70)
for nm_,c_ in(('helmet',ug),('helmetw',(lambda m:ug*(1-m)+rgb(168,172,172)*(1+.10*fbm(P,40,5)-.12*S(.2,.7,fbm(P,22,9)))[:,None]*m)((S(-.32,-.05,fbm(P,26,7)+.35*fbm(P,90,3))*S(1.0,.93,v)*(1-.6*(vn(P,170,4)>.55)))[:,None]))): add(nm_,HP_+C0,HF_,np.r_[c_,np.tile(rgb(58,50,40),(ex,1))],np.r_[rg,np.full(ex,.8)],0,LP_+C0,LF_,np.tile(W1,(len(LP_),1)),0,1.0)"""),
 ("shell(900,330)","shell(900,360)"),("900,330); LP_","900,360); LP_"),("shell(44,15)","shell(48,17)"),("lu,44,15)","lu,48,17)"),("WEB2*.95,lambda P:one('head'","rgb(48,38,30),lambda P:one('head'"),
 ("cc=cloth(HP,F,OD,2)","cc=cloth(HP,F,rgb(62,70,58),2)"),("rgb(116,106,74)*(1+.18","rgb(104,106,100)*(1+.18"),("rgb(60,56,40),cb)","rgb(92,90,84),cb)"))
# the field cap: wool, folded flap with two buttons, a long peak
i=k_.index("H=.0011*np.sin(u*88)"); j=k_.index("\n",i)
k_=k_[:i]+"""H=.0024*fbm(P,26,3)*S(.78,.4,v)-.0012*bump(v-.40+.05*np.cos(u),.006)+.0008*bump(np.sin(u*.5),.02)*S(.8,.6,v)-.0010*bump(v-.93,.004); P=P+N*H[:,None]+_c0; L_,LF_,lu,lv=cap(36,13); L_=L_+_c0; cc=cloth(P,F,rgb(84,90,78),3,.4); 
def peak(nu,nv):
    a,b=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); a,b=a.ravel(),b.ravel(); an=a*.98; edge=P[(v>.70)&(v<.80)]; ea=np.arctan2(edge[:,0]-_c0[0],edge[:,2]-_c0[2]); er=np.hypot(edge[:,0]-_c0[0],edge[:,2]-_c0[2]); r0=np.array([er[np.argsort(np.abs(ea-q))[:20]].mean() for q in an]); ext=.047*np.sqrt(np.clip(1-a**2,0,1))**.8; r=r0-.004+b*ext; yb=np.interp(np.abs(an),[0,1],[0,-.006]); Q=np.stack([np.sin(an)*r,_c0[1]-.004+yb-b*.016*np.sqrt(np.clip(1-a**2,0,1))-.010*np.abs(a)**2*b,np.cos(an)*r+_c0[2]],1); F_=grid(nu,nv,False); n_=np.cross(Q[F_[:,1]]-Q[F_[:,0]],Q[F_[:,2]]-Q[F_[:,0]]); F_=F_ if n_[:,1].sum()>0 else F_[:,::-1]; return Q,F_
q1,f1=peak(160,50); q2,f2=peak(12,4); dn=[0,-.0032,0]; HPc=np.r_[P,q1,q1+dn]; HFc=np.r_[F,f1+len(P),f1[:,::-1]+len(P)+len(q1)]; cp=cloth(q1,f1,rgb(80,86,74),5,.4); LPc=np.r_[L_,q2,q2+dn]; LFc=np.r_[LF_,f2+len(L_),f2[:,::-1]+len(L_)+len(q2)]; cc=np.where((np.minimum(np.hypot(P[:,0]-.010,P[:,1]-_c0[1]-.018),np.hypot(P[:,0]-.010,P[:,1]-_c0[1]-.002))<.0062)[:,None]&(P[:,2]>.08)[:,None],rgb(110,112,104),cc); add('fieldcap',HPc,HFc,np.r_[cc,cp,cp*.7],.96,0,LPc,LFc,one('head',len(LPc)),1)"""+k_[j:]
wr('kit.py',k_)
t=rd('kit2.py'); 
i=t.index("    # the laces"); j=t.index("    # sole and heel"); t=t[:i]+"    LPx,LFx=np.zeros((0,3)),np.zeros((0,3),int)\n"+t[j:]     # marching boots have none
t=rp(t,("ra=np.interp(yy,[.05,.09,.14,.20,.26,.34],[.036,.037,.039,.046,.054,.057])","ra=np.interp(yy,[.05,.09,.14,.20,.26,.37],[.040,.043,.047,.055,.062,.066])"),("sh=np.maximum(sh,yy-.322)","sh=np.maximum(sh,yy-.362)"),("FL+.34,an[2]+.27","FL+.38,an[2]+.27"),("top=q[:,1]-.322","top=q[:,1]-.362"),("H-=tongue*.0030; H-=np.where(throat,.0010*bump(np.abs(fx)-.026,.001),0)","H+=.0016*fbm(P,26,7)*S(.10,.2,q[:,1])"),("cap_=S(.2105,.2125","cap_=0*S(.2105,.2125"),("rgb(92,68,48)","rgb(74,66,58)"),("c=rgb(82,80,56)*(1+.10*np.sin(tt*2600)","c=rgb(92,94,88)*(1+.10*np.sin(tt*2600)"))
# keep: boots, gloves, helpers, spade, holster. Then what a landser hangs on himself
i=t.index("r_=bp(np.pi+.52,.012,BY-.10); item('musette'"); j=t.index("\ndef can(P)"); t=t[:i]+t[j+1:]
i=t.index("item('aid'"); j=t.index("def hol(P)"); t=t[:i]+t[j:]
i=t.index("def frag(P)"); j=t.index("pickle.dump(PCS"); t=t[:i]+"""BR=rgb(92,82,62)
item('buckle',lambda P:rb(P,(0,0,.002),(.062,.046,.006),.003),(-.035,-.03,-.004),(.035,.03,.01),.0011,bp(0,.0045,BY),(0,0,0),lambda P,N,F:rgb(120,122,116)*(1-.3*S(.016,.012,np.hypot(P[:,0],P[:,1]))*(np.sin(np.arctan2(P[:,1],P[:,0])*9)>.2))[:,None],36,hang,.45,.6)
def tri3(P): return np.minimum.reduce([rb(P,(x_,0,.020),(.040,.074,.036),.007) for x_ in(-.043,0,.043)])
for a_,nm in((.62,'pouchL'),(-.62,'pouchR')): item(nm,tri3,(-.066,-.04,0),(.066,.04,.042),.0017,bp(a_,.003,BY-.012),(a_,0,0),lambda P,N,F:WEB*1.05*(1+.25*fbm(P,60,2)-.35*bump(P[:,1]-.012,.0022)+.5*(np.hypot(((P[:,0]+.0215)%.043)-.0215,P[:,1]+.020)<.0035))[:,None],150,hang,.55,det=lambda P,N,H,c,rg,mt:(H-.0012*bump(P[:,1]-.012,.0016)+.0015*S(.0045,.003,np.abs(((P[:,0]+.0215)%.043)-.0215))*(P[:,2]>.02),c,rg,mt))
def mag3(P): return np.minimum.reduce([rb(P,(x_,-.045,.017),(.034,.215,.030),.007) for x_ in(-.036,0,.036)])
for a_,nm in((.66,'magL'),(-.66,'magR')): item(nm,mag3,(-.058,-.16,0),(.058,.07,.036),.0022,bp(a_,.004,BY-.01),(a_,0,.10*np.sign(a_)),lambda P,N,F:rgb(96,90,66)*(1+.22*fbm(P,40,2)+weave(P,1000)-.3*bump(P[:,1]-.030,.0025))[:,None],140,lambda P:mix(len(P),root=.7,**{'upperleg01_'+('L' if a_>0 else 'R'):.3}),det=lambda P,N,H,c,rg,mt:(H-.0012*bump(P[:,1]-.030,.0016),c,rg,mt))
def gas(P): r=.060+.0018*np.sin(np.arctan2(P[:,0],P[:,2])*18)*(np.abs(P[:,1]+.01)<.085); e=np.hypot(P[:,0],P[:,2]); return np.minimum(np.maximum(e-r,np.abs(P[:,1]+.01)-.105)-.003,np.maximum(e-.0645,np.abs(P[:,1]-.108)-.016)-.003)
item('gascan',gas,(-.075,-.13,-.075),(.075,.135,.075),.0026,bp(np.pi+.30,.072,BY+.045),(np.pi+.30,0,1.05),lambda P,N,F:rgb(66,70,58)*(1+.2*fbm(P,30,2)-.3*(vn(P,60,3)>.55))[:,None],230,lambda P:mix(len(P),spine05=.7,root=.3),.6,.15,.7)
item('breadbag',lambda P:rb(P,(0,0,0),(.24,.20,.055),.022),(-.13,-.11,-.035),(.13,.11,.035),.0028,bp(np.pi-.95,.030,BY-.115),(np.pi-.95,0,0),rgb(98,98,78),230,hang,det=bagdet(.24,.20,.055,.12,(-.075,.075)))
item('zelt',lambda P:np.maximum(np.hypot(P[:,1],P[:,2])-.048-.003*np.sin(P[:,0]*60),np.abs(P[:,0])-.155)-.008,(-.17,-.065,-.065),(.17,.065,.065),.003,(0,.470,-.150),(0,0,0),lambda P,N,F:np.where((fbm(P,16,3)>.12)[:,None],rgb(84,72,48),np.where((fbm(P,16,8)>.10)[:,None],rgb(70,80,52),rgb(112,108,80)))*(1+.15*fbm(P,60,4)-.4*(np.abs(np.abs(P[:,0])-.095)<.008))[:,None],200,lambda P:mix(len(P),spine03=.4,spine02=.6),.95)
"""+t[j:]
t=t.replace("item('canteen',can","item('bottle',can").replace("WEB*.98,240,hang,det=bagdet(.15,.19,.06,.095,(-.032,.032))","rgb(74,62,46),220,hang,det=bagdet(.15,.19,.06,.30,(0,))").replace("WEB*.92,220,lambda P:mix(len(P),root=.7","WEB*1.05,200,lambda P:mix(len(P),root=.7")
wr('kit2.py',t)
# faces: eight more men, drawn at random from the same anatomy but never the same way twice
h=rd('heads.py'); i=h.index("MEN={"); j=h.index("Q=QUADS['body']; QT_="); 
h=h[:i]+'''_r=np.random.default_rng(1944); MEN={}
_sh=['head-oval','head-round','head-square','head-rectangular','head-diamond','head-triangular','head-invertedtriangular']
_op=[('nose/nose-hump-incr',.8),('nose/nose-curve-convex',.6),('nose/nose-curve-concave',.5),('nose/nose-point-up',.5),('nose/nose-point-down',.5),('nose/nose-width2-incr',.6),('nose/nose-scale-vert-incr',.5),('nose/nose-scale-horiz-incr',.4),('nose/nose-flaring-incr',.5),('chin/chin-width-incr',.6),('chin/chin-prominent-incr',.6),('chin/chin-prominent-decr',.4),('chin/chin-height-incr',.5),('chin/chin-cleft-incr',.6),('chin/chin-triangle',.5),('*cheek-bones-incr',.8),('*cheek-volume-decr',.7),('*ear-wing-incr',.8),('*ear-scale-incr',.5),('mouth/mouth-scale-horiz-incr',.4),('mouth/mouth-upperlip-height-decr',.5),('mouth/mouth-laugh-lines-in',.6),('mouth/mouth-angles-down',.4),('head/head-scale-horiz-decr',.4),('head/head-scale-horiz-incr',.4),('head/head-fat-decr',.5),(E_+'eyebrows-left-down',.4),('*eye-scale-decr',.3),('forehead/forehead-trans-forward',.3)]
for q_,(n_,age,hr,bd,ey) in enumerate((('Mann',.05,(96,74,48),.4,(98,122,140)),('Vogt',.14,(70,52,36),.9,(86,104,96)),('Krause',.0,(150,122,78),.1,(110,138,152)),('Lenz',.09,(52,40,30),.7,(74,62,46)),('Brandt',.18,(84,74,64),.8,(96,112,118)),('Weiss',.04,(124,96,60),.45,(92,120,112)),('Rehn',.11,(44,36,30),1.0,(70,58,44)),('Falk',.07,(110,76,46),.6,(104,128,134)))):
    rec={'head/'+_sh[q_%7]:_r.uniform(.35,.6)}; 
    for k_ in _r.choice(len(_op),8,replace=False): a_,w_=_op[k_]; rec[a_]=_r.uniform(.5,1)*w_
    if E_+'eyebrows-left-down' in rec: rec[E_+'eyebrows-right-down']=rec[E_+'eyebrows-left-down']
    sk=[('young_caucasian_male',.8),('young_caucasian_male2',.8),('middleage_caucasian_male',.8)][q_%3]; sk=sk if age<.1 else ('middleage_caucasian_male',.75); MEN[n_]=dict(rec=rec,age=age,skin=(sk,('old_caucasian_male',.2)) if age>.08 else (sk,('young_caucasian_male2' if sk[0]!='young_caucasian_male2' else 'young_caucasian_male',.2)),hair=hr,beard=bd,bc=tuple(int(c*1.05) for c in hr),brow=_r.uniform(.8,1.15),red=_r.uniform(.7,1.1),eye=ey,fr=.5 if q_==5 else 0)
'''+h[j:]; h=re.sub(r"nm==?'(Petrov|Kowalski)'","False",h); wr('heads.py',h)
B=rd('bake.py'); i=B.index("# the doctor's spectacles"); j=B.index("# legs a little leaner")
B=B[:i]+"USE=set(' '.join(['jacket trousers collar bootL bootR gloveL gloveR belt suspL suspR buckle pouchL pouchR magL magR helmet helmetw fieldcap chinstrap scarf gascan breadbag bottle zelt spade spadeshaft holster']).split()); PC=[p for p in PC if p['name'] in USE]\n"+B[j:]
B=rp(B,("for n in('jacket','knife','holster','canteen')","for n in('jacket','holster')"),("by['knife']['HP']=by['knife']['HP']+np.float32([.014,0,0]); by['knife']['LP']=by['knife']['LP']+[.014,0,0]\n",""),("'para.webp'","'heer.webp'"),("'para_n.webp'","'heer_n.webp'"),("'para_o.webp'","'heer_o.webp'"),("'para_h.webp'","'heer_h.webp'"),("'para_hn.webp'","'heer_hn.webp'"),("/tmp/para_geo.npz","/tmp/heer_geo.npz"),("/tmp/para_idx.json","/tmp/heer_idx.json"),("(['pouches'] if nm not in('Vance','Brooks') else [])+wear","['buckle']+wear"),("('helmet','knitcap','scarf')","('helmet','helmetw','fieldcap','scarf')"),("'helmet' in wear else .885","('helmet' in wear or 'helmetw' in wear) else .885"))
# trousers go inside the boots
B=B.replace("q=(1-.18*m*S(-.42,-.22,y)-(.04 if US else 0)*m)","q=(1-.15*m*S(-.42,-.22,y))*(1-m*.55*S(-.455,-.50,y))")
i=B.index("OUTFIT={"); j=B.index("\n",i); O="OUTFIT={'Mann':'helmetw chinstrap pouchL pouchR gascan breadbag bottle','Vogt':'fieldcap scarf pouchL pouchR breadbag bottle zelt','Krause':'helmet chinstrap pouchL pouchR gascan spade spadeshaft','Lenz':'helmet scarf magL magR gascan breadbag bottle','Brandt':'fieldcap holster magL breadbag','Weiss':'helmetw scarf pouchL pouchR zelt gascan bottle','Rehn':'helmet chinstrap holster gascan breadbag spade spadeshaft','Falk':'helmetw scarf magL magR zelt breadbag bottle'}"
B=B[:i]+O+B[j:]; wr('bake.py',B)
r=rd('run.sh') ; r=r.replace('trench/para','trench/ger').replace('/tmp/para_geo','/tmp/heer_geo').replace("cp para/pack.mjs _packp.mjs && node _packp.mjs","sed 's#/tmp/para_idx#/tmp/heer_idx#' para/pack.mjs > _packp.mjs && node _packp.mjs heer"); wr('run.sh',r)
