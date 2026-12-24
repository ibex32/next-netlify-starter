"""How men are when nobody is shooting, and the odd jobs of a fight. Same skeleton, same table; each is two to four keys the game drifts between."""
import sys; sys.argv=['x']; sys.path.insert(0,'/home/claude/trench/sol'); import os; os.chdir('/home/claude/trench')
import json,base64
s=open('sol/pack.py').read(); exec(s[:s.index('bt=np.zeros((NF,NB')]); N0=len(frames)
SPN=('spine05','spine04','spine03','spine02','spine01'); HIP=np.array([0,HEAD[BI['root']][1],HEAD[BI['root']][2]])
def bod(yaw=0,lean=8,twist=0,side=0,y=0,z=0,L=((0,8,6),(0,8,-6)),hd=(0,4,0),neck=.5,foot=(0,0)):
    """yaw of the hips, lean and twist of the back, legs as (thigh, knee, turn-out), head as (yaw, nod, tilt) against the world"""
    g={}; root=HIP+[0,y,z]; g['root']=ry(yaw)@rx(lean*.25)
    for i,n in enumerate(SPN): k=(i+1)/5; g[n]=ry(yaw+twist*k)@rx(lean*(.25+.75*k))@rz(side*k)
    for q in('.L','.R'): g['clavicle'+q]=g['shoulder01'+q]=g['spine01']
    ty=yaw+twist
    for n,k in(('neck01',.35),('neck02',.6),('neck03',.8),('head',1)): g[n]=ry(ty+(hd[0]-ty)*k)@rx(lean*(1-k)*.8+hd[1]*k)@rz(hd[2]*k)
    for q,(h,kn,to),f in zip(('.L','.R'),L,foot): H=ry(yaw+to)@rx(h); g['upperleg01'+q]=g['upperleg02'+q]=H@rz(-3 if q=='.L' else 3); K=ry(yaw+to)@rx(h+kn); g['lowerleg01'+q]=g['lowerleg02'+q]=K; g['foot'+q]=ry(yaw+to)@rx(f); g['toe1-1'+q]=ry(yaw+to)@rx(min(f,12) if f>0 else f)
    return g,root
def at(g,root,b,o): RR,PP=fk(g,root); return PP[BI[b]]+RR[BI[b]]@np.array(o)
def hand(g,root,q,p,fd,pn,pole): reach(g,root,q,np.asarray(p,float),np.asarray(fd,float),np.asarray(pn,float),np.asarray(pole,float))
def fin(g,root,Rg,G0,mode='foot',low=None):
    RR,PP=fk(g,root); f=(RR,PP,Rg,G0)
    if mode=='foot': f=ground(f)
    elif mode=='kneel': f=kfix(f)
    else: o=np.array([0,-(PP[BI['root']][1]-low),0]); f=(RR,PP+o,Rg,G0+o)
    return f
STAND=((-14,16,14),(8,18,-20)); KN=((-88,90,8),(6,96,-14)); SIT=((-122,84,10),(-116,78,-12))
def ready(hy,nod=2,tw=-12,dy=0):   # rifle across him, muzzle low, eyes up
    g,r=bod(-20,9,tw,0,-.03,0,STAND,(hy,nod,0)); Rg=gun([.62,-.50,.60]); G0=at(g,r,'spine01',(-.13,-.20,.20)); hold(g,r,Rg,G0,.34,(-1,-.6,-.4),(.8,-1,0)); return fin(g,r,Rg,G0)
def lean_(hy,nod=0):               # elbows on the lip, rifle laid out in front, looking over it
    g,r=bod(-24,26,-6,0,-.05,0,((-26,24,12),(14,14,-20)),(hy,nod,0)); Rg=gun([0,-.03,1]); G0=at(g,r,'spine01',(-.10,-.05,.27)); hold(g,r,Rg,G0,.33,(-1,-.5,.1),(.7,-1,.2)); return fin(g,r,Rg,G0)
def sit(hy,nod,tilt=0,br=0):       # down in the bottom of the hole, back against the earth, rifle between the knees
    g,r=bod(0,-14+br,0,0,0,0,SIT,(hy,nod,tilt),foot=(-4,-4)); Rg=gun([.10,.985,-.14],np.array([0,0,-1.])); RR,PP=fk(g,r); c=PP[BI['root']]; G0=c+np.array([-.02,.22,.36]); hand(g,r,'.L',G0+Rg@[0,.012,.42],[-.55,.55,.62],[-.6,-.2,-.7],(1,-.6,.1)); hand(g,r,'.R',G0+Rg@[0,.01,.10],[.45,.55,.7],[.75,-.1,-.6],(-1,-.7,.1)); return fin(g,r,Rg,G0,'sit',.135)
