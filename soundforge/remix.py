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
