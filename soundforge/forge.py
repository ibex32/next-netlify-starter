"""The sound forge. Seven steps, and every step leaves its sound behind so a fault can be heard where it began.
 1 found     the recording as it came            4 joined   the layers together, four takes
 2 cleaned   the right moment cut out, hum gone  5 placed   heard in the gatehouse from where you stand
 3 shaped    pitched, fitted, filtered           6 judged   critic.py       7 scene.py mixes a night
python3 soundforge/forge.py gate-shut ..."""
import sys,os,json,copy,hashlib,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear,find as FD,model as M,space as S
from scipy.signal import butter,sosfiltfilt,resample_poly,stft,istft; from fractions import Fraction
SR=48000; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; TMP=os.environ.get('SF_TMP','/tmp/soundforge/'); WORK=os.environ.get('SF_WORK',TMP+'work/'); SRC=os.environ.get('SF_SRC',TMP+'src/'); os.makedirs(WORK,exist_ok=True)
def fetch(i):
    """a recording from the shelf, brought from where it lives the first time it is wanted"""
    k,f=i.split('/',1); p=f'{SRC}{k}/{f}'
    if not os.path.exists(p):
        import urllib.request,urllib.parse; os.makedirs(os.path.dirname(p),exist_ok=True)
        U=[f'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{s}/{f}' for s in('dev','eval')] if k=='fsd50k' else ['https://raw.githubusercontent.com/Robj1925/free-sfx-library/main/sounds/'+urllib.parse.quote(f)]
        import time
        for w in(0,5,30,90):      # they slow down callers in a hurry
            time.sleep(w)
            for u in U:
                try: open(p+'.part','wb').write(urllib.request.urlopen(u,timeout=90).read()); os.replace(p+'.part',p); return p
                except Exception: pass
        raise RuntimeError('could not fetch '+i)
    return p
def plan_of(n):
    """the newest plan for a sound: this session's if there is one, else the one kept in the kit"""
    p=WORK+n+'/plan.json'; return p if os.path.exists(p) else HERE+f'plans/{n}.json'