def warm(u,hy=0):                  # hands to the mouth, rifle against the shoulder
    g,r=bod(-10,16,0,0,0,0,KN,(hy,22+3*u,0),foot=(0,60)); Rg=gun([-.12,.97,-.10],np.array([0,0,-1.])); G0=at(g,r,'root',(-.27,.12,.20)); m=at(g,r,'head',(0,-.02+.015*u,.155)); hand(g,r,'.L',m+[.035,-.02-.02*u,.02],[-.30,.93,-.1],[-.75,0,-.5],(1,-1,.2)); hand(g,r,'.R',m+[-.035,-.02+.02*u,.02],[.30,.93,-.1],[.75,0,-.5],(-1,-1,.2)); return fin(g,r,Rg,G0,'kneel')
def load(u):                       # rifle on the knee: hand to the belt, up to the breech, thumb it home
    g,r=bod(-14,20,4,0,0,0,KN,((14,26,10)[u],(38,32,30)[u],0),foot=(0,60)); Rg=gun([.52,.42,.74]); G0=at(g,r,'spine01',(-.16,-.30,.26)); hand(g,r,'.L',G0+Rg@[0,.012,.30],Rg@[-.62,.16,.76],Rg@[-.12,.98,.1],(.8,-1,0)); p=[at(g,r,'root',(-.13,.12,.21)),G0+Rg@[0,.16,.10],G0+Rg@[0,.105,.09]][u]; hand(g,r,'.R',p,[[.3,-.9,.3],[.5,-.5,.7],[.4,-.7,.6]][u],[[.5,0,-.8],[0,-.8,-.6],[.1,-.85,-.5]][u],(-1,-.6,-.4)); return fin(g,r,Rg,G0,'kneel')
def hat(u):                        # shells: small as he can get, one hand on the helmet
    g,r=bod(-10,46+4*u,0,0,-.03,-.03,KN,(0,58+5*u,0),foot=(0,60)); Rg=gun([.35,.55,.76]); G0=at(g,r,'spine01',(-.20,-.26,.20)); hand(g,r,'.R',G0+Rg@[0,-.005,-.02],Rg@[.18,-.42,.88],Rg@[.97,.1,-.1],(-1,-.5,-.3)); hd=at(g,r,'head',(.05,.17,-.01)); hand(g,r,'.L',hd,[-.8,.15,-.5],[-.25,-.95,0],(1,.1,.5)); return fin(g,r,Rg,G0,'kneel')
def point(u):                      # there. Rifle in the right hand, left arm out
    g,r=bod(-26,10,-6,0,-.03,0,STAND,(0,0,0)); Rg=gun([.25,-.62,.74]); G0=at(g,r,'spine01',(-.24,-.34,.12)); hand(g,r,'.R',G0+Rg@[0,-.005,-.02],Rg@[.18,-.42,.88],Rg@[.97,.1,-.1],(-1,-.5,-.5)); sh=at(g,r,'spine01',(.17,.02,.05)); p=sh+np.array([[.10,-.10,.36],[-.04,.05,.60]][u]); hand(g,r,'.L',p,[-.06,.04,1],[-.2,-.97,0],(1,-.6,-.2)); return fin(g,r,Rg,G0)
def toss(u):                       # arm back, arm through
    g,r=bod([-52,-30,-6][u],[-6,10,30][u],[-14,0,16][u],0,-.04,[-.05,0,.08][u],(((-20,18,8),(12,22,-24)),((-24,22,8),(16,16,-22)),((-34,36,8),(30,10,-20)))[u],(0,2,0),foot=(0,(0,10,30)[u])); Rg=gun([.55,.30,.78]); sp=lambda o:at(g,r,'spine01',o); G0=sp((.16,-.34,.14)); hand(g,r,'.L',G0+Rg@[0,.012,.20],Rg@[-.62,.16,.76],Rg@[-.12,.98,.1],(1,-.8,0)); hand(g,r,'.R',sp([(-.36,.22,-.30),(-.30,.42,.02),(-.10,.22,.52)][u]),[[-.2,.9,-.4],[0,.95,.3],[.1,.1,1]][u],[[0,.2,1],[0,-.3,1],[0,-1,.2]][u],(-1,.1,-.6)); return fin(g,r,Rg,G0)
