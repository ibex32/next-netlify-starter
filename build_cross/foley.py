"""Bakes art/foley.json and art/bed.json: every battlefield sound that used to be synthesised, rebuilt by cutting and layering openly licensed (CC0) recordings.
Run: python3 -I cx/foley.py   (reads /home/claude/dl/sfx, writes site/art). Sources are listed in site/credits.txt."""
import sys,json,base64,subprocess,os,re,glob,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
S='/home/claude/dl/sfx/'; E=lambda n:S+f'opengameart-sound-effect{"-"+str(n) if n>1 else ""}/'; OUT='/home/claude/trench/site/art/'; FLD='/home/claude/trench/site/snd/'; sr=44100; R=np.random.default_rng(1944)
used=set(); _c={}
def ld(p):
    if p in _c: return _c[p]
    q=p if p.startswith('/') else S+p; g=glob.glob(glob.escape(q)) or glob.glob(q)
    assert g,('no file',p); f=g[0]
    if '/dl/sfx/' in f: used.add('/'.join(f.replace(S,'').split('/')[:2]) if 'opengameart' in f else '/'.join(f.replace(S,'').split('/')[:4]))
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'<f4').astype('f8'); _c[p]=x-x.mean(); return _c[p]
def fx(d,pat):
    L=sorted(f for f in glob.glob(E(d)+'**/*',recursive=True) if os.path.isfile(f) and re.search(pat,f.replace(E(d),''),re.I) and not f.endswith(('.txt','.asd','.pdf','.csv','.html','.md'))); assert L,(d,pat); return L
KN=S+'free-sfx-library/sounds/'
def kn(pat): L=sorted(f for f in glob.glob(KN+'**/*.ogg',recursive=True) if re.search(pat,f)); assert L,pat; return L
hp=lambda x,f,o=2:sosfilt(butter(o,f,'highpass',fs=sr,output='sos'),x)
lp=lambda x,f,o=2:sosfilt(butter(o,min(f,sr*.46),fs=sr,output='sos'),x)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,min(b,sr*.46)],'bandpass',fs=sr,output='sos'),x)
sec=lambda s:int(s*sr)
def rs(x,k):                                  # play faster (k>1) or slower
    if abs(k-1)<1e-3: return x.copy()
    x=lp(x,sr*.46/k,4) if k>1.05 else x; t=np.arange(0,len(x)-1,k); return np.interp(t,np.arange(len(x)),x)
def warp(x,rate):                             # rate: array of speeds, one per output sample
    p=np.cumsum(rate); p=p[p<len(x)-1]; return np.interp(p,np.arange(len(x)),x)
def fd(x,a=.002,b=.02): x=x.copy(); n=min(sec(a),len(x)); m=min(sec(b),len(x)); x[:n]*=np.linspace(0,1,n); x[len(x)-m:]*=np.linspace(1,0,m)**1.5; return x
def cut(p,t0,d,a=.002,b=.03): x=ld(p) if isinstance(p,str) else p; return fd(x[max(0,sec(t0)):sec(t0+d)],a,b)
pk=lambda x,g=1.:x/(abs(x).max()+1e-9)*g
def trim(x,db=-42):                           # lose silence at both ends
    e=abs(x); t=e.max()*10**(db/20); i=np.flatnonzero(e>t); return fd(x[max(0,i[0]-60):i[-1]+200],.0008,.03) if len(i) else x
class Mix:
    def __init__(s,d): s.o=np.zeros(sec(d))
    def add(s,x,t=0.,g=1.):
        i=max(0,sec(t)); n=min(len(x),len(s.o)-i)
        if n>0: s.o[i:i+n]+=x[:n]*g
        return s
ex=lambda n,k:np.exp(-np.arange(n)/sr/k)
u=lambda a,b:float(R.uniform(a,b)); ch=lambda L:L[int(R.integers(len(L)))]
def bag(L):                                   # deals a list out without repeats until it is used up
    q=[]
    def f():
        nonlocal q
        if not q: q=[L[i] for i in R.permutation(len(L))]
        return q.pop()
    return f
def loud(x,ms=50): y=sosfilt(butter(3,[220,14000],'bandpass',fs=sr,output='sos'),x); n=sec(ms/1000); y=np.pad(y,(n,n)); c=np.cumsum(y**2); return 10*np.log10(((c[n:]-c[:-n])/n).max()+1e-12)
def soft(x,k=1.): return np.tanh(x*k)/np.tanh(k)
# ---- a fir wood under snow, heard as an echo: thousands of trunks each throwing a little back, the high end soaked up by the snow, then the far tree line
def wood_ir(d=1.8,first=.012,line=.42):
    n=sec(d); o=np.zeros(n); t=np.arange(n)/sr
    for _ in range(2600): q=first+R.gamma(1.3,.16); i=sec(q); i<n and o.__setitem__(i,o[i]+R.choice([-1,1])*u(.2,1)*np.exp(-q/.22)*min(1,q/.05))
    y=np.zeros(n); e=[(180,.42),(600,.33),(1800,.2),(5200,.1)]; lo=60
    for f,k in e: y+=bp(o,lo,f)*np.exp(-t/k)*{180:1.6,600:1.3,1800:1.,5200:.6}[f]; lo=f
    for q,g in((line,.9),(line*1.55,.5),(line*2.2,.3)): m=sec(.34); s=lp(R.standard_normal(m),800)*np.hanning(m)*g*.022; i=sec(q); y[i:i+m]+=s[:max(0,n-i)][:len(y[i:i+m])]
    return y/np.sqrt((y**2).sum())
