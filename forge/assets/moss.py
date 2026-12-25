"""Hanging moss: grey-green beards that trail from a bough. Soft, so you walk through it.
wide: metres along the bough. drop: how high it hangs from. It hangs from exactly y = drop and its tips come down towards the ground, so to hang one under a bough, place it at the bough's height less drop.
curtain(...) is for other recipes that want moss on something"""
from forge.bench import *; from forge.bench.growth import curtain
SOFT=True
def build(s,wide=2.,drop=1.7,full=.85):
    sd=int(s.p.integers(1,9999)); r=np.random.default_rng(sd); n=8; P=[(V3((wide*(i/n-.5),.05*math.sin(i*1.9+sd),drop)),.0) for i in range(n+1)]
    for k in range({'far':1}.get(s.t,2)): curtain(s,[(p+V3((0,.07*(k-.5),0)),th) for p,th in P],r,full,0.,drop/1.25)