def smoke(u,hy):                   # rifle butt on the ground, a cigarette in the other hand
    g,r=bod(-8,5,6,2,0,0,((-6,8,16),(2,10,-18)),(hy,[14,4][u],0)); Rg=gun([.04,.995,.05],np.array([0,0,-1.])); f=np.array([-.24,0,.24]); f0=ground((*fk(g,r),Rg,np.zeros(3))); low=-(f0[1][BI['root']][1]-fk(g,r)[1][BI['root']][1]); G0=np.array([f[0],low+.36,f[2]]); hand(g,r,'.R',G0+Rg@[0,.01,.50],[.35,.15,.92],[.8,0,-.5],(-1,-.7,-.2)); m=at(g,r,'head',(.02,-.035,.13)); hand(g,r,'.L',[m,at(g,r,'spine03',(.18,-.05,.26))][u],[[-.55,.8,.1],[-.5,.1,.85]][u],[[-.5,-.2,-.8],[-.7,-.6,.2]][u],(1,-1,.1)); return fin(g,r,Rg,G0)
def sleep(u): return sit(-14,58+4*u,14,2*u)
def crate(u):                      # both arms round a wooden box
    g,r=bod(0,10,0,0,-.03,0,(((-18,20,4),(10,20,-4)),((10,20,4),(-18,20,-4)))[u],(0,0,0)); Rg=gun([.3,-.85,-.42]); G0=at(g,r,'spine02',(.02,.05,-.22)); c=at(g,r,'spine03',(0,.02,.32)); hand(g,r,'.L',c+[.19,-.06,.02],[-.35,.1,.93],[-.93,.2,-.2],(1,-.8,-.4)); hand(g,r,'.R',c+[-.19,-.06,.02],[.35,.1,.93],[.93,.2,-.2],(-1,-.8,-.4)); return fin(g,r,Rg,G0)
P_=dict(ready=[ready(-46),ready(0),ready(44,4),ready(6,14)],lean=[lean_(-34),lean_(2),lean_(36),lean_(-4,10)],sit=[sit(0,24),sit(28,4),sit(-30,8),sit(6,34)],warm=[warm(0),warm(1,8)],load=[load(0),load(1),load(2)],hat=[hat(0),hat(1)],point=[point(0),point(1)],toss=[toss(0),toss(1),toss(2)],smoke=[smoke(0,-6),smoke(1,24)],sleep=[sleep(0),sleep(1)],crate=[crate(0),crate(1)])
used=json.load(open('/tmp/used.json')); C=len(used)+1; clips={}; T_=[]; pel=[]
for k,fr in P_.items():
    clips[k]=(len(T_),len(fr))
    for RR,PP,Rg,G0 in fr:
        m=np.zeros((C,7)); 
        for i,x in enumerate(used): m[i,:4]=Ro.from_matrix(RR[x]).as_quat(); m[i,4:]=PP[x]-RR[x]@HEAD[x]
        m[-1,:4]=Ro.from_matrix(Rg).as_quat(); m[-1,4:]=G0; T_.append(m); pel.append([(RR[BI[b]]@(np.array(q)-HEAD[BI[b]])+PP[BI[b]]).round(3).tolist() for b,q in probes]+[(Rg@[0,.06,.80]+G0).round(3).tolist()] if 'probes' in globals() else None)
T_=np.array(T_)
for i in range(1,len(T_)): d=(T_[i,:,:4]*T_[0,:,:4]).sum(1); T_[i,d<0,:4]*=-1
prb=[('head',(0,.865,.045)),('spine01',(0,.50,.02)),('spine03',(0,.30,.02)),('root',(0,.08,0)),('lowerleg01.L',tuple(HEAD[BI['lowerleg01.L']])),('lowerleg01.R',tuple(HEAD[BI['lowerleg01.R']])),('foot.L',tuple(HEAD[BI['foot.L']])),('foot.R',tuple(HEAD[BI['foot.R']]))]
pr=[[ (R[BI[b]]@(np.array(q)-HEAD[BI[b]])+P[BI[b]]).round(3).tolist() for b,q in prb]+[(Rg@[0,.06,.80]+G).round(3).tolist()] for fr in P_.values() for R,P,Rg,G in fr]
qz=np.concatenate([np.round(T_[...,:4]*32000),np.round(T_[...,4:]*4000)],-1); e=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
json.dump(dict(n=len(T_),clips=clips,d=e(qz,'<i2'),probe=pr),open('site/art/poses.json','w')); print('poses',len(T_),clips,os.path.getsize('site/art/poses.json')>>10,'KB')