IR=[wood_ir(),wood_ir(2.2,.02,.55)]
def verb(x,g=.3,k=0,tail=1.4): w=fftconvolve(x,IR[k]); o=np.zeros(min(len(w),len(x)+sec(tail))); o[:len(x)]+=x; o+=w[:len(o)]*g; return fd(o,.0005,.25)
P={}
def out(name,L,db,peak=.97):                 # every variant of a sound lands at the same loudness
    r=[]
    for x in L:
        x=x-np.mean(x); y=x*10**((db-loud(x))/20); a=abs(y); r.append(np.where(a<.7,y,np.sign(y)*(.7+(peak-.7)*np.tanh((a-.7)/(peak-.7)))))
    P[name]=r
# ================= your feet, and theirs
shoe=bag(fx(12,r'41-snow-shoe.*flac')); grav=bag(fx(12,r'42-snow-and-gravel.*flac')); dry=bag(fx(12,r'4-dry-snow.*flac')); ks=bag(kn('footstep_snow')); cl=bag(kn(r'rpgaudio.*/cloth\d')); belt=bag(kn('clothBelt|beltHandle')); buck=bag(fx(11,'belt-buckle')); lea=bag(fx(11,'quiver-leather-squeeze')); punch=bag(kn('impactPunch_(heavy|medium)')); soft_=bag(kn('impactSoft_(heavy|medium)'))
def step(own):
    m=Mix(.62); a=trim(ld(shoe()),-34); a=rs(a,u(1.15,1.45)); m.add(pk(hp(a[:sec(.42)],90)),0,1.)
    m.add(pk(hp(rs(trim(ld(grav()),-30),u(1.0,1.2)),260)),u(0,.02),.45); m.add(pk(lp(rs(ld(soft_()),u(.7,.9)),380)),.012,.55)
    if own: m.add(pk(hp(ld(cl()),200)),u(.05,.14),.22); R.random()<.5 and m.add(pk(hp(ld(belt()),900)),u(.08,.2),.10)
    return fd(m.o,.002,.12)
out('stepo',[step(1) for _ in range(9)],-19); out('step',[step(0) for _ in range(9)],-18)
def crunch(d,n,g=1.,k=1.1):                   # snow and frozen crumbs being pushed about
    m=Mix(d+.3)
    for i in range(n): t=d*(i+u(0,.6))/n; m.add(fd(pk(hp(rs(trim(ld(shoe() if R.random()<.7 else grav()),-36),u(.9,1.3)*k),120)),.01,.22),t,g*u(.45,1))
    return m.o
out('drag',[fd(soft(crunch(.9,5)*.7+pk(np.resize(lp(ld(cl()),2500),sec(1.2)))*.18),.06,.3) for _ in range(4)],-19)
def drop():                                   # down into a hole: boots, coat, webbing, a rifle knocking
    m=Mix(1.25); m.add(pk(lp(rs(ld(soft_()),.62),500)),.05,1.); m.add(pk(lp(rs(ld(punch()),.7),420)),.052,.6); m.add(crunch(.5,4),.03,.75); m.add(pk(ld(cl())),.0,.4); m.add(pk(hp(ld(belt()),500)),.16,.22); m.add(pk(hp(ld(buck()),900)),u(.2,.34),.12); m.add(pk(hp(rs(ld(lea()),.8),250)),.3,.12); return m.o
out('drop',[drop() for _ in range(4)],-15)
def gear():
    m=Mix(.8); m.add(pk(ld(cl())),0,.8); m.add(pk(hp(ld(belt()),500)),u(.02,.15),.42); m.add(pk(hp(ld(buck()),900)),u(.1,.3),.16); m.add(pk(hp(rs(ld(lea()),.85),300)),u(.05,.2),.18); return m.o
out('gear',[gear() for _ in range(6)],-23)
out('stock',[Mix(.32).add(pk(lp(ld(punch()),700)),0,.6).add(pk(ld(cl())),0,.8).add(pk(hp(ld(belt()),700)),.05,.15).o for _ in range(4)],-21)
plank=bag(kn('impact(Wood_(heavy|medium)|Plank_medium)')); out('rest',[Mix(.35).add(pk(lp(rs(ld(plank()),u(.95,1.2)),2600)),0,.7).add(pk(hp(rs(ld(ks()),1.3),300)),.02,.5).o for _ in range(4)],-20)
# ================= earth, wood, steel
mine=bag(kn('impactMining')); mud=bag(fx(10,r'25-cc0-mud.*ogg')); fall=bag(fx(10,r'bfh1_falling_0[2-6]')); rock=bag(fx(10,r'bfh1_(rock_breaking|breaking)')); hit=bag(fx(10,r'bfh1_hit_(02|06|07|08|12)')); wd=bag(fx(12,r'35-wooden.*impactwood')); crk=bag(fx(12,r'35-wooden.*crack')); mp=bag(kn('impactPlate_heavy')); clg=bag(fx(11,r'33-metal-clang.*#(8|10|11|13|15|18|21|22|23|25|26)\.wav'))
def clods(d,n,t0=.05,sh=1.7):                 # what was thrown up, coming down again
    m=Mix(d)
    for _ in range(n):
        t=t0+R.gamma(sh,d*.17); s=ld(ch([mud,ks,grav])()) ; s=trim(s,-26)[:sec(u(.03,.11))]; m.add(pk(bp(rs(fd(s,.001,.02),u(.8,1.7)),160,u(2200,7000))),t,u(.08,.5)*np.exp(-t/d*2.4))
    return m.o
