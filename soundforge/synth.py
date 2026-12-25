"""The builder: sounds from nothing but size, stuff and movement. No recordings.
A link is a steel ring, so it rings where a ring of that size must. A chain is many links, each struck when the movement brings it to the next."""
import numpy as np; from scipy.signal import lfilter,butter,sosfilt
import model as M
SR=48000
def ring_modes(rod,rad,n=6,E=2.0e11,rho=7800):
    """pitches of a bent iron ring: rod thickness and ring radius in metres"""
    c=np.sqrt(E/rho)*(rod/4)/rad**2/(2*np.pi); return [c*k*(k*k-1)/np.sqrt(k*k+1) for k in range(2,2+n)]
def clink(r,rod=.014,rad=.036,hard=1.,loose=.5):
    """two links meeting. Slack links ring, loaded ones only tick. No two links are alike: worn, bent, hung differently, so each sings its own chord."""
    n=int(.35*SR); e=np.zeros(n); w=max(3,int(SR*(.00008+.0003*(1-hard)))); e[:w]=np.hanning(w); y=np.zeros(n)
    for ring in(r.uniform(.72,1.),r.uniform(.95,1.3)):
        F=[f*k for f in ring_modes(rod,rad) for k in(1.,r.uniform(.60,.72),r.uniform(1.01,1.06))]+list(r.uniform(700,3800,5))     # in its plane, out of it, the oval's split, and the pair swinging as one lump
        for f in F:
            g=f*ring*r.uniform(.93,1.07)
            if g>19000: continue
            t60=(.012+.16*loose*r.uniform(.1,1.)**2)*(3500/max(g,1500))**.5; a=np.exp(-6.9/(t60*SR)); q=2*np.pi*g/SR; y+=r.uniform(.05,1)**1.5*(3000/max(g,3000))**.5*lfilter([np.sin(q)],[1,-2*a*np.cos(q),a*a],e)
    y/=np.abs(y).max(); lump=sosfilt(butter(1,[350,5000],'band',fs=SR,output='sos'),r.standard_normal(n))*np.exp(-np.arange(n)/SR/r.uniform(.003,.012)); return y+.5*lump/np.abs(lump).max()
def grains(xs,longest=.16,most=60):
    """real clinks cut out of recordings, each from its own strike to just before the next"""
    o=[]
    for x in xs:
        h=96; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); up=np.r_[0,np.maximum(0,np.diff(np.log(e+e.max()*.004)))]; P=[i for i in range(2,len(e)-3) if up[i]>.45 and up[i]==up[max(0,i-6):i+7].max() and e[i:i+4].max()>e.max()*.06]
        for i,j in zip(P,P[1:]+[len(e)]):
            g=x[max(0,(i-1)*h):min(j*h-h,(i-1)*h+int(longest*SR))].copy()
            if len(g)<900: continue
            k=min(len(g)//2,1200); g[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2; g[:24]*=np.linspace(0,1,24); o.append(g/np.abs(g).max())
    return o[:most]
def chain(seed=1,secs=2.9,run=1.95,rod=.014,rad=.036,step=.055,bank=None,low=0.,wood=.55):
    """pulled through a ring with a jerk or two, then let fall in a heap on timber"""
    r=np.random.default_rng(seed); n=int(secs*SR); y=np.zeros(n+SR); weight=wood
    if bank is None: bank=[clink(r,rod,rad,r.uniform(.2,1),r.uniform(.05,1)) for _ in range(40)]
    else: import forge as K; bank=[K.pitch(g,low+r.uniform(-2.2,2.2)) for g in bank for _ in range(2 if len(bank)<30 else 1)]
    def add(t,v): b=bank[int(r.integers(len(bank)))]; i=int(max(0,t)*SR); m=min(len(b),len(y)-i); y[i:i+m]+=b[:m]*v if m>0 else 0
    t=0.; ph=r.uniform(0,6)
    while t<run:       # speed of the pull sets how fast links jump the ring, and how hard
        v=.35+.55*(t/run)+.35*np.sin(ph+t*r.uniform(4.6,5.2)); v=max(.12,v); add(t,.5*v**1.2*r.uniform(.6,1.2)); [add(t+r.exponential(.018),.22*v*r.uniform(.2,1)) for _ in range(int(r.poisson(2.2)))]; t+=step/v*r.uniform(.8,1.2)*.42
    T0=run+.02         # a falling chain lands link by link, each a little faster than the last
    for k in range(44): h=.12+.9*k/44; tt=T0+(np.sqrt(2*h/9.81)-np.sqrt(.24/9.81)); add(tt+r.normal(0,.006),.30*np.sqrt(h)*r.uniform(.5,1.3)); [add(tt+r.exponential(.05),.16*r.uniform(.2,1)) for _ in range(2)]
    y=y[:n]; wood=np.zeros(n); i=int(T0*SR)
    for k in range(9): j=i+int(k*.042*SR+r.uniform(0,900)); wood[j:j+240]+=np.hanning(240)*r.uniform(.3,1) if j+240<n else 0
    b=M.ring(wood,M.leaf(top=900),.06,(.5,.4),soft=500,rnd=r); return y/np.abs(y).max()+weight*b/np.abs(b).max()
