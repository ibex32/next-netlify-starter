"""Falls: a jointed body with muscle that lets go, dropped in a physics engine. One entry per way of being hit."""
import sys,json,base64; sys.path.insert(0,'/home/claude/trench/sol'); import os; os.chdir('/home/claude/trench')
s=open('sol/pack.py').read(); s=s[:s.index('bt=np.zeros((NF,NB')]; exec(s)
import mujoco
from scipy.spatial.transform import Slerp
H=lambda n:HEAD[BI[n]]
f3=lambda v:'%.5f %.5f %.5f'%tuple(v)
BODY=dict(pelvis=('root',None,10),lumbar=('spine04','pelvis',9),chest=('spine02','lumbar',21),head=('neck01','chest',7.5)); 
for s in('.L','.R'): BODY['ua'+s]=('upperarm01'+s,'chest',2.6); BODY['fa'+s]=('lowerarm01'+s,'ua'+s,1.7); BODY['hd'+s]=('wrist'+s,'fa'+s,.6); BODY['th'+s]=('upperleg01'+s,'pelvis',9.5); BODY['sh'+s]=('lowerleg01'+s,'th'+s,4.4); BODY['ft'+s]=('foot'+s,'sh'+s,1.8)
def geoms(n):
    j=H(BODY[n][0]); s=n[-2:]; c=lambda a,b,r:f'<geom type="capsule" fromto="{f3(a-j)} {f3(b-j)}" size="{r}" mass="{BODY[n][2]}"/>'; e=lambda c_,z,m=1:f'<geom type="ellipsoid" pos="{f3(np.array(c_)-j)}" size="{f3(z)}" mass="{BODY[n][2]*m}"/>'
    if n=='pelvis': return e((0,.09,.01),(.185,.115,.125))
    if n=='lumbar': return e((0,.27,.02),(.165,.12,.125))
    if n=='chest': return e((0,.50,.02),(.195,.175,.140))
    if n=='head': return e((0,.875,.03),(.118,.125,.140),.8)+c(H('neck01'),H('head'),.055).replace('mass="7.5"','mass="1.5"')
    if n[:2]=='ua': return c(H('upperarm01'+s),H('lowerarm01'+s),.052)
    if n[:2]=='fa': return c(H('lowerarm01'+s),H('wrist'+s),.044)
    if n[:2]=='hd': return c(H('wrist'+s),H('finger3-1'+s),.032)
    if n[:2]=='th': return c(H('upperleg01'+s)-[0,.05,0],H('lowerleg01'+s),.085)
    if n[:2]=='sh': return c(H('lowerleg01'+s),H('foot'+s),.055)
    p=H('foot'+s); return f'<geom type="box" pos="{f3(np.array([p[0],-.785,.09])-j)}" size=".045 .035 .135" mass="{BODY[n][2]}"/>'
def joints(n):
    s=n[-2:]
    def h(ax,lo,hi,k,st=0,ref=0): return f'<joint name="{n}{k}" type="hinge" axis="{f3(ax)}" range="{lo} {hi}" limited="true" damping="{D}" armature=".012" stiffness="{st}" springref="{ref}"/>'
    X,Y,Z=np.eye(3); D=2.2
    if n=='pelvis': return '<freejoint/>'
    if n in('lumbar','chest'): D=5; return h(X,-20,24,0,60,-2)+h(Z,-18,18,1,40)+h(Y,-26,26,2,20)
    if n=='head': D=1.2; return h(X,-45,50,0)+h(Z,-35,35,1)+h(Y,-60,60,2)
    if n[:2]=='th': D=3.2; return h(X,-100,18,0,26,-8)+h(Z,-12 if s=='.L' else -48,48 if s=='.L' else 12,1)+h(Y,-35,35,2)
    if n[:2]=='sh': D=2.2; return h(X,0,130,0,12,18)+h(Z,-6,6,1)+h(Y,-16,16,2)
    if n[:2]=='ft': D=1; return h(X,-28,45,0)+h(Z,-18,18,1)+h(Y,-20,20,2)
    a,b,c_=H('upperarm01'+s),H('lowerarm01'+s),H('wrist'+s)
    if n[:2]=='ua': return f'<joint name="{n}0" type="ball" range="0 118" limited="true" damping="1.3" armature=".01"/>'
    ax=u(np.cross(b-a,c_-b)); lo=u(c_-b); th=np.cross(ax,lo)
    if n[:2]=='fa': D=.9; return h(ax,-8,142,0)+h(th,-8,8,1)+h(lo,-85,85,2)
    D=.4; return h(ax,-55,55,0)+h(th,-25,25,1)+h(lo,-10,10,2)
