"""Sounds worked out from what a thing is: size, thickness, material. Used for the weight that recordings of small objects never have."""
import numpy as np; from scipy.signal import lfilter,butter,sosfilt
SR=48000; TAU=2*np.pi
def leaf(w=1.85,h=3.6,t=.08,El=11e9,Et=2.4e9,rho=700.,top=1400.):
    """pitches and shapes of a planked oak gate leaf, ledged across (Et is raised for the ledges)"""
    Dl,Dt=El*t**3/12,Et*t**3/12; H=.45*(Dl*Dt)**.5; M=rho*t; o=[]
    for m in range(1,40):
        for n in range(1,24):
            f=np.pi/2*((Dl*(m/h)**4+2*H*(m*n/(h*w))**2+Dt*(n/w)**4)/M)**.5
            if 18<f<top: o.append((f,m,n))
    return sorted(o)
def ring(exc,modes,loss=.05,at=(.5,.3),soft=700.,rnd=None,dur=None):
    """drive a set of modes with a blow or a rub. loss .02 is a bell-like plank, .06 a jointed door, .1 one packed with moss"""
    r=rnd or np.random.default_rng(1); y=np.zeros(len(exc)); 
    for f,m,n in modes:
        f=f*(1+.03*r.standard_normal()); g=abs(np.sin(m*np.pi*at[1])*np.sin(n*np.pi*at[0]))*(.6+.8*r.random())/(1+(f/soft)**2)**.5*min(1,(f/55)**1.0); a=np.exp(-np.pi*f*loss/SR); w=TAU*f/SR; y+=lfilter([g*np.sin(w)],[1,-2*a*np.cos(w),a*a],exc)
    return y
def boom(v=1.,seed=1,dur=2.2,soft_ms=6.,loss=.055,at=(.55,.5)):
    """two leaves meeting: a broad soft blow, then a second lesser one as the other leaf answers"""
    r=np.random.default_rng(seed); n=int(dur*SR); e=np.zeros(n)
    for t0,g,ms in((0,1,soft_ms),(.031+.02*r.random(),.55,soft_ms*.8),(.10+.05*r.random(),.22,soft_ms)): k=int(ms/1000*SR); i=int(t0*SR); e[i:i+k]+=g*np.hanning(k)*(1+.35*r.standard_normal(k))
    return ring(e*v,leaf(),loss,at,rnd=r)
def groan(dur=3.6,seed=1,lo=14.,hi=46.,loss=.03,start=.1):
    """a heavy leaf turning on its iron pin: it sticks, lets go, sticks. Faster turning, faster slips."""
    r=np.random.default_rng(seed); n=int(dur*SR); e=np.zeros(n); t=start; ph=r.random()*6; hold=0
    while t<dur-.25:
        u=(t-start)/(dur-start); sp=np.sin(np.pi*min(1,u*1.02))**.7; rate=lo+(hi-lo)*sp*(.65+.35*np.sin(ph+u*7)); g=sp*(.35+.65*r.random())
        k=int(SR*(.0007+.0012*r.random())); i=int(t*SR); e[i:i+k]+=g*np.hanning(k); t+=1/rate*(1+.16*r.standard_normal()) 
        if r.random()<.02: t+=.05+.14*r.random()    # it catches
    pin=[(f*(1+.05*r.standard_normal()),1,1) for f in(212,338,521,790,1130,1640,2350)]
    return ring(e,leaf(top=700),loss*1.6,(.08,.35),soft=350,rnd=r)+.55*ring(e,pin,loss,(.5,.5),soft=900,rnd=r)
def noise(n,r,tilt=1.):
    X=np.fft.rfft(r.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); return np.fft.irfft(X/np.maximum(f,15)**(tilt/2)*30,n)
def gusts(n,r,mean=.5,rough=.35):
    """how hard the wind blows, moment to moment: slow swells with quicker shivers on top"""
    k=np.arange(0,n/SR+1,.05); g=np.zeros(len(k)); 
    for per,a in((17,.5),(7.3,.35),(2.9,.2),(.9,.09),(.35,.05)): g+=a*np.interp(k,np.arange(0,k[-1]+per*2,per),r.standard_normal(int(k[-1]/per)+3))
    return np.interp(np.arange(n)/SR,k,np.clip(mean+rough*g,.06,1.3))
def wind(dur=40.,seed=1,part='air',mean=.5,loop=True):
    """air: the body of it. pines: thin needles sing near 200*speed Hz. slits: gaps between the boards, low and breathy"""
    r=np.random.default_rng(seed); x=int(2*SR); n=int(dur*SR)+x; g=gusts(n,np.random.default_rng(seed//100+7),mean); o=np.zeros(n)
    B=int(.05*SR)
    if part=='air': z=noise(n,r,1.6); a=sosfilt(butter(2,[45,240],'band',fs=SR,output='sos'),z); b=sosfilt(butter(2,[200,900],'band',fs=SR,output='sos'),z); o=a*g**1.6+b*1.5*g**2.6
    if part=='pines':
        z=noise(n,r,.6)
        for c,p in((700,2.2),(1400,2.8),(2900,3.4),(5200,4.)): o+=sosfilt(butter(2,[c*.7,c*1.4],'band',fs=SR,output='sos'),z)*g**p*(1400/c)**.45
    if part=='slits':
        for j in range(5):
            f0=(150+70*j)*(1+.1*r.standard_normal()); own=np.clip(g*(.7+.6*gusts(n,r,.5,.5))-.32,0,2); z=r.standard_normal(n); ph=np.cumsum(TAU*f0*(.75+.5*own)/SR+.02*np.cumsum(z)*0); jit=sosfilt(butter(1,18,'low',fs=SR,output='sos'),z)*4.5; car=np.sin(ph+jit*2.2); o+=car*own**2.2*(.5+.5*r.random())
        o*=.25; o+=.12*sosfilt(butter(1,[180,700],'band',fs=SR,output='sos'),r.standard_normal(n))*g**3
    if loop: w=np.linspace(0,np.pi/2,x); o[:x]=o[:x]*np.sin(w)+o[-x:]*np.cos(w); o=o[:-x]     # its end runs into its start
    return o
