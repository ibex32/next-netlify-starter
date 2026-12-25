"""Mixes a night at the gatehouse out of the forged sounds, heard through a pair of ears, and leaves each sound's own journey beside it.
You stand inside, 4 m behind the gate, facing it. Outside is -y. Levels are true to one another, then squeezed: a slammed gate and a fingernail are 40 dB apart and no headphones forgive that."""
import sys,os,json,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import forge as K,space as S,loop,ear
SR=48000; YOU=(.35,4.0,1.65); FACE=np.pi; W=S.gatehouse(); REF=62; SQ=.5
AT={'gate-shut':(0,0,1.7),'gate-open':(0,.6,1.6),'bar-drop':(0,.12,1.25),'chain-open':(.7,.4,1.5),'chain-shut':(.9,.2,1.5),'touch':(-.7,-.06,1.35),'taps':(.45,-.06,1.3),'lean':(0,-.02,1.5)}
def load(n): d=json.load(open(K.plan_of(n))); return d
KEPT={'gate-shut':100,'step':75,'chain-open':82,'chain-shut':82}      # chosen by ear and frozen: played from the file he heard
def dry(n,E,t):
    if n in KEPT: return ear.load(K.HERE+f'../sounds/gatehouse/{n}-{t+1}.mp3')
    P=load(n)['plan']; return loop.final(n,E[n],P,t%len(P.get('_takes',[0])))
def heard(x,spl,src,lis=YOU,**k):
    """x at 1 m is spl dB. Returned: what reaches the ears, on a scale where 0 dB SPL is 1.0, and how loud that is"""
    x=x*10**((spl-S.loud(x))/20); y=S.place(x,src,lis,FACE,W,**k); return y,max(S.loud(y[:,0]),S.loud(y[:,1]))
def squeeze(y,L): return y*10**(((REF+(L-REF)*SQ)-L)/20)
def guard(E,t0,xs,every=.68,start=-1.6,to=1.6):
    """he walks the boards overhead, three metres up, across and back"""
    o=[]; x=start; k=0; t=t0
    while (x<to if to>start else x>to): o.append((t,(x,0,3.95),k)); t+=every*(1+.07*np.sin(k*2.3)); x+=.62*np.sign(to-start); k+=1
    return o
def night(E,secs=104):
    n=int(secs*SR); M=np.zeros((n+4*SR,2)); C=[]
    def put(t,y,name): i=int(t*SR); y=y[:len(M)-i]; M[i:i+len(y)]+=y; C.append((round(t,1),name))
    w=dry('wind',E,0); a=S.loud(w[:SR*20]); from math import ceil
    ww=np.tile(w,ceil(len(M)/len(w))+1)*10**((41-a)/20); L=ww[:len(M)]; R=np.roll(ww,int(13.7*SR))[:len(M)]; B=np.stack([.8*L+.45*R,.45*L+.8*R],1); B*=10**((REF+(41-REF)*SQ-41)/20); M+=B
    ST=json.load(open(K.HERE+'../sounds/gatehouse/sounds.json')); ST=next(c for c in ST if c['id']=='step')['starts_at']; st=[ear.load(K.HERE+f'../sounds/gatehouse/step-{i+1}.mp3') for i in range(len(ST))]
    def go(t0,**k):
        a,b=k.get('start',-1.6),k.get('to',1.6); m=max(2,round(abs(b-a)/.62)+1); slow=k.get('every',.68)/.68; gap=np.diff(ST).tolist()+[.7]; t=t0; top=max(S.loud(x) for x in st)
        for j in range(m): x=st[j%len(st)]; p=(a+(b-a)*j/(m-1),0,3.95); y,l=heard(x,KEPT['step']+S.loud(x)-top,p,seed=j); put(t,squeeze(y,l),'step'); t+=gap[j%len(gap)]*slow     # his own rhythm
    def say(t,name,take=0,d=0,**k): y,l=heard(dry(name,E,take),(KEPT.get(name) or E[name]['spl'])+d,AT[name],**k); put(t,squeeze(y,l),name)
    say(2.6,'chain-open'); say(3.4,'gate-open'); go(9.6,start=1.6,to=-1.6)
    say(18.5,'gate-shut'); say(22.9,'chain-shut'); say(27.2,'bar-drop'); go(33.,start=-1.6,to=1.6); go(40.,start=1.6,to=.4)
    say(50.,'touch',0,17,shut='struck'); say(58.5,'taps',0,shut='struck'); say(67.5,'touch',1,14,shut='struck'); go(72.5,every=1.05,start=.4,to=-.7); say(78.,'lean',0,shut=None); say(88.,'taps',1,-5,shut='struck')
    M=M[:n]; k=int(2.5*SR); M[:k]*=np.linspace(0,1,k)[:,None]; M[-k*2:]*=np.linspace(1,0,k*2)[:,None]; p=np.abs(M).max(); M=M/p*.92
    M=np.tanh(M*1.6)/np.tanh(1.6*.92)*.89; return M.astype(np.float32),sorted(C)
if __name__=='__main__':
    E=loop.events(); M,C=night(E); sf.write(K.WORK+'night.wav',M,SR); json.dump(C,open(K.WORK+'night.json','w')); print(len(M)/SR,'s',C)