def tree(n):
    p=BODY[n][1]; pos=H(BODY[n][0])-(H(BODY[p][0]) if p else 0); return f'<body name="{n}" pos="{f3(pos)}">'+joints(n)+geoms(n)+''.join(tree(k) for k in BODY if BODY[k][1]==n)+'</body>'
GR=float(-min(0,0))
XML=f'''<mujoco><compiler angle="degree"/><option timestep=".002" gravity="0 -9.81 0" integrator="implicitfast" cone="elliptic"/><default><geom friction=".85 .02 .004" solref=".012 1" condim="4" contype="1" conaffinity="3"/><joint solreflimit=".012 1"/></default>
<worldbody><geom name="g" type="plane" size="20 20 1" zaxis="0 1 0" contype="2" conaffinity="1"/>{tree('pelvis')}
<body name="gun" pos="0 3 0"><freejoint/><geom type="box" pos="0 -.03 -.12" size=".022 .06 .17" mass="2"/><geom type="capsule" fromto="0 .03 .1 0 .045 .78" size=".018" mass="2.3"/></body></worldbody>
<contact>{''.join(f'<exclude body1="{a}" body2="{b}"/>' for a,b in [('pelvis','chest'),('th.L','th.R'),('chest','head'),('lumbar','th.L'),('lumbar','th.R'),('gun','hd.L'),('gun','hd.R'),('gun','fa.L'),('gun','fa.R'),('gun','chest'),('gun','ua.R'),('gun','ua.L'),('gun','head')])}</contact></mujoco>'''
M=mujoco.MjModel.from_xml_string(XML); NM=[*BODY]; ID={n:M.body(n).id for n in [*NM,'gun']}
Q=lambda R:Ro.from_matrix(R).as_quat()[[3,0,1,2]]
def setpose(d,fr,vel):
    R,P,Rg,G=fr; b0=BI['root']; d.qpos[:3]=P[b0]; d.qpos[3:7]=Q(R[b0]); d.qvel[:]=0; d.qvel[:3]=vel
    for n in NM[1:]:
        b,p=BI[BODY[n][0]],BI[BODY[BODY[n][1]][0]]; 
        if n=='head': rel=R[p].T@R[BI['head']]
        else: rel=R[p].T@R[b]
        j=M.body(n).jntadr[0]; a=M.jnt_qposadr[j]
        if M.jnt_type[j]==1: d.qpos[a:a+4]=Q(rel)
        else:
            ax=M.jnt_axis[j:j+3]; B_=ax.T; loc=B_.T@rel@B_; sg=np.linalg.det(B_)
            if sg<0: B2=B_*[1,1,-1]; e=Ro.from_matrix(B2.T@rel@B2).as_euler('XYZ'); e=e*[1,1,-1]
            else: e=Ro.from_matrix(loc).as_euler('XYZ')
            d.qpos[a:a+3]=e
    j=M.body('gun').jntadr[0]; a=M.jnt_qposadr[j]; d.qpos[a:a+3]=G; d.qpos[a+3:a+7]=Q(Rg); v=M.jnt_dofadr[j]; d.qvel[v:v+3]=vel
