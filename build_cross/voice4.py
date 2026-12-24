"""Lines performed after real actors (CREMA-D, open licence): each man has his own person, with separate calm, lively, angry and frightened readings to follow.
   python3 voice4.py audition | work <part> <of> | pack"""
import sys,os,json,csv,glob,hashlib,re,subprocess,numpy as np,parselmouth
sys.argv,ARG=['x','none'],sys.argv; exec(open('voice3.py').read().split("CALM=")[0]); sys.argv=ARG
from script import *; import script2
W_='/home/claude/dl/crema/w/'; T4='/home/claude/dl/crema/takes/'; os.makedirs(T4,exist_ok=True)
CAST={'Kowalski':'1064','Tully':'1069','Brooks':'1039','Ames':'1059','Vance':'1033','Doyle':'1086','Petrov':'1015','Haney':'1038','Sawyer':'1041'}
VT={r['FileName']:(r['VoiceVote'].split(':')[0],float(r['VoiceLevel'].split(':')[0] or 0)) for r in csv.DictReader(open('/home/claude/dl/crema/sum.csv'))}
def clip(f):
    y=np.frombuffer(run(['ffmpeg','-v','error','-i',f,'-af','highpass=f=70,afftdn=nr=9:nf=-42:tn=1','-ar','24000','-ac','1','-f','f32le','-'],b''),'<f4').copy(); y/=abs(y).max()+1e-6
    e=np.convolve(abs(y),np.ones(720)/720,'same'); i=np.where(e>.03)[0]; y=y[max(0,i[0]-900):i[-1]+1500]; n=240; y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); return y*.9
def hf(y): F=abs(np.fft.rfft(y))**2; f=np.fft.rfftfreq(len(y),1/24000); b=lambda a,c:F[(f>a)&(f<c)].sum()+1e-9; r=b(300,2500); return [float(10*np.log10(b(a,c)/r)) for a,c in((2500,4000),(4000,6000),(6000,8000))]
def bright(y,want=(-9,-15.5,-17.5),cap=(7,13,14)):
    g=[min(c,max(0,w-h)) for w,h,c in zip(want,hf(y),cap)]; e=f"entry(0,0);entry(1800,0);entry(3200,{g[0]:.1f});entry(5000,{g[1]:.1f});entry(7000,{g[2]:.1f});entry(9000,{g[2]*.6:.1f});entry(12000,0)"
    y=np.frombuffer(run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',f"firequalizer=gain_entry='{e}':zero_phase=on",'-ar','24000','-f','f32le','-'],y.astype('<f4').tobytes()),'<f4').copy(); return y/abs(y).max()*.9
def ref(a,emo,sec=10):
    """the most convincing readings of one feeling by one man, end to end"""
    C={'NEU':'N','ANG':'A','FEA':'F','SAD':'S','HAP':'H'}; L=[]
    for e in emo:
        for f in glob.glob(f'{W_}{a}_*_{e}_*.wav'):
            v,l=VT.get(os.path.basename(f)[:-4],('',0)); L.append((l+(100 if v==C[e] else 0)+(40 if f.endswith('HI.wav') else 0)-(60 if f.endswith('LO.wav') and e in('ANG','FEA') else 0),f))
    o=[]; n=0
    for _,f in sorted(L,reverse=True):
        y=clip(f); o+=[y,np.zeros(4300,np.float32)]; n+=len(y)+4300
        if n>sec*24000: break
    return bright(np.concatenate(o)[:int(sec*24000)]).astype(np.float32)
I_='/home/claude/dl/pocket/sherpa-onnx-pocket-tts-int8-2026-01-26/'
def eng8(n=1): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=I_+'lm_flow.int8.onnx',lm_main=I_+'lm_main.int8.onnx',encoder=I_+'encoder.onnx',decoder=I_+'decoder.int8.onnx',text_conditioner=I_+'text_conditioner.onnx',vocab_json=I_+'vocab.json',token_scores_json=I_+'token_scores.json'),num_threads=n)))
_R={}
def refs(who):
    if who in _R: return _R[who]
    f=T4+'ref_'+who+'.npz'
    if not os.path.exists(f):
        a=CAST[who]; r=dict(calm=ref(a,['NEU','SAD']),live=ref(a,['HAP','NEU']),ang=ref(a,['ANG']),fea=ref(a,['FEA'])); np.savez(f,**r)
    r=dict(np.load(f)); m={}
    if 'sad' not in r: r['sad']=ref(CAST[who],['SAD']); np.savez(f,**r)
    for k,y in r.items(): x=feat(y); hop=[feat(y[i:i+48000]) for i in range(0,len(y)-48000,24000)]; m[k]=dict(med=x['med'],mf=x['mf'],sd=np.std([h['mf'] for h in hop if h],0)+4,rg=float(np.percentile(x['st'],95)-np.percentile(x['st'],5)))
    _R[who]=(r,m); return _R[who]
