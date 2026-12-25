"""Sound in a place, second engine. What the first got wrong, put right:
 - a thing sounds from the whole of itself, not a dot: give `body` a list of points
 - heard with measured ears (SADIE II D1, University of York, Apache 2.0: the set Steam Audio uses), not a ball
 - a recording's own room is taken out before ours is put in (dry), but its lasting weight below 250 Hz is kept
 - loud and quiet stay further apart, since loudness is how we judge distance"""
import os,numpy as np,space as S
SR=48000; H=os.path.dirname(os.path.abspath(__file__))+'/'; _e=None
def ears():
    global _e
    if _e is None: z=np.load(H+'ears_sadie_d1.npz'); ir=z['ir']/32767*float(z['scale']); g=np.sqrt((np.abs(np.fft.rfft(ir,512))[:,:,2:60]**2).mean()); _e=(z['dir'],ir/g)
    return _e
def dry(x,keep=250,tail=.16):
    """hush the room a recording came with. For single blows only: it would shred a rattle or a creak. In each band above `keep` Hz, once a blow is over it must fall 20 dB in `tail` seconds; a new blow starts it afresh. Below that it is left alone: that is weight, not room."""
    from scipy.signal import butter,sosfiltfilt
    E=[keep,500,1000,2000,4000,8000]; lo=sosfiltfilt(butter(2,keep,'low',fs=SR,output='sos'),x); y=lo.copy(); rest=x-lo; h=240; fall=10**(-h/SR/tail)
    for i,e in enumerate(E):
        z=rest if i==len(E)-1 else sosfiltfilt(butter(2,E[i+1],'low',fs=SR,output='sos'),rest); rest=rest-z if i<len(E)-1 else rest; n=len(z)//h; v=np.sqrt((z[:n*h].reshape(n,h)**2).mean(1))+1e-9; v=np.convolve(np.pad(v,1,'edge'),[.25,.5,.25],'valid'); t=v.copy()
        for k in range(1,n): back=v[max(0,k-6):k].min(); t[k]=v[k] if v[k]>2.2*back else min(v[k],t[k-1]*fall)
        g=np.clip(t/v,.02,1); y+=z*np.interp(np.arange(len(z)),(np.arange(n)+.5)*h,g)
    return y
def panel(x0,x1,z0,z1,nx=4,nz=3,y=0.): return [(x,y,z) for x in np.linspace(x0,x1,nx) for z in np.linspace(z0,z1,nz)]
def ground(f,src,lis,sigma=2.5e5):
    """what soft earth does to sound skimming over it, against no ground at all (Delany-Bazley earth, spherical wave). It eats a band in the low middle, more the further you are. sigma: 5e4 snow, 2.5e5 turf and mud, 2e7 packed road or stone"""
    from scipy.special import wofz
    f=np.maximum(f,20.); k=2*np.pi*f/S.C; R=float(np.hypot(src[0]-lis[0],src[1]-lis[1])); hs,hr=max(.05,src[2]),max(.05,lis[2]); r1=np.hypot(R,hs-hr); r2=np.hypot(R,hs+hr); g=(hs+hr)/r2; X=1000*f/sigma; Z=1+9.08*X**-.75+1j*11.9*X**-.73
    b=1/Z; Rp=(g-b)/(g+b); w=np.sqrt(1j*k*r2/2)*(g+b); F=1+1j*np.sqrt(np.pi)*w*wofz(w); Q=Rp+(1-Rp)*F; blur=np.exp(-.9*k*k*3e-6*min(r1,200.))       # moving air keeps the two paths from cancelling cleanly
    return np.conj(Q)*r1/r2*np.exp(1j*k*0)*blur,(r2-r1)/S.C
def hear(x,body,lis,yaw=0.,walls=(),tail=2.2,seed=0,order=3,spread=.004,forest=40.,echo=-38.,sigma=2.5e5):
    """x at 1 m, coming from every point of `body` together. Low notes add up as one push; high ones arrive slightly apart, which is what makes a big thing sound big.
    walls: upright faces only, the ground is dealt with here. forest: metres from the road to the trees; echo: how loud the wood answers, dB against the sound at 1 m. The answer hardly fades as you walk away while the sound itself does, and that is how an ear knows far from near."""
    r=np.random.default_rng(seed); n=len(x)+int(tail*SR); N=1<<int(np.ceil(np.log2(n))); f=np.fft.rfftfreq(N,1/SR); X=np.fft.rfft(x,N); a=S.air(f); U,IR=ears(); acc={}; m=len(body); lis=np.array(lis,float)
    for b,p in enumerate(body):
        late=0 if m==1 else r.uniform(0,spread); g=(1 if m==1 else r.uniform(.6,1.4))/m
        for q,seq in S.images(p,lis,list(walls),order if m<4 else min(order,2)):
            v=q-lis; d=max(.4,float(np.linalg.norm(v))); fwd=v[1]*np.cos(yaw)+v[0]*np.sin(yaw); left=-(v[0]*np.cos(yaw)-v[1]*np.sin(yaw)); k=int((U@(np.array([fwd,left,v[2]])/d)).argmax()); G,dt=ground(f,q,lis,sigma)
            T=g*10**(-a*d/20)/d*np.exp(-2j*np.pi*f*(d/S.C+late))*(1+G*np.exp(-2j*np.pi*f*dt))
            for i in seq: T=T*walls[i].back/(1+1j*f/walls[i].soft)
            acc[k]=acc.get(k,0)+T
    o=np.zeros((2,len(f)),complex)
    for k,T in acc.items():
        for e in(0,1): o[e]+=T*np.fft.rfft(IR[k,e],N)
    if m>1: fc=1/(2*np.pi*spread*.5+1e-9); o*=np.sqrt((1+(f/fc)**2*m)/(1+(f/fc)**2))**.9      # many points fall out of step up high: give that back
    if echo:
        c0=np.mean(body,0); d0=float(np.linalg.norm(c0-lis)); t=np.arange(int(tail*SR))/SR
        for side in(-1,1):       # each edge of the wood answers from its own side, later the nearer you stand to the source
            w=forest*r.uniform(.85,1.2); path=2*np.hypot(w,d0/2); t0=path/S.C; far=20*np.log10(2*forest/path); u=t-t0; env=np.where(u>0,np.exp(-u/.38)*np.minimum(1,u/.05),0)
            for e in(0,1): z=env*r.standard_normal(len(t)); z/=np.sqrt((z**2).sum()); near=1. if (e==0)==(side<0) else .6; o[e]+=np.fft.rfft(z,N)*10**((echo+far)/20)*near/(1+1j*f/1500.)*np.minimum(1,f/90.)*10**(-a*path/20)
    return np.stack([np.fft.irfft(X*o[e],N)[:n] for e in(0,1)],1).astype(np.float32)