db=lambda v:10**(v/20)
def seed(*a): return int(hashlib.md5('|'.join(map(str,a)).encode()).hexdigest()[:8],16)
def raw(i): return ear.load(fetch(i))
def filt(x,lo=None,hi=None,o=2):
    if len(x)<64: return x
    if lo: x=sosfiltfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi and hi<SR*.48: x=sosfiltfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def env(x,ms=5): h=int(SR*ms/1000); n=max(1,len(x)//h); return np.sqrt((x[:n*h].reshape(n,-1)**2).mean(1)+1e-14) if len(x)>=h else np.array([1e-7])
def strong(x,ms=40): e=env(x,ms); return float(e.max())
# ---- 2 clean
def hush(x,least=.12):
    """takes away the steady hiss under a recording, never all of it: scrubbed silence sounds worse than hiss"""
    if len(x)<8192: return x
    f,t,Z=stft(x,SR,nperseg=2048,noverlap=1536); A=np.abs(Z); fr=(A**2).sum(0); q=fr<=np.percentile(fr,12); N=np.sqrt((A[:,q]**2).mean(1))[:,None]
    G=np.clip(1-(1.6*N/(A+1e-9))**2,least**2,1)**.5; k=np.ones(5)/5; G=np.apply_along_axis(lambda v:np.convolve(np.pad(v,2,'edge'),k,'valid'),1,G); G=np.apply_along_axis(lambda v:np.convolve(np.pad(v,2,'edge'),k,'valid'),0,G); y=istft(Z*G,SR,nperseg=2048,noverlap=1536)[1]; return y[:len(x)]
def moments(x,lo,hi):
    """places in a recording where something happens, cut to between lo and hi seconds"""
    e=env(x,5); d=20*np.log10(e/e.max()); fl=np.percentile(d,10); th=max(-34,min(fl+9,-12)); on=d>th; o=[]; i=0; n=len(on); gap=int(max(.06,lo*.35)/.005)
    while i<n:
        if on[i]:
            j=i; last=i
            while j<n and j-last<gap: last=j if on[j] else last; j+=1
            o.append((i,last+1)); i=j
        else: i+=1
    R=[]
    for a,b in o:
        a=max(0,a-2)*.005; b=min(n,b+10)*.005
        if b-a<lo: b=min(len(x)/SR,a+lo)
        if b-a>=min(lo,.05)*.8:
            if b-a<=hi: R.append((a,b))
            else: R+=[(s,s+hi) for s in np.arange(a,b-hi+.01,max(.4,hi*.5))]
    return R[:14] or [(0,min(len(x)/SR,hi))]
_seg={}; NOT=r'dragon|zipper|crystal|scissor|halloween|cat |meow|monster|zombie|toilet|toy|cartoon|glitch|synth|ukulele|guitar|remix|voice|mouth|bird|chair roll|ikea|plastic|fridge|microwave'
def cut(i,phrase,lo,hi,nth=0):
    """the moment of this recording that sounds most like the phrase"""
    k=(i,phrase,lo,hi)
    if k not in _seg:
        x=filt(raw(i),38); q=[p.strip() for p in phrase.split('|')]; R=[r for r in moments(x,lo,hi)]; B=[x[int(a*SR):int(b*SR)] for a,b in R]; s=(ear.hear(B)@ear.words(['the sound of '+p for p in q]).T); s=s[:,0]-.35*np.maximum(0,s[:,1:]).max(1) if len(q)>1 else s[:,0]
        pw=np.array([20*np.log10(strong(b)+1e-9) for b in B]); s=s+.004*(pw-pw.max()); q=np.argsort(-s); _seg[k]=[(*R[j],float(s[j])) for j in q if s[j]>s[q[0]]-.12 and pw[j]>pw.max()-14] or [(*R[q[0]],float(s[q[0]]))]
    return _seg[k][nth%len(_seg[k])]     # other moments of the same recording make the most natural other takes
def clean(i,phrase,lo,hi,nth=0):
    a,b,s=cut(i,phrase,lo,hi,nth); x=filt(raw(i),38); f=20*np.log10(np.percentile(env(x),8)/env(x).max()); y=hush(x) if f>-58 else x; p=max(0,int((a-.004)*SR)); y=y[p:int(b*SR)].copy(); k=min(len(y)//8,int(.012*SR)); y[:min(96,len(y))]*=np.linspace(0,1,min(96,len(y))); y[-k:]*=np.linspace(1,0,k); return y/max(1e-6,strong(y)),(round(a,2),round(b,2))
# ---- 3 shape
def pitch(x,st): f=Fraction(2**(-st/12)).limit_denominator(60); return resample_poly(x,f.numerator,f.denominator) if st else x     # played slower: lower and longer, as a bigger thing would be
def fit(x,secs,r):
    """make a creak or scrape last as long as it needs to: gently stretched up to 1.35x, then continued by overlapping its own middle, never looped plainly"""
    n=int(secs*SR)
    if len(x)>=n: return x[:n]
    g=n/len(x)
    if g<=1.35: import librosa; return librosa.effects.time_stretch(x.astype(np.float32),rate=1/g,n_fft=2048,hop_length=256)[:n]
    e=env(x,60); g_=np.interp(np.arange(len(x)),(np.arange(len(e))+.5)*.06*SR,np.clip(np.percentile(e,75)/e,.7,3.)); x=x*g_; y=x.copy()     # lift its quiet stretches first, or the join leaves holes
    while len(y)<n:
        a=int(len(x)*r.uniform(.1,.4)); b=int(len(x)*r.uniform(.8,1.)); p=pitch(x[a:b],r.uniform(-1.2,1.2)); c=min(int(.18*SR),len(p)//3,len(y)//3); w=np.linspace(0,np.pi/2,c); o=np.zeros(len(y)+len(p)-c); o[:len(y)]=y; o[len(y)-c:len(y)]*=np.cos(w); p=p.copy(); p[:c]*=np.sin(w); o[len(y)-c:]+=p; y=o
    return y[:n]
def ends(x,s): k=min(len(x)-1,int(s*SR)); x=x.copy(); x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**1.5; return x
def bed(X,n,r):
    """a long seamless stretch from a shorter recording: pieces in shuffled order with long equal-power overlaps, evened in level"""
    def even(x): e=env(x,400); return x/np.sqrt((x**2).mean()+1e-12)*.1*np.interp(np.arange(len(x)),np.arange(len(e))*int(.4*SR)+.2*SR,np.clip(np.median(e)/e,.45,1.8))
    X=[even(x) for x in (X if isinstance(X,list) else [X])]; c=int(2.5*SR); L0=int(9*SR); y=np.zeros(n+c+L0*2); p=0; turn=0
    while p<n+c:
        x=X[turn%len(X)]; turn+=1; L=min(len(x),L0); a=int(r.integers(0,max(1,len(x)-L))); s=x[a:a+L].copy(); k=min(c,len(s)//3); w=np.linspace(0,np.pi/2,k); s[:k]*=np.sin(w); s[-k:]*=np.cos(w); y[p:p+len(s)]+=s; p+=len(s)-k
    w=np.linspace(0,np.pi/2,c); o=y[c:c+n].copy(); o[-c:]=o[-c:]*np.cos(w)+y[:c]*np.sin(w); return o   # the end runs into the start
def hits(kind,r):
    if kind=='taps':     # it tries, waits, tries elsewhere. No two visits share a rhythm.
        R=(((.55,.62),(1,.34),(.8,1.5),(.6,.21),(.95,9)),((.9,1.35),(.5,.27),(.7,.9),(1,9)),((.4,.19),(.6,.23),(1,1.9),(.75,9)),((1,1.7),(.85,.55),(.45,.8),(.65,9))); t=.01; o=[]
        for v,d in R[int(r.integers(4))]: o.append((t,v*r.uniform(.8,1.1))); t+=d*r.uniform(.8,1.25)
        return o
    if kind=='strains':  # weight comes on by degrees, with held breath between
        R=((0,.55),(1.25,.8),(2.9,1.)),((0,.8),(2.1,1.),(3.9,.5)),((0,.5),(.95,.6),(2.4,1.)),((0,1.),(2.7,.75)); return [(t*r.uniform(.9,1.1)+.01,v) for t,v in R[int(r.integers(4))]]
    if kind=='links':    # a chain is a crowd of links: each jumps the ring, faster as it runs away, then lands in a heap
        o=[]; t=.0
        while t<2.0: u=t/2.0; o.append((t,r.uniform(.12,.5)*(.5+.7*u))); [o.append((t+r.uniform(.004,.03),r.uniform(.05,.25))) for _ in range(int(r.integers(3)) if 0 else 2)]; t+=r.uniform(.035,.15)*(1.35-.8*u)
        for _ in range(34): o.append((2.0+abs(r.uniform(-.3,.3))**1.6*1.6,r.uniform(.2,1.)))
        return sorted(o)
    t=.1; o=[]
    while t<2.6: o.append((t,r.uniform(.15,1)**1.5)); t+=r.uniform(.05,.34)
    return o
def thump(seed_=1):
    r=np.random.default_rng(seed_); n=int(.5*SR); e=np.zeros(n); k=int(.005*SR); e[:k]=np.hanning(k); return M.ring(e,[(f*(1+.06*r.standard_normal()),1,1) for f in(74,118,171,246,331,470)],.075,(.5,.5),soft=260,rnd=r)
def made(l,r):
    k=l['model']; s=int(r.integers(1e6)); x=M.boom(l.get('v',1),s) if k=='boom' else M.groan(l.get('dur',3),s) if k=='groan' else thump(s) if k=='thump' else M.wind(40,s,k.split(':')[1]); return x/strong(x)
def choose(l,used=(),n=10,ban=()):
    import re; lo,hi=l['len']; o=[]
    for s,c in FD.find(l['find'],400 if l.get('must') else 60,(lo*.9,99)):
        t=(c.get('says','')+' '+c['id'].split('/')[-1]).lower()
        if l.get('must') and not re.search(l['must'],t) or re.search(NOT,t) or l.get('never') and re.search(l['never'],t): continue     # what its owner called it has to agree
        if c['id'] in used or c['id'] in ban or c.get('empty'): continue
        q=s-.05*max(0,c['floor_db']+42)-(.8 if c['clipped']>20 else 0)-(.5 if c['jumps']>6 else 0)-(.5 if c['high']<900 and not l.get('lp',9e9)<1500 else 0); o.append((q,c['id']))
    return [i for _,i in sorted(o,reverse=True)[:n]]
EQ=dict(low=(85,1.),mud=(270,.9),box=(680,.8),harsh=(3300,.9),air=(8500,1.))
def bell(x,b,g):
    f0,w=EQ[b]; n=len(x); f=np.maximum(np.fft.rfftfreq(n,1/SR),1); return np.fft.irfft(np.fft.rfft(x)*db(g*np.exp(-.5*(np.log2(f/f0)/w)**2)),n)
# ---- 1 to 4
def build(name,E,plan,take=0,keep=None):
    """plan: {layer: {ids:[...], db:+, pitch:+}}  ->  the joined sound, normalised to its loudest moment"""
    r=np.random.default_rng(seed(name,take,plan.get('_seed',0))); n=int(E['secs']*SR); y=np.zeros(n); parts={}
    for k,l in E['layers'].items():
        p=plan.get(k,{}); g=db(l['db']+p.get('db',0)); 
        if p.get('off'): continue
        ids=p.get('ids',[]); one=lambda j:clean(ids[(take+j)%len(ids)],l['find'],*l['len'],nth=(take+j)//len(ids))[0]
        def shape(x):
            x=pitch(x,l.get('pitch',0)+p.get('pitch',0)+r.uniform(-1.1,1.1)); 
            if 'fit' in l: x=fit(x,l['fit']*r.uniform(.86,1.03),r)
            x=filt(x,l.get('hp'),l.get('lp')*r.uniform(.92,1.08) if l.get('lp') else None); x=x*np.linspace(.35,1,len(x))**1.4 if l.get('swell') else x; return ends(x,l['ends']) if 'ends' in l else x
        o=np.zeros(n)
        if l.get('bed'): o=filt(bed([raw_bed(i) for i in ids],n,r) if ids else made(l,r)[:n],l.get('hp'),l.get('lp')); o=o/np.sqrt((o**2).mean())*.3
        else:
            H=hits(l['hits'],type('R',(),dict(integers=lambda s_,k,_t=take:_t%k,uniform=(g_:=np.random.default_rng(seed(name,l['hits'],take,plan.get('_seed',0)))).uniform))()) if 'hits' in l else [(l['at'],1.)]
            for j,(t,v) in enumerate(H):
                x=shape(one(j+l.get('other',0))) if ids else filt(made(l,r),l.get('hp'),l.get('lp')); x=x/max(1e-6,strong(x)); a=int(max(0,t+(r.uniform(-.03,.03) if t>.1 and 'tight' not in l and 'hits' not in l else 0))*SR); m=min(len(x),n-a)
                if m>0: o[a:a+m]+=x[:m]*v
        o*=g*db(r.uniform(-1,1)); y+=o; parts[k]=o
    for b,g in plan.get('_eq',{}).items(): y=bell(y,b,g)
    if not E.get('loop'):
        e=env(y); a=max(0,int(np.argmax(e>e.max()*db(-40)))-1)*int(.005*SR); y=np.r_[y[a:],np.zeros(a)]; parts={k:np.r_[v[a:],np.zeros(a)] for k,v in parts.items()}; y=ends(y,.12)     # it answers at once
    f=1/max(1e-6,np.abs(y).max())*.89; 
    if keep is not None: keep.update({k:v*f for k,v in parts.items()})
    return (y*f).astype(np.float32)
_bed={}
def raw_bed(i):
    if i not in _bed: _bed[i]=filt(raw(i),45)
    return _bed[i]