AFRAID=re.compile(r"stop!|hit!|on top of us|can't|pinned|behind us|get out|medic|help|please|don't leave|got me|get down|incoming|in your holes|God|low here|dead|gone|where'?s",re.I)
def modes(who,how,t):
    if how=='q': return ['live','calm']
    if how=='t': return ['live','calm'] if not AFRAID.search(t) else ['live','fea']
    if who=='Ames': return ['fea','ang']
    if who=='Kowalski': return ['ang','ang']
    return ['fea','ang'] if AFRAID.search(t) else ['ang','fea']
def say(E,ref,t,seed,temp=.75):
    g=so.GenerationConfig(); g.reference_audio=ref; g.reference_sample_rate=24000; g.num_steps=4; g.extra={'temperature':str(temp),'seed':str(seed),'max_reference_audio_len':'14','max_frames':str(int(syl(t)/2.1*12.5+22))}; o=E.generate(t,g); return np.array(o.samples,np.float32)
syl=lambda t:sum(max(1,len(re.findall(r'[aeiouy]+',w))) for w in norm(t))
def rate(y,t,how,who,mode):
    x=feat(y)
    if not x: return -9,{}
    r,m=refs(who); base=m['live']; want=[w for w in norm(t) if w not in('haney','kowalski','doc','syrup','sarge','tully','doyle','ames','brooks','vance','petrov','sawyer')]; h=norm(hear(y)); g=sum(w in h for w in want)/max(1,len(want)) if want else 1
    s=x['st']; n=len(s); end=s[-min(9,n//4):].mean()-s[-min(38,n):-min(9,n//4)].mean(); rg=float(np.percentile(s,95)-np.percentile(s,5)); lift=12*np.log2(x['med']/m['calm']['med']); sp=syl(t)/x['sec']
    lo,hi={'q':(-1,3),'t':(0,5),'c':(3,10),'s':(5,14)}[how]; e=-max(0,lo-lift)*.16-max(0,lift-hi)*.12
    e-=max(0,(1.2 if shape(t)=='up' else 0)-end)*.2 if shape(t)=='up' else max(0,end+.4)*.18
    want_rg={'q':7,'t':9,'c':9,'s':9}[how]; e-=max(0,want_rg-rg)*.12 if n>25 else 0; e-=max(0,rg-19)*.08
    a,b={'q':(2.6,5.2),'t':(3,5.8),'c':(2.4,5.6),'s':(2.4,6.2)}[how]; e-=max(0,a-sp)*.5+max(0,sp-b)*.4
    like=float(np.linalg.norm((x['mf']-m[mode]['mf'])/m[mode]['sd'])/3.5); extra=max(0,len(h)-len(norm(t))*1.25-1)
    return g*3+e-max(0,like-4)*.2-extra*.5,dict(words=round(g,2),lift=round(float(lift),1),range=round(rg,1),end=round(float(end),1),rate=round(sp,1),like=round(like,2),mode=mode)
def chunks(t,how):
    P=[x.strip() for x in re.split(r'(?<=[.!?])\s+',t) if x.strip()]; lim=9 if how in'cs' else 5; o=[]
    for p in P:
        if o and (len(norm(o[-1]))<3 or len(norm(o[-1]))+len(norm(p))<=lim): o[-1]+=' '+p
        else: o.append(p)
    if len(o)>1 and len(norm(o[-1]))<2: z=o.pop(); o[-1]+=' '+z
    return o
def one(E,who,how,t,n,seed,last=None):
    r,m=refs(who); tx=spoken(t); tx=re.sub(r'\.(?=\s|$)','!',tx) if how=='s' else tx; best=(-99,None,None); M_=modes(who,how,t)
    for j in range(n+4):
        if j>=n and best[2] and best[2].get('words',0)>=.8 and best[0]>1.2: break
        mode=M_[0] if j%3<2 else M_[1]; y=trim(say(E,r[mode],tx,seed+j,{'q':.7,'t':.75,'c':.85,'s':.9}[how])); s,d=rate(y,t,how,who,mode); b=hf(y); s-=max(0,max(b[1],b[2])+10)*.3; x=feat(y)
        if last and x: s-=max(0,abs(12*np.log2(x['med']/last))-3)*.12
        if s>best[0]: best=(s,y,d)
        if j>=1 and best[0]>2.6 or j>=2 and best[0]>2.1: break
    return best
def perform(E,who,how,t,n=4,seed=500):
    C=chunks(t,how); o=[]; S=[]; last=None; rs=np.random.RandomState(len(t))
    for c in C:
        s,y,d=one(E,who,how,c,n,seed,last)
        if y is None: return -9,None,{}
        last=(feat(y) or {}).get('med'); y=y/(np.sqrt((y**2).mean())+1e-6)*.1; n0=min(400,len(y)//8); y=y.copy(); y[:n0]*=np.linspace(0,1,n0); y[-n0:]*=np.linspace(1,0,n0); S.append((s,d)); o.append(y)
        if c is not C[-1]: o.append(np.zeros(int(24000*({'q':.3,'t':.22,'c':.16,'s':.08}[how]+.16*rs.rand()+(.12 if c.endswith('?') else 0))),np.float32))
    return min(x[0] for x in S),np.concatenate(o),dict(words=round(float(np.mean([x[1].get('words',0) for x in S])),2),lift=[x[1].get('lift') for x in S],range=[x[1].get('range') for x in S],rate=[x[1].get('rate') for x in S],mode=[x[1].get('mode') for x in S],secs=round(sum(len(q) for q in o)/24000,1))
def key4(who,how,t): return hashlib.md5(f'{who}|{how}|{t}'.encode()).hexdigest()[:14]
def every():
    """all lines in the game, most often heard first"""
    out=[]; seen=set()
    def add(*x):
        if x not in seen and x[0] in CAST: seen.add(x); out.append(x)
    j=[json.load(open(f'../site/art/{f}.json')) for f in('say_one','say_two','say_new')]
    for l in [l for v in j[0].values() for l in v]: add(l[0],l[1],l[2])
    for who in json.load(open('../site/art/say_barks.json')):
        for k,(how,*ls) in BARK.items():
            for t in ls: add(who,how,t)
    import script3 as Z
    for w in Z.CALLERS:
        for k,(h,ls) in Z.CALL.items():
            for t in ls: add(w,h,t)
    for l in [l for q in j[1:] for v in q.values() for l in v]: add(l[0],l[1],l[2])
    return out
if __name__=='__main__' and ARG[1]=='work':
    p,of=int(ARG[2]),int(ARG[3]); E=eng8(1); L=every(); made=0
    for i,(w,h,t) in enumerate(L):
        f=T4+key4(w,h,t)+'.npz'
        if i%of!=p or os.path.exists(f): continue
        s,y,d=perform(E,w,h,t)
        if y is not None: np.savez(f,y=y,s=s); made+=1; print(i,len(L),w,h,round(s,2),t[:36],d,flush=True)
        if made>=45: sys.exit(3)