def dirt():
    m=Mix(.8); a=rs(ld(mine()),u(.9,1.2)); m.add(pk(a*ex(len(a),.09)),0,.8); b=rs(ld(hit()),u(1.1,1.5)); m.add(pk(lp(b,1400)*ex(len(b),.06)),0,.8); m.add(clods(.75,16,.04),0,.9); m.add(pk(hp(rs(ld(ks()),1.2),200)),.005,.6); return m.o
out('dirt',[dirt() for _ in range(8)],-16)
out('rain',[fd(clods(2.6,130,.1,2.2),.05,.6) for _ in range(4)],-19)
def bark(): a=rs(cut(wd(),0,1.0),u(1.05,1.4)); a=a[np.argmax(abs(a))-60 if np.argmax(abs(a))>60 else 0:]; m=Mix(.55); m.add(pk(a*ex(len(a),.13)),0,1.); c=trim(ld(crk()),-30); m.add(pk(hp(rs(c[:sec(.3)],u(1.2,1.6)),500)),.015,.35); return m.o
out('wood',[bark() for _ in range(8)],-15)
def twig(): c=trim(ld(crk()),-30); i=int(np.argmax(abs(c))); c=c[max(0,i-300):i+sec(.18)]; return Mix(.4).add(pk(hp(rs(c,u(1.3,1.9)),500)),0,1.).add(pk(hp(ld(ks()),200)),.03,.3).o
out('twig',[twig() for _ in range(5)],-20)
def tang(): c=ld(clg()); i=int(np.argmax(abs(c))); c=rs(c[max(0,i-60):i+sec(.7)],u(.8,1.1)); p=rs(ld(mp()),u(.9,1.2)); return Mix(.8).add(pk(c*ex(len(c),.12)),0,.8).add(pk(p),0,.9).o
out('tang',[tang() for _ in range(6)],-13)
def helm(): c=ld(clg()); i=int(np.argmax(abs(c))); c=c[max(0,i-60):i+sec(.5)]; return Mix(.55).add(pk(bp(rs(c,.9),500,5200)*ex(len(rs(c,.9)),.05)),0,.9).add(pk(rs(ld(mp()),1.1)),0,.6).add(pk(lp(ld(punch()),500)),0,.5).o
out('helm',[helm() for _ in range(3)],-11)
pg=fx(11,r'31-pings.*#(1|2|3|4|10|11|25|26)\.wav')
def ric():                                    # a real ringing sliver of steel, bent down in pitch and chopped as it tumbles away
    a=ld(ch(pg)); i=int(np.argmax(abs(a))); a=np.concatenate([a[i:i+sec(1.6)]]); a=a/(np.sqrt(np.convolve(a**2,np.ones(900)/900,'same'))+abs(a).max()*.004); n=sec(.85); t=np.arange(n)/sr; k=u(.16,.3); y=warp(np.resize(a,sec(3)),k+k*1.7*np.exp(-t/.2)); n=min(n,len(y)); t=t[:n]; w=u(28,46)
    air=bp(cut('opengameart-sound-effect-3/air-whoosh/whoosh2_0.wav',1.,1.2),700,3800); air=pk(air)[:n]; y=pk(bp(y[:n],500,5200))*(.6+.4*np.sin(2*np.pi*w*t*(1-.25*t)))*np.exp(-t/.2)*np.minimum(1,t/.006); o=Mix(.9).add(y,0,.7).add(np.pad(air,(0,max(0,n-len(air))))[:n]*np.exp(-t/.16),0,.5); h=rs(ld(mine()),1.4); o.add(pk(h*ex(len(h),.02)),0,.7); return fd(o.o,.0005,.15)