def sim(start,vel=(0,0,0),hits=(),tone=.18,legs=None,grip=.18,T=2.6,seed=0,lift=0,arms=None,k=1.0):
    rg=np.random.default_rng(seed); d=mujoco.MjData(M); fr=frames[start]; setpose(d,fr,vel); mujoco.mj_forward(M,d); q0=d.qpos.copy(); legs=tone if legs is None else legs; arms=tone if arms is None else arms
    g=ID['gun']; hr=ID['hd.R']; rel=(d.xmat[hr].reshape(3,3).T@d.xmat[g].reshape(3,3),d.xmat[hr].reshape(3,3).T@(d.xpos[g]-d.xpos[hr])); out=[]; dt=M.opt.timestep; n=int(T/dt); every=int(round(1/24/dt)); gj=M.jnt_qposadr[M.body('gun').jntadr[0]]; gv=M.jnt_dofadr[M.body('gun').jntadr[0]]; kp=np.zeros(M.nv); 
    KP=dict(lumbar=420,chest=420,head=60,ua=70,fa=45,hd=14,th=420,sh=340,ft=140); still=0
    for i in range(n):
        t=i*dt; d.qfrc_applied[:]=0; d.xfrc_applied[:]=0
        if i%every==0:
            out.append(([(d.xpos[ID[b]].copy(),d.xmat[ID[b]].reshape(3,3).copy()) for b in NM],(d.xpos[g].copy(),d.xmat[g].reshape(3,3).copy())))
            still=still+1 if np.abs(d.qvel).max()<.35 else 0
            if still>=3: break
        for b in NM[1:]:
            j=M.body(b).jntadr[0]; ty=b.split('.')[0]; tau=legs if ty in('th','sh','ft') else arms if ty in('ua','fa','hd') else tone; w=k*np.exp(-(t/tau)**1.6)
            if w<.01: continue
            a=M.jnt_qposadr[j]; v=M.jnt_dofadr[j]
            if M.jnt_type[j]==1: dq=np.zeros(3); mujoco.mju_subQuat(dq,q0[a:a+4],d.qpos[a:a+4]); d.qfrc_applied[v:v+3]+=w*KP[ty]*dq-w*KP[ty]*.09*d.qvel[v:v+3]
            else: d.qfrc_applied[v:v+3]+=w*KP[ty]*(q0[a:a+3]-d.qpos[a:a+3])-w*KP[ty]*.07*d.qvel[v:v+3]
        for (b,t0,imp,pt) in hits:
            if t0<=t<t0+.03: J=np.array(imp,float)/.03; q=ID[b]; d.xfrc_applied[q,:3]+=J; d.xfrc_applied[q,3:]+=np.cross(d.xmat[q].reshape(3,3)@np.array(pt),J)
        if t<grip:
            H_=d.xmat[hr].reshape(3,3); d.qpos[gj:gj+3]=d.xpos[hr]+H_@rel[1]; d.qpos[gj+3:gj+7]=Q(H_@rel[0]); vv=np.zeros(6); mujoco.mj_objectVelocity(M,d,1,hr,vv,0); w3=vv[3:]*.55; w3[1]=min(w3[1],.6); d.qvel[gv:gv+3]=w3; d.qvel[gv+3:gv+6]=vv[:3]*0
        else: d.qvel[gv+3:gv+6]*=.997
        mujoco.mj_step(M,d)
    return out
