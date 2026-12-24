import sys; sys.argv=['x']
from scipy import ndimage as nd
exec(open('/home/claude/trench/fall/fall.py').read().split("if __name__=='__main__'")[0])
import pickle
res=pickle.load(open('fall/w.pkl','rb')); used=json.load(open('/tmp/used.json')); full=dict(CURL)
for k in CURL: CURL[k]=Ro.from_rotvec(Ro.from_matrix(CURL[k]).as_rotvec()*.5).as_matrix()
sl=lambda a,b,t:Slerp([0,1],Ro.from_matrix(np.stack([a,b])))(t).as_matrix()
C=len(used)+1; clips={}; T_=[]; pel=[]
for name,o in res.items():
    fr=[]
    for bd,(gp,gR) in o:
        b={n:bd[i] for i,n in enumerate(NM)}; R=lambda n:b[n][1]; g={'root':R('pelvis'),'spine05':sl(R('pelvis'),R('lumbar'),.5),'spine04':R('lumbar'),'spine03':sl(R('lumbar'),R('chest'),.5),'spine02':R('chest'),'spine01':R('chest'),'neck01':sl(R('chest'),R('head'),.35),'neck02':sl(R('chest'),R('head'),.7),'neck03':R('head'),'head':R('head')}
        for s in('.L','.R'):
            for k,q in(('upperarm01','ua'),('upperarm02','ua'),('lowerarm01','fa'),('wrist','hd'),('upperleg01','th'),('lowerleg01','sh'),('foot','ft')): g[k+s]=R(q+s)
            ax=u(H('wrist'+s)-H('lowerarm01'+s)); rv=Ro.from_matrix(g['lowerarm01'+s].T@g['wrist'+s]).as_rotvec(); g['lowerarm02'+s]=g['lowerarm01'+s]@Ro.from_rotvec(ax*(rv@ax)*.6).as_matrix()
        RR,PP=fk(g,b['pelvis'][0]); fr.append([RR,PP,gR,gp])
    lo=np.array([lowest(a[0],a[1]) for a in fr]); up=nd.gaussian_filter1d(np.maximum(0,-.015-lo),1.5,mode='nearest'); up=np.maximum(up,0)-max(0,lo[-1]+.03)*np.clip((np.arange(len(lo))/len(lo)-.25)/.6,0,1)**1.5; up[0]=0
    clips[name]=(len(T_),len(fr)); print(name,len(fr),'below ground cm',(-lo.min()*100).round(1),'end',(lo[-1]*100).round(1))
    for a,h in zip(fr,up): 
        RR,PP,gR,gp=a; m=np.zeros((C,7)); 
        for i,x in enumerate(used): m[i,:4]=Ro.from_matrix(RR[x]).as_quat(); m[i,4:]=PP[x]-RR[x]@HEAD[x]+[0,h,0]
        m[-1,:4]=Ro.from_matrix(gR).as_quat(); m[-1,4:]=gp+[0,max(h*.5,0),0]; T_.append(m); pel.append(np.r_[PP[BI['root']]+[0,h,0],(RR[BI['head']]@(np.array([0,.90,.03])-HEAD[BI['head']])+PP[BI['head']])[[0,2]],PP[BI['foot.L']][[0,2]],PP[BI['foot.R']][[0,2]]].tolist())
T_=np.array(T_); key={}; col=[]; keep=[]
for i in range(C):
    k=np.round(T_[:,i],3).tobytes(); 
    if k not in key: key[k]=len(keep); keep.append(i)
    col.append(key[k])
U=T_[:,keep]; qz=np.concatenate([np.round(U[...,:4]*32000),np.round(U[...,4:]*4000)],-1); assert np.abs(qz).max()<32767; e=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
json.dump(dict(n=len(T_),cols=len(keep),col=col,clips=clips,d=e(qz,'<i2'),pel=np.round(pel,3).tolist()),open('site/art/falls.json','w')); print('frames',len(T_),'columns',len(keep),'KB',os.path.getsize('site/art/falls.json')>>10)