out('ric',[ric() for _ in range(6)],-15)
# ================= the clip, the bolt, the magazine
eq1=E(11)+'equipment-click/equipmentclick.wav'; eq2=E(11)+'equipment-clicks-ii/equipmentclicks.wav'; eq3=E(11)+'equipment-clicks-iii/equipment_clicks3.wav'; G9=E(9)+'gun-reload-sounds/'; AR=G9+'assaultriflereload1_0.wav'; GR=G9+'gunreload1.wav'; SC=G9+'shotguncock_0.wav'
RL=fx(9,'handgun-reload.*reload.wav')[0]; SH=os.path.dirname(fx(9,'shotgunsounds.*Rack.mp3')[0])+'/'; RK=SH+'Rack.mp3'; CH=SH+'Shell in Chamber.mp3'; FS=SH+'First Shell.mp3'; SS=SH+'Subsequent Shells.mp3'; S4=SH+'4 Shell Reload.mp3'; CP1,CP2,SB=[E(9)+'gun-reload-sound-effects/'+f for f in('clipload1.wav','clipload2.wav','singlebullet1.wav')]; LK=fx(11,'gun-reload-lock')[0]; CLASP=fx(3,'small_metal_clasp')[0]; TOY=fx(3,'shotgun-reloading.wav')[0]; GR1,GR2=fx(9,r'gun_reload\.[12]\.ogg')
ck=lambda:bag([cut(eq1,1.085,.12),cut(eq1,2.265,.1),cut(eq1,2.55,.12),cut(eq2,.13,.12),cut(eq2,2.055,.12),cut(eq2,2.38,.12),cut(eq2,3.915,.14),cut(eq2,5.5,.12),cut(eq3,.875,.12),cut(eq3,1.515,.12),cut(eq3,2.85,.12),cut(eq3,3.725,.12),cut(eq3,4.335,.12),cut(eq3,6.395,.1)])
ck=ck()
def weight(f=170,g=.6):  x=rs(ld(soft_()),u(.75,.95)); return pk(bp(x,90,f*3)*ex(len(x),.035),g)      # the mass of the gun behind the click
# (name, where, length, speed) for each gun: 0 colt 1 garand 2 thompson 3 bar 4 machine gun 5 springfield
H={ 'magout':{0:[(GR,.12,.22,1.2),(RL,.08,.16,1.)],1:[(CP2,.03,.16,.95),(FS,.35,.2,1.05)],2:[(AR,.22,.2,.95),(TOY,.34,.14,.9)],3:[(AR,.22,.22,.8),(FS,.35,.22,.82)],4:[(GR2,.12,.3,.85),(S4,.06,.24,.8)],5:[(CH,.5,.24,1.05),(SS,.66,.2,1.)]},
    'magin':{0:[(RL,.64,.16,1.1),(AR,1.03,.13,1.2)],1:[(CP1,.03,.2,.9),(FS,.47,.25,.95),(CP2,.05,.15,.85)],2:[(AR,1.03,.14,1.),(AR,1.26,.2,1.)],3:[(AR,1.03,.14,.82),(AR,1.26,.22,.8)],4:[(S4,1.14,.36,.85),(GR1,.2,.2,.78)],5:[(CP1,.04,.2,1.05),(SB,.09,.16,1.),(FS,.35,.2,1.1)]},
    'rackb':{0:[(SC,.045,.16,1.15)],1:[(RK,.62,.19,1.05)],2:[(CH,1.07,.14,1.)],3:[(RK,.62,.19,.82)],4:[(RK,.62,.2,.72)],5:[(CH,.68,.13,1.1),(RK,.63,.17,1.15)]},
    'rackf':{0:[(SC,.21,.2,1.15)],1:[(RK,.815,.22,1.05),(CP2,.07,.1,.9)],2:[(CH,1.145,.2,1.)],3:[(RK,.815,.24,.82)],4:[(RK,.815,.26,.72)],5:[(RK,.815,.18,1.2),(CLASP,.11,.07,.9)]} }
heavy={0:.35,1:.65,2:.55,3:.8,4:.95,5:.55}
def hand(kind,g):
    L=H[kind][g]; m=Mix(.62); t=0
    for i,(f,a,d,k) in enumerate(L):
        x=rs(cut(f,a,d,.002,.04),k*u(.95,1.06)); m.add(pk(hp(x,140)),t,[.9,1.,.8][i]); t0=t; t+=len(x)/sr*u(.62,.8)
    m.add(weight(170,heavy[g]*{'magout':.35,'magin':.7,'rackb':.4,'rackf':.8}[kind]),t0+.004); 
    if R.random()<.8: m.add(pk(rs(ck(),u(.8,1.05)*(1.1-.25*heavy[g]))),u(.0,.05)+t0,.32)
    return fd(m.o,.001,.08)
for k,db in(('magout',-18.),('magin',-16.5),('rackb',-16.),('rackf',-15.)):
    for g in range(6): out(f'{k}_{g}',[hand(k,g) for _ in range(3)],db)
out('click',[Mix(.16).add(pk(hp(rs(ck(),u(.95,1.15)),200)),0,1.).add(weight(200,.25),0).o for _ in range(6)],-19)
coin=bag(fx(9,r'12-coin.*ogg'))
def top(x): i=int(np.argmax(abs(x))); return fd(x[max(0,i-50):],.0005,.05)
def land(): return Mix(.34).add(pk(bp(rs(top(ld(coin())),u(.42,.58)),700,7000)),0,.5).add(pk(hp(rs(ld(ks()),1.4),200)),.004,.55).o       # a clip dropping onto trodden snow
out('clank',[land() for _ in range(5)],-17)
def ping(f,k,h):                              # the clip flung out: bolt lock, spring steel ringing, then it lands
    a=ld(f); i=int(np.argmax(abs(a))); a=rs(a[max(0,i-20):i+sec(1.4)],k); b=ld(h); j=int(np.argmax(abs(b))); b=rs(b[max(0,j-20):j+sec(1.)],k*1.18); m=Mix(1.25); m.add(pk(hp(cut(CP2,.07,.1),600)),0,.35); m.add(pk(bp(a,1200,11000)*ex(len(a),.20)),.014,1.); m.add(pk(bp(b,1500,11000)*ex(len(b),.13)),.014,.5); m.add(land(),u(.52,.62),.16); return m.o
