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
