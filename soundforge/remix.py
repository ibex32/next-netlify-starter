"""Matt's way, chosen by ear in a blind test on 25 December 2026: one or two excellent real recordings, lowered and joined, and nothing else.
remix([(recording, start s, from s, to s, semitones, dB), ...], seconds)"""
import numpy as np,forge as K
SR=48000
def remix(parts,secs):
    y=np.zeros(int(secs*SR))
    for i,at,a,b,st,db in parts:
        x=K.filt(K.raw(i),60); x=x[int(a*SR):int(b*SR) if b else None].copy(); k=min(480,len(x)//8); x[:96]*=np.linspace(0,1,96); x[-k:]*=np.linspace(1,0,k); x=K.pitch(x,st); x=x/np.abs(x).max()*K.db(db); p=int(at*SR); m=min(len(x),len(y)-p); y[p:p+m]+=x[:m]
    return K.ends(y,.15)/np.abs(y).max()*.89
OLD='fsd50k/135448.wav'; DROP='fsd50k/386213.wav'; COMBO='fsd50k/386218.wav'
CHAIN_OPEN=[[(OLD,0,.1,2.05,-2,0),(DROP,1.83,0,None,-2,0)],                                    # after the one Matt called excellent: a gate swinging open
       [(OLD,0,.42,.98,-3,0),(OLD,.78,.96,1.72,-2.4,0),(OLD,1.62,.08,.40,-3.4,-3),(DROP,2.02,0,None,-3.2,0)],   # hauled in three pulls
       [(OLD,0,.96,1.70,-1.2,-1),(OLD,.72,.42,.98,-1.6,0),(COMBO,1.38,0,None,-2.5,-1),(DROP,1.52,0,None,-1.2,-3)]]  # shorter, dropped sooner
f=lambda n:f'fsd50k/{n}.wav'
GATE_OPEN={   # each is one or two real doors, lowered. (recording, start, from, to, semitones, dB)
 'big door':[(f(376477),0,.08,.40,-4,-9),(f(273466),.28,.12,4.35,-3,0)],
 'two pulls':[(f(376477),0,.62,1.25,-4,-3),(f(104103),.75,.14,1.95,-6,0),(f(104103),3.3,2.34,3.45,-6.5,-2)],
 'timber':[(f(213392),0,.15,1.02,-4,-9),(f(318892),.55,2.72,5.35,-5,0),(f(318892),3.95,6.52,7.7,-5.5,-1)]}
GATE_SHUT={
 'massive':[(f(273466),0,1.9,4.28,-4,-11),(f(110104),2.95,.07,None,-3,0)],
 'scrape':[(f(273466),0,1.1,3.2,-3.5,-10),(f(213392),2.0,.1,None,-3.5,-3),(f(339369),3.02,.12,None,-1.5,0)],
 'mansion':[(f(318892),0,2.75,4.45,-5,-9),(f(318892),2.15,4.5,5.35,-4,-10),(f(367221),2.75,.24,2.7,-4,0)]}
# chosen by ear, blind and in the scene, 25 December 2026: 'massive'. Its siblings keep the slam and change the swing.
GATE_SHUT_TAKES=[GATE_SHUT['massive'],
 [(f(104103),0,.14,1.95,-6,-12),(f(104103),2.62,2.34,2.75,-6,-13),(f(110104),3.2,.07,None,-3.8,0)],
 [(f(318892),0,2.75,4.45,-5,-10),(f(318892),2.05,4.5,5.3,-4.5,-12),(f(110104),2.85,.07,None,-2.3,0)]]
BAR={
 'two ends':[(f(349267),0,.16,1.75,-5,0),(f(256842),.52,.20,.55,-3,-9)],
 'slid home':[(f(104006),0,.10,1.38,-3,-9),(f(79391),1.42,4.64,5.35,-2.5,0),(f(138320),1.45,1.42,2.0,-4,-9),(f(79391),1.86,1.46,2.2,-1.5,-5)],
 'heavy and iron':[(f(349273),0,.42,1.55,-6,0),(f(386226),.05,0,None,-3,-3),(f(256842),1.02,1.28,1.70,-4,-10)]}
def steps(i,cuts,semi,quiet=True):
    """a real walk, cut into its own steps but keeping its own rhythm: [(seconds from the first, sound)]"""
    x=K.filt(K.raw(i),50); x=K.hush(x) if quiet else x; o=[]; r=2**(-semi/12)
    for a,b in zip(cuts,cuts[1:]):
        g=x[int((a-.05)*SR):int((b-.03)*SR)].copy(); g[:480]*=np.linspace(0,1,480); k=min(3000,len(g)//3); g[-k:]*=np.linspace(1,0,k); o.append(((a-cuts[0])*r,K.pitch(g,semi)))
    return o
def boots(seed=1,every=.78):
    """one leather boot, nine different steps, a board that gives now and then"""
    r=np.random.default_rng(seed); S=[g for _,g in steps(f(405112),(.13,1.12,2.17,3.12,4.36,5.62,6.47,7.32,8.6),-2.5,False)]; c=K.filt(K.raw(f(340224)),200)[int(.70*SR):int(1.08*SR)]; c=K.pitch(K.ends(c,.12),-4); o=[]; t=0; last=-1
    for k in range(11):
        j=int(r.choice([q for q in range(len(S)) if q!=last])); last=j; g=S[j][:int(.7*SR)]*r.uniform(.8,1.1); g=np.r_[g,np.zeros(max(0,len(c)+4000-len(g)))]
        if k%4==2: g[3500:3500+len(c)]+=c/np.abs(c).max()*np.abs(g).max()*.22
        o.append((t,g)); t+=every*r.uniform(.94,1.07)
    return o
PATROL={'boot and boards':lambda:boots(),
 'heel and toe':lambda:steps(f(388504),(.12,.67,1.23,1.78,2.30,2.88,3.42,3.98,4.48,5.02,5.53,6.06),-3.5),
 'dock':lambda:steps(f(275252),(.80,1.40,2.08,2.70,3.28,4.10,4.68,5.28,5.88,6.52,7.3),-1.5)}
def linger(x,lo=40,hi=250,drop=10):
    """ms for the low end to fall 10 dB after the blow. Matt's winners take 270 to 300; what he calls light or fake takes 40 to 110"""
    from scipy.signal import butter,sosfiltfilt
    y=sosfiltfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x); e=10*np.log10((y[:len(y)//480*480].reshape(-1,480)**2).mean(1)+1e-12); i=int(e.argmax()); d=e[i:]-e[i]; return next((k*10 for k in range(len(d)) if d[k:k+6].max()<-drop),9999)
# second try at the bar, after all four of the first were called fake: weight that hangs on
BAR2={
 'short':[(f(403146),0,.15,.75,-4,0),(f(403146),.42,.15,.75,-2.5,-3)],
 'gate thumps':[(f(349269),0,.36,1.0,-5,-7),(f(401041),0,.13,1.1,0,0),(f(401041),.46,3.5,4.4,1.5,-4),(f(349269),.47,.36,.8,-3,-11)],
 'door hit':[(f(336486),0,0,None,-3,0),(f(330395),.50,.03,.75,-3,-2),(f(138320),.53,1.42,1.9,-5,-16)],
 'storm':[(f(349267),0,.47,1.5,-6,-6),(f(161190),0,.03,2.2,-2,0),(f(137083),.52,0,None,-3,-3)]}