PG={re.search(r'#(\d+)\.wav',f).group(1):f for f in fx(11,r'31-pings.*wav')}
out('ping0',[ping(PG['1'],u(.5,.54),PG['2']) for _ in range(2)],-12.5); out('ping1',[ping(PG['2'],u(.42,.46),PG['3']) for _ in range(2)],-12.); out('ping2',[ping(PG['3'],u(.56,.6),PG['1']) for _ in range(2)],-12.)
key=bag(fx(10,r'keys_0[2-7]')); out('pin',[Mix(.4).add(pk(rs(cut(CLASP,.12,.07),.85)),0,.9).add(pk(fd(hp(rs(top(ld(coin())),.75),1500)[:sec(.25)],.001,.12)),.05,.35).o for _ in range(3)],-19)
out('lever',[Mix(.5).add(pk(bp(rs(top(ld(coin())),u(.5,.62)),800,9000)),0,1.).add(pk(rs(ck(),1.1)),0,.7).o for _ in range(4)],-16)
# ================= bodies
wet=bag(fx(12,r'12-wet-towel.*flac')); thw=bag(fx(10,r'thwack-0[2-8]')); brk=bag(fx(12,r'5-break-crunch'))
def body():                                   # a man going down in snow with his kit on
    m=Mix(1.1); m.add(pk(lp(rs(ld(punch()),u(.55,.7)),380)),0,1.); m.add(pk(lp(rs(ld(wet()),u(.65,.8)),1500)),.004,.45); m.add(crunch(.32,3),.0,.6); m.add(pk(ld(cl())),.02,.35); m.add(pk(lp(rs(ld(punch()),u(.6,.8)),500)),u(.13,.22),.42); m.add(pk(hp(ld(belt()),500)),u(.1,.2),.25); m.add(pk(hp(ld(buck()),900)),u(.15,.4),.16); R.random()<.6 and m.add(pk(bp(rs(ld(plank()),1.1),200,3000)),u(.18,.36),.2); return m.o
out('sack',[body() for _ in range(8)],-15)
out('thwack',[Mix(.42).add(pk(rs(ld(thw()),u(.8,.95))),0,.8).add(pk(lp(rs(ld(punch()),.8),600)),0,.9).add(pk(lp(rs(ld(brk())[:sec(.4)],1.2),3200)),.004,.28).add(pk(ld(cl())),0,.3).o for _ in range(5)],-14)
out('hurt',[Mix(.5).add(pk(lp(rs(ld(punch()),u(.7,.85)),700)),0,1.).add(pk(lp(rs(ld(wet()),.9),1800)),.002,.45).add(pk(ld(cl())),.01,.4).o for _ in range(4)],-14)
grunt=[f for f in fx(11,r'male-gruntyelling.*/(3grunt[1-6]|2yell(1|5|8|10)|1yell(2|4|9))\.wav')]
def pain(f): x=trim(ld(f),-30); return verb(pk(hp(rs(x[:sec(1.3)],u(.93,1.03)),110)),.10,0,.6)
out('pain',[pain(f) for f in grunt],-15)
# ================= breath, heart
B0=fx(10,'breathing-tired.*wav')[0]
def breath(i,k,form):                         # the three real breaths, slowed or hurried, each a slightly different man-moment
    a,b=[(.10,.62),(1.33,.50),(2.44,.62)][i]; x=cut(B0,a,b,.06,.18); x=hp(x,260,4); x=rs(x,k); x=pk(x); hush=bp(x,900,5200); return Mix(len(x)/sr+.05).add(lp(x,5200),0,.8).add(hush,0,form).o
def inout(i,k): q=breath(i,k*1.12,.9); o=breath((i+1)%3,k*.92,.35); m=Mix((len(q)+len(o))/sr+.12); m.add(q,0,.42); m.add(o,len(q)/sr+.06,1.); return fd(m.o,.03,.15)
out('breath',[inout(i%3,k) for i,k in enumerate((.9,.97,.86,1.02,.93,.99))],-15); out('shiv',[fd(breath(i%3,1.7+.1*i,1.1),.01,.08) for i in range(5)],-17)
HB=fx(11,'heartbeat_slow_0.wav')[0]; hb=ld(HB); out('heart',[Mix(.75).add(pk(hp(soft(pk(hb[:sec(.7)]),2.6),30)),0,1.).o],-30)
# ================= air
wh='opengameart-sound-effect-3/air-whoosh/whoosh2_0.wav'
def swish(k,d): x=bp(cut(wh,u(.6,2.6),1.6,.01,.05),350,5200); x=rs(x,k); n=min(len(x),sec(d)); t=np.arange(n)/n; return pk(x[:n]*np.sin(np.pi*t**.7)**2)
out('swish',[swish(u(1.,1.5),u(.24,.36)) for _ in range(6)],-20)
def whizz():                                  # torn air pulled past the ear, falling in pitch as it goes
    x=ld(wh); x=bp(x,900,9000); i=sec(u(.6,2.2)); n=sec(.42); t=np.arange(n)/sr; k=1/(1+np.exp((t-.07)*46)); y=warp(x[i:],.75+1.5*k); y=y[:n]; e=np.where(t<.07,np.exp(-((t-.07)/.028)**2),np.exp(-(t-.07)/.07))[:len(y)]; f=1+.35*np.sin(2*np.pi*u(70,130)*t[:len(y)]); return fd(pk(y*e*f),.001,.08)
