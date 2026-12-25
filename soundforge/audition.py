"""Draws the sample a person hears.  python3 soundforge/audition.py village <folder>
Ten shipped sounds at random, plus two plants: a real recording nobody has touched, and a sound faked from noise. The plants check the test: if the fake passes or the real one fails, the answers are not to be trusted.
Two or more failures among the ten hold the batch. Everything is heard in its place, with wind, at the distance it is meant for."""
import sys,os,json,base64,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear,forge as K,field as F,space as S
SR=48000
def fake(seed=4):      # a fire made from nothing: hiss and evenly random clicks
    r=np.random.default_rng(seed); n=8*SR; x=K.filt(r.standard_normal(n),300,2500)*.05
    for t in r.uniform(0,7.9,70): i=int(t*SR); g=r.standard_normal(240)*np.exp(-np.arange(240)/50); x[i:i+240]+=g*r.uniform(.2,1)
    return x/np.abs(x).max()*.8
def fake_pot(seed=5):  # a pot smashing, from nothing: a burst of hiss and a few clean pings
    r=np.random.default_rng(seed); n=int(1.1*SR); t=np.arange(n)/SR; x=K.filt(r.standard_normal(n),1500,9000)*np.exp(-t*16)*.5
    for _ in range(9): q=r.uniform(0,.45); f=r.uniform(1800,5200); k=t>q; x[k]+=np.sin(2*np.pi*f*(t[k]-q))*np.exp(-(t[k]-q)*38)*r.uniform(.1,.35)
    return x/np.abs(x).max()*.85
FAKE={'things':('A clay pot smashing',fake_pot,3,84)}
def place(x,d,db,loop,secs=9.):
    N=int(secs*SR); w=ear.load(K.HERE+'../sounds/gatehouse/wind-1.mp3')[3*SR:3*SR+N]; w=w*10**((41-S.loud(w))/20); B=np.stack([w,np.roll(w,int(1.7*SR))],1); x=x*10**((db-S.loud(x))/20); r=np.random.default_rng(len(x)); lis=(0,0,1.65)
    if loop: y=x[:N]; y=np.stack([y,np.roll(x,int(6.3*SR))[:N]],1)*10**(-20*np.log10(max(1,d))/20)
    else: y=F.hear(x[:int(7*SR)],[(d*np.sin(q:=r.uniform(-.7,.7)),d*np.cos(q),1.)],lis,0.,echo=-42.)
    i=0 if loop else int(.9*SR); y=y[:N-i]; L=max(S.loud(y[:,0]),S.loud(y[:,1])); B=B*10**((62+(41-62)*.65-41)/20); y=y*10**((62+(max(L,48)-62)*.65-L)/20); B[i:i+len(y)]+=y
    k=SR//4; B[:k]*=np.linspace(0,1,k)[:,None]; B[-SR:]*=np.linspace(1,0,SR)[:,None]; return B
def main(name,out,seed=None):
    J=json.load(open(K.HERE+f'../sounds/{name}/sounds.json')); A=J['sounds']; seed=seed if seed is not None else len(A)*7+3; r=np.random.default_rng(seed); os.makedirs(out,exist_ok=True); pick=[A[i] for i in sorted(r.choice(len(A),min(10,len(A)),replace=False))]
    used={a['made_from'] for a in A}
    Q_=[dict(id=a['id'],says=a['says'],x=ear.load(K.HERE+f"../sounds/{name}/{a['file']}"),d=a['heard_at'],db=a['db_at_1m'],loop=a['loop'],plant='') for a in pick]
    kinds={a['kind'] for a in A}; hold=[a for a in A if a['id'] not in {p['id'] for p in pick} and not a['loop'] and a['semitones']!=0 and '+' not in a['made_from']]; b=hold[int(r.integers(len(hold)))]; x=K.raw(b['made_from']); x=x[:int(6*SR)]; Q_.append(dict(id='plant-real',says=b['says'],x=x/np.abs(x).max()*.8,d=b['heard_at'],db=b['db_at_1m'],loop=False,plant='real'))
    fs,fx,fd,fb=FAKE.get(name,('A hearth or brazier burning',fake,3,55)); Q_.append(dict(id='plant-fake',says=fs,x=fx(),d=fd,db=fb,loop=False,plant='fake')); r.shuffle(Q_); C=[]
    ys=[place(q['x'],q['d'],q['db'],q['loop']) for q in Q_]; top=np.percentile([np.abs(y).max() for y in ys],70)
    for i,(q,y) in enumerate(zip(Q_,ys)):
        y=np.tanh(y/top*1.1)/np.tanh(1.1)*.88; sf.write('/tmp/a.wav',y,SR); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/a.wav','-b:a','160k',f'{out}/{i+1}.mp3'],check=True); C.append(dict(n=i+1,says=q['says'],d=q['d'],k=base64.b64encode(json.dumps([q['id'],q['plant']]).encode()).decode()))
    json.dump(dict(batch=name,shipped=len(A),cards=C),open(out+'/cards.json','w')); print([(q['id'],round(max(S.loud(y[:,0]),S.loud(y[:,1])),0)) for q,y in zip(Q_,ys)])
if __name__=='__main__': main(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else None)
