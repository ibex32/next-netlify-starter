"""Where a sound is, and how far it carries. Units: metres, seconds, dB SPL. Night air at 0 C, 85% damp, unless told otherwise."""
import numpy as np, itertools
SR=48000; C=331.5
def air(f,T=273.15,hum=85.):
    """dB lost per metre at each pitch (ISO 9613-1): why distant things are dull as well as quiet"""
    f=np.maximum(np.asarray(f,float),1.); t=T/293.15; h=hum*10**(-6.8346*(273.16/T)**1.261+4.6151)
    o=24+4.04e4*h*(.02+h)/(.391+h); n=t**-.5*(9+280*h*np.exp(-4.17*(t**(-1/3)-1)))
    return 8.686*f*f*(1.84e-11*t**.5+t**-2.5*(.01275*np.exp(-2239.1/T)/(o+f*f/o)+.1068*np.exp(-3352/T)/(n+f*f/n)))
def fade(d): return -20*np.log10(max(d,.3))           # twice as far, 6 dB quieter
def aweight(f): f=np.maximum(f,1.); q=f*f; return 20*np.log10(12194**2*q*q/((q+20.6**2)*np.sqrt((q+107.7**2)*(q+737.9**2))*(q+12194**2)))+2
def loud(x,win=.125):
    """loudest eighth of a second, as an ear weighs it (dB relative to full scale)"""
    n=len(x); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); y=np.fft.irfft(X*10**(aweight(f)/20),n); w=min(n,int(win*SR)); c=np.cumsum(np.r_[0,y**2]); return float(10*np.log10(((c[w:]-c[:-w])/w).max()+1e-14))
def reach(x,spl,floor=25.):
    """metres at which a sound of `spl` dB at 1 m sinks into a night of `floor` dB. Soft ground takes about 5 dB, and trees beyond 60 m up to 12 more. Wind against it shortens this again."""
    n=len(x); P=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(n,1/SR); P*=10**(aweight(f)/10); P/=P.sum(); a=air(f); lo,hi=.3,5000.
    for _ in range(40):
        d=(lo*hi)**.5; L=spl+fade(d)-(4.8 if d>30 else 0)-min(12,max(0,d-60)*.06)+10*np.log10((P*10**(-a*d/10)).sum()+1e-30); lo,hi=(d,hi) if L>floor else (lo,d)
    return round(lo)
# ---- surfaces: a rectangle, how much it gives back, and the pitch above which it gives back little
class Wall:
    def __init__(s,axis,at,lo,hi,back,soft): s.a,s.at,s.lo,s.hi,s.back,s.soft=axis,at,lo,hi,back,soft
def gatehouse(gap=3.7,T=2.5,walk=3.91,houses=14.):   # numbers from forge/assets/gatehouse.py; +y is inside the settlement
    h=T/2; I=1e3
    return [Wall(0,-gap/2,(-I,-h,0),(I,h,6.4),.8,5000),Wall(0,gap/2,(-I,-h,0),(I,h,6.4),.8,5000),Wall(2,walk,(-gap/2,-h,-I),(gap/2,h,I),.75,4500),Wall(2,0.,(-I,-I,-I),(I,I,I),.45,900),Wall(1,houses,(-14,-I,0),(14,I,3.2),.6,3000)]
def images(src,lis,walls,order=4):
    out=[(np.array(src,float),())]; src,lis=np.array(src,float),np.array(lis,float)
    for k in range(1,order+1):
        for q in itertools.product(range(len(walls)),repeat=k):
            if any(q[i]==q[i+1] for i in range(k-1)): continue
            im=[src]; 
            for i in q: p=im[-1].copy(); p[walls[i].a]=2*walls[i].at-p[walls[i].a]; im.append(p)
            at=lis; ok=True
            for i,p in zip(q[::-1],im[:0:-1]):     # walk back from the listener: does the path really touch each surface?
                W=walls[i]; d=p-at
                if abs(d[W.a])<1e-6: ok=False;break
                t=(W.at-at[W.a])/d[W.a]
                if not 1e-4<t<1-1e-6: ok=False;break
                at=at+d*t
                if any(at[j]<W.lo[j]-1e-6 or at[j]>W.hi[j]+1e-6 for j in range(3) if j!=W.a): ok=False;break
            if ok: out.append((im[-1],q))
    return out
def ears(f,dx,dy,yaw):   # a round head: the far ear hears later and duller
    th=np.arctan2(dx,dy)-yaw; a=.0875; b=2*C/a; w=2j*np.pi*f; R=[]
    for side in(-1,1):
        c=np.cos(th-side*np.pi/2*1.05); al=1.05+.95*c; ang=np.arccos(np.clip(c,-1,1)); late=(a/C)*((1-np.cos(ang)) if ang<np.pi/2 else (1+ang-np.pi/2)); R.append((al*w+b)/(w+b)*np.exp(-w*late))
    return R
def place(x,src,lis,yaw=0.,walls=None,shut=None,trees=True,stereo=True,tail=1.6,seed=0):
    """x is the sound as heard at 1 m. Returns it as heard at `lis` (facing yaw, 0 is +y, pi is -y). shut: 'struck' = made on the far face of the shut gate, 'beyond' = made outside it."""
    n=len(x)+int(tail*SR); N=1<<int(np.ceil(np.log2(n))); X=np.fft.rfft(x,N); f=np.fft.rfftfreq(N,1/SR); a=air(f); L=np.zeros(len(f),complex); R=L.copy(); walls=walls if walls is not None else []
    for p,q in images(src,lis,walls):
        v=p-np.array(lis,float); d=max(.4,float(np.linalg.norm(v))); H=10**(-a*d/20)/d*np.exp(-2j*np.pi*f*d/C)
        for i in q: H=H*walls[i].back/(1+1j*f/walls[i].soft)
        if stereo: l,r=ears(f,v[0],v[1],yaw); L+=H*l; R+=H*r
        else: L+=H
    if shut=='struck': g=1/(1+1j*f/1900.)**2; L*=g;R*=g
    if shut=='beyond': m=10**(-np.clip(20*np.log10(56*np.maximum(f,20))-47,0,60)/20)+.13/(1+1j*f/5000.); L*=m;R*=m   # what the oak lets through, plus what comes in at the gaps
    if trees:          # the forest edge gives a little back, late and dull
        r=np.random.default_rng(seed+5); t=np.arange(int(tail*SR))/SR; d=float(np.linalg.norm(np.array(src,float)-np.array(lis,float)))
        for k,Z in enumerate((L,R) if stereo else (L,)):
            e=np.where(t>.16,np.exp(-(t-.16)/.34)*np.minimum(1,(t-.16)/.12),0)*r.standard_normal(len(t))*np.interp(t,(k_:=np.arange(0,tail+.1,.05)),r.random(len(k_))**2); Z+=np.fft.rfft(e,N)*.0007/(1+1j*f/1300.)**2*np.minimum(1,f/120.)*(3/max(3,d))**.3
    y=[np.fft.irfft(X*Z,N)[:n] for Z in ((L,R) if stereo else (L,))]
    return np.stack(y,1).astype(np.float32) if stereo else y[0].astype(np.float32)