out('whizz',[whizz() for _ in range(8)],-14.5)
LA=fx(12,'rocket-launch.*launch.wav')[0]; W1=fx(11,r'(^|/)wind/(.*/)?Wind\.ogg$')[0]; ST=fx(8,'storm-arwen.*flac')[0]
def incoming():                               # a shell coming in: the rush of a rocket recording and a real wind whistle, both sliding down
    n=sec(1.6); t=np.arange(n)/sr; r=bp(cut(LA,2.4,3.2),260,4200); r=pk(warp(r,1.45-.62*(t/1.6)))[:n]; w=ld(W1)[sec(1.6):sec(5.2)]; w=w/(np.sqrt(np.convolve(w**2,np.ones(4000)/4000,'same'))+1e-6); w=pk(warp(bp(np.resize(w,sec(8)),420,2600),2.1-1.05*(t/1.6)))[:n]; flut=1+.35*np.sin(2*np.pi*(21*t+2*np.sin(2*np.pi*1.3*t+u(0,6)))); a=(t/1.6)**2.3; o=(r*.9*flut+w*.5)*a; return fd(verb(o,.18,0,.05)[:n],.05,.012)
out('whistle',[incoming() for _ in range(5)],-9.)
# ================= shells, grenades, the bazooka
NV=fx(12,r'WaterSurfaceExplosion0[1-8]\.wav'); CX=fx(11,'chunky-explosion.*mp3')[0]; CF=fx(9,'cannon-fire.*ogg')[0]; EX=fx(9,r'explosions-4.*ogg|explosion-8.*(ogg|wav)'); BG=fx(9,r'25-cc0-bang.*(bang_0[36]|bang_01|cannon_02|fw_06)'); FAR=fx(11,'explosion_somewhere_far')[0]; MF=fx(11,'muffled-distant')[0]; TF=fx(3,'chop-tree-fall')[0]; TC=fx(9,'tree-creaking.*flac')[0]
gun=[FLD+f for f in('garand0.wav','garand1.wav','bar0.wav','bar1.wav')]; farr=[FLD+f for f in('far0.wav','far1.wav','far2.wav')]; nv=bag(NV); bg=bag(BG); gn=bag(gun)
def sub(k=.055,f0=95,f1=42,d=.6): t=np.arange(sec(d))/sr; return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/k))/sr)*np.exp(-t/.16)*np.minimum(1,t/.002)
def blast(size,near=1.,deb=1.,d=3.4):
    m=Mix(d); g=ld(gn())[:sec(.5)]; m.add(pk(hp(rs(g,u(.62,.8)),180)),0,1.05*near)           # the crack of it: a rifle recording at two thirds speed
    a=rs(ld(CX),u(.85,1.05)/size**.4); m.add(pk(a),.002,.75); b=rs(ld(nv())[:sec(1.6)],u(.72,.9)/size**.4); m.add(pk(lp(b,2600)*ex(len(b),.42)),.004,.8); c=rs(ld(CF),u(.7,.85)/size**.4); m.add(pk(c),0,.7); q=rs(ld(bg()),u(.5,.62)); m.add(pk(lp(q,900)),0,.8); m.add(sub(.05,120,46),.001,.75*size)
    t=np.arange(len(m.o))/sr; x=m.o*np.where(t<.018,1.,.17+.83*np.exp(-(t-.018)/.085))*np.where(t<.3,1,np.exp(-(t-.3)/(.6*size))); x=soft(pk(x),1.7)      # a hammer blow, then it lets go: the punch is in how fast it falls
    m=Mix(d); m.add(x,0,1.); deb and m.add(clods(d-.2,int(150*size),.22,2.),0,.42*deb); f=rs(ld(fall()),u(.8,1.)); deb and m.add(pk(f),u(.35,.6),.16*deb); return m.o
def shaped(x,f,g,k=0,tail=1.6): return verb(lp(x,f,2),g,k,tail)
out('boomN',[verb(blast(1.,1.,1.),.22,0,1.2) for _ in range(5)],-8.)
out('boomM',[shaped(blast(1.,.5,.35,2.2),2300,.6,1) for _ in range(5)],-10.5)
def far(): 
    m=Mix(3.6); a=rs(ld(FAR),u(.7,.95)); m.add(pk(a*np.minimum(1,np.arange(len(a))/sr/.02)),0,.7); b=rs(ld(MF),u(.75,1.)); m.add(pk(b),.0,.8); c=rs(ld(CF),u(.5,.62)); m.add(pk(lp(c,420)),.01,.7); x=pk(m.o); t=np.arange(len(x))/sr; roll=sum(g*np.where(t<a,0,np.minimum(1,(t-a)/.06)*np.exp(-np.maximum(0,t-a)/k)) for a,k,g in((0,.13,1.),(u(.3,.45),.3,u(.2,.3)),(u(.7,1.),.4,u(.10,.18)),(u(1.3,1.8),.5,u(.05,.1)))); x=lp(x*roll,680); return verb(x+bp(x,230,700)*1.6,.35,1,1.2)