C0=lambda c,i=0:CL[c][0]+i
RV=4.6; JV=2.7; z=np.array([0,0,1.])
FALLS=dict(  # +z is the way he faces. Impulses in newton seconds, far above a bullet's, because it is the flinch we are after
 aima=dict(start=C0('aim'),hits=[('chest',0,(6,4,-62),(0,.1,.1))],tone=.22,legs=.16,grip=.12,seed=1),
 aimb=dict(start=C0('aim'),hits=[('head',0,(-3,2,-16),(0,.15,.05))],tone=.07,legs=.07,grip=.05,seed=2),
 aimc=dict(start=C0('aim'),hits=[('ua.L',0,(-8,3,-46),(0,0,0))],tone=.30,legs=.24,grip=.10,seed=3),
 aimd=dict(start=C0('aim'),hits=[('lumbar',0,(4,-6,-34),(0,0,0)),('chest',.05,(0,-4,34),(0,.1,0))],tone=.42,legs=.17,arms=.6,grip=.55,seed=4),
 kneela=dict(start=C0('kneel'),hits=[('chest',0,(-10,4,-52),(0,.12,0))],tone=.18,grip=.12,seed=5),
 kneelb=dict(start=C0('kneel'),hits=[('head',0,(9,0,-12),(0,.1,0)),('chest',0,(22,0,-8),(0,.1,0))],tone=.12,grip=.2,seed=6),
 kneelc=dict(start=C0('kneel'),hits=[('head',0,(-4,0,6),(0,.1,0))],tone=.09,grip=.3,seed=7),
 runa=dict(start=C0('run',2),vel=(0,0,RV),hits=[('chest',0,(5,-5,-26),(0,.12,0))],tone=.12,grip=.10,seed=8),
 runb=dict(start=C0('run',7),vel=(0,0,RV),hits=[('sh.L',0,(0,0,-22),(0,-.1,0)),('chest',0,(-14,0,0),(0,.1,0))],tone=.25,legs=.12,arms=.4,grip=.32,seed=9),
 runc=dict(start=C0('run',12),vel=(0,0,RV*.8),hits=[('chest',0,(-10,14,-150),(0,.16,0))],tone=.13,grip=.08,seed=10),
 rund=dict(start=C0('run',16),vel=(0,0,RV),hits=[('ua.R',0,(20,0,-46),(0,0,0))],tone=.18,legs=.10,grip=.06,seed=11),
 blasta=dict(start=C0('aim'),hits=[('pelvis',0,(24,95,-120),(0,0,0)),('chest',0,(30,80,-120),(0,0,0)),('th.L',0,(0,60,-40),(0,-.2,0))],tone=.10,grip=.03,seed=12,T=3.2),
 blastb=dict(start=C0('run',5),vel=(0,0,RV*.6),hits=[('pelvis',0,(-60,100,70),(0,0,0)),('chest',0,(-40,55,90),(0,0,0)),('th.R',0,(-10,50,30),(0,-.2,0))],tone=.10,grip=.04,seed=13,T=3.2),
 slump=dict(start=C0('pinned'),hits=[('chest',0,(-9,0,-8),(0,.1,0))],tone=.10,grip=.3,seed=14))
if __name__=='__main__':
    from multiprocessing import Pool
    def job(ka):
        k,a=ka; best=None; rg=np.random.default_rng(a['seed'])
        for v in range(14):
            q=dict(a); q['T']=3.1
            if v: q['hits']=[(b,t,tuple(np.array(i)*rg.uniform(.75,1.3)+rg.normal(0,5,3)),p) for b,t,i,p in a['hits']]; q['tone']=a['tone']*rg.uniform(.7,1.4); q['legs']=a.get('legs',a['tone'])*rg.uniform(.7,1.4)
            try: o=sim(**q)
            except Exception: continue
            e=o[-1][0]; y=lambda i:e[i][0][1]; up=max(0,max(f[0][0][0][1]-f[0][3][0][1] for f in o[8:])-.12); sc=y(0)*2+y(2)*1.5+y(3)+up*1.6+len(o)*.004
            if not np.isfinite(sc): continue
            if best is None or sc<best[0]: best=(sc,v,o)
        return k,best
    import pickle
    with Pool(2) as P: res=dict(P.map(job,FALLS.items(),1))
    for k,(sc,v,o) in res.items(): print(k,'variant',v,'score',round(sc,2),'frames',len(o),'hips',o[-1][0][0][0].round(2))
    pickle.dump({k:b[2] for k,b in res.items()},open('fall/w.pkl','wb'))