out('boomF',[fd(far()+0,.004,.8) for _ in range(5)],-18.)
def treeburst():                              # bursts in the tops: sharper, then the wood comes down
    m=Mix(4.2); m.add(blast(.85,1.25,.5,3.),0,1.); m.add(pk(rs(ld(crk()),.8)),.02,.6); w=rs(ld(wd()),.75); m.add(pk(w*ex(len(w),.4)),.035,.65)
    for _ in range(9): t=.4+R.gamma(2.2,.42); m.add(pk(hp(rs(trim(ld(crk()),-28)[:sec(.5)],u(.8,1.4)),200)),t,u(.08,.34)*np.exp(-t/2.4))
    for _ in range(4): m.add(pk(lp(rs(ld(plank()),u(.6,.9)),2200)),.8+R.gamma(2,.4),u(.1,.25))
    return verb(m.o,.2,0,.8)
out('boomT',[treeburst() for _ in range(4)],-8.)
out('fragN',[verb(blast(.62,1.15,.8,2.4),.2,0,1.) for _ in range(5)],-8.5); out('fragM',[shaped(blast(.6,.7,.2,1.8),2600,.55,1,1.4) for _ in range(4)],-11.)
def whoompf(): m=Mix(1.8); a=ld(fx(9,'cannon_04.ogg')[0]); m.add(pk(rs(a,.8)),0,.9); m.add(pk(rs(ld(bg()),.9)),0,.6); r=cut(LA,2.2,1.4,.01,.5); r=hp(r,220); m.add(pk(r*ex(len(r),.28)),.012,.85); m.add(sub(.03,150,60,.3),0,.6); return verb(soft(m.o,1.4),.22,0,1.)
out('zook',[whoompf() for _ in range(3)],-9.)
def steel(): m=Mix(3.); m.add(blast(.8,1.2,.3,2.6),0,1.); p=ld(clg()); m.add(pk(rs(p,.6)),.004,.5); m.add(pk(rs(ld(fx(10,'bfh1_metal_falling_0[12]')[0]),.8)),.35,.3); m.add(pk(rs(ld(fx(10,'bfh1_metal_falling_0[12]')[1]),.7)),.9,.2); return verb(m.o,.25,0,1.2)
out('boomS',[steel() for _ in range(3)],-8.)
FZ=fx(10,'simple-fuse')[0]; IG=fx(12,'flare-ignition')[0]
def fuse(): a=ld(IG); z=np.zeros(sec(1.05)); s=ld(FZ); [z.__setitem__(slice(i,i+len(s[:sec(1.05)-i])),z[i:i+len(s[:sec(1.05)-i])]+(s*np.hanning(len(s)))[:sec(1.05)-i]) for i in range(0,sec(1.05),len(s)//2)]; return fd(pk(hp(z,900))*.7+np.resize(pk(hp(a,700)),len(z))*.4,.05,.12)
out('fuse',[fuse() for _ in range(3)],-15)
# the snap of a round that passes a few yards off, from real rifle shots played fast, with the wood answering; and an officer's whistle, the one tone here made by hand, blown through real air
def crack(): g=ld(gn())[:sec(.4)]; g=rs(g,u(1.7,2.1)); w=sec(u(.0007,.0011)); m=Mix(.5); m.add(1-2*np.arange(w)/w,0,1.2); m.add(pk(hp(g,500)*ex(len(g),.022)),.0002,1.); m.add(pk(hp(g,900)*ex(len(g),.02)),u(.007,.011),.4); return verb(m.o,.12,0,.3)
out('crack',[crack() for _ in range(6)],-14.3)
def pea():
    t=np.arange(sec(2.5))/sr; on=np.where((t>.05)&(t<.75),np.minimum(1,(t-.05)/.05)*np.minimum(1,np.maximum(0,.75-t)/.09),0)+np.where((t>1.)&(t<2.35),np.minimum(1,np.maximum(0,t-1)/.05)*np.minimum(1,np.maximum(0,2.35-t)/.2),0); f=u(31,37); w=np.sin(2*np.pi*f*t+1.5*np.sin(2*np.pi*3.1*t)); dr=2640+60*np.sin(2*np.pi*1.7*t); ph=2*np.pi*np.cumsum(dr)/sr
    air=pk(bp(np.resize(ld(wh),len(t)),1800,6500)); return verb(lp(on*(np.sin(ph+2.6*w)+.5*np.sin(1.053*ph+2.2*w)+air*1.1)*(.7+.3*w),4200),.55,1,1.4)
out('pea',[pea() for _ in range(2)],-11)
P['ir']=[pk(wood_ir(1.6))*.9,pk(wood_ir(1.6))*.9]
# ================= trees and walls coming down
def snapw(k,d=.16): c=trim(ld(crk()),-30); i=int(np.argmax(abs(c))); c=rs(c[max(0,i-200):i+sec(.8)],k); return pk(c*ex(len(c),d))
def treego(): m=Mix(3.2); [m.add(snapw(u(.55,.8),u(.08,.22)),t+u(0,.05),g) for t,g in((0,1.),(.13,.75),(.31,.5),(.62,.6),(.95,.35),(1.25,.45),(1.7,.3),(2.05,.35))]; w=rs(ld(wd()),.6); m.add(pk(w*ex(len(w),.2)),0,.7); c=cut(TC,u(.2,.8),3.4,.2,.5); m.add(pk(hp(rs(c,u(.6,.8)),90)),.1,.7); m.add(pk(bp(cut(ST,u(10,150),3.),300,3500))*np.linspace(0,1,sec(3.))**2,.1,.14); return verb(m.o,.2,0,1.)
out('treego',[treego() for _ in range(3)],-12)
def treeland():
    m=Mix(3.); f=ld(TF); f=f[sec(1.55):]; m.add(pk(rs(f,.75)),0,.9); c=lp(rs(ld(CX),.8),600); m.add(pk(c*ex(len(c),.16)),.01,.9); m.add(sub(.04,85,38,.5),.01,.7)
    for _ in range(16): t=abs(R.normal(0,.22))+R.exponential(.18); m.add(pk(hp(rs(trim(ld(crk()),-28)[:sec(.45)],u(.7,1.2)),150)),t,u(.15,.5)*np.exp(-t/.7))
    m.add(crunch(1.,7),.05,.45); m.add(clods(2.4,60,.2,2.),0,.4); return verb(soft(pk(m.o),1.2),.15,0,1.)
out('treeland',[treeland() for _ in range(3)],-9.5)
CV=fx(9,'cave-in.*ogg')[0]; BD=fx(9,'boulder_drop|move_boulder|rock_break')
def wall(): m=Mix(2.6); [m.add(pk(rs(ld(ch(BD)),u(.7,1.))),R.gamma(1.5,.22),u(.4,1)) for _ in range(9)]; m.add(pk(rs(ld(rock()),.8)),0,.6); m.add(clods(2.4,90,.1,2.),0,.5); return verb(m.o,.18,0,.8)
out('wall',[wall() for _ in range(3)],-12)
out('crate',[Mix(.6).add(pk(lp(rs(ld(plank()),.75),3000)),0,.9).add(pk(rs(ck(),.8)),.03,.4).add(pk(rs(ld(key()),.7)),.05,.16).add(pk(hp(ld(ks()),200)),.01,.4).o for _ in range(4)],-16)
# ================= engines, as loops you cannot hear the join in
def loop(x,d,xf=.6): n=sec(d); m=sec(xf); x=x[:n+m].copy(); w=np.linspace(0,1,m); y=x[:n].copy(); y[:m]=x[:m]*np.sqrt(w)+x[n:n+m]*np.sqrt(1-w); return y
def level(x,ms=900): e=np.sqrt(np.convolve(x**2,np.ones(sec(ms/1000))/sec(ms/1000),'same')); return x/(e+e.mean()*.15)
en=level(hp(ld(fx(11,r'engine_sound\.mp3')[0])[sec(3):],45)); ch_=level(np.concatenate([ld(f) for f in fx(11,r'chain-winch.*(#8|#9|#7|Marker 2)\.wav')])); n=sec(8.8); ra=np.resize(rs(bp(ch_,900,5200),.8),n); x=pk(en[:n])+.24*pk(bp(np.resize(rs(en,1.7),n),260,2600))+.10*pk(ra)
out('motor',[loop(x,8.)],-15); pl=level(hp(ld(fx(12,'paratroopersplane.ogg')[0]),60)); x=np.resize(pl[sec(.3):-sec(.3)],sec(6)); x=pk(loop(pl[sec(.2):],4.6,.6)); x=soft(x*1.2)+.35*pk(bp(rs(np.tile(x,2),1.98)[:len(x)],300,3000)); out('plane',[loop(np.tile(x,2),4.4,.15)],-14)
# ================= write
def ogg(x,q=6): return base64.b64encode(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-c:a','libvorbis','-q:a',str(q),'-f','ogg','-'],input=np.clip(x,-1,1).astype('<f4').tobytes(),capture_output=True).stdout).decode()
if __name__=='__main__':
    json.dump({k:[ogg(x) for x in v] for k,v in P.items()},open(OUT+'foley.json','w')); 
    # the bed: a real storm in real trees, its rumble taken down and its hiss brought up, in two halves that never line up; quiet, so voices sit on top
    st=ld(ST); w1=ld(fx(12,'wind1.wav')[0]); w2=ld(fx(12,'wind3.wav')[0]); bed=[]
    for i,(a,w,d) in enumerate(((20,w1,31.),(95,w2,37.))):
        n=sec(d+4); s=st[sec(a):sec(a)+n]; s=hp(s,110)*.55+bp(s,500,2600)*1.7+hp(s,2600)*3.2; q=w[:n]; x=s/np.sqrt((s**2).mean())+.55*q/np.sqrt((q**2).mean()); x=np.tanh(x/3.2)*3.2; bed.append(loop(x,d,3.5)*.09)
    json.dump({'bed':[ogg(x,3) for x in bed]},open(OUT+'bed.json','w')); np.savez('/tmp/foley.npz',**{f'{k}|{i}':x.astype('f4') for k,v in P.items() for i,x in enumerate(v)}, **{f'bed|{i}':x.astype('f4') for i,x in enumerate(bed)})
    json.dump(sorted(used),open('/tmp/foley_used.json','w'))
    print(len(P),'names',sum(len(v) for v in P.values()),'clips',round(sum(len(x) for v in P.values() for x in v)/sr),'s',os.path.getsize(OUT+'foley.json')//1024,'KB +',os.path.getsize(OUT+'bed.json')//1024,'KB')
