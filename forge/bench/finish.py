"""Finish: what has happened to a surface, laid on after the shape is built. Moss, damp and tone are given as each piece is laid (moss=, damp=, rnd=); these are the ones that need to see the whole thing."""
from forge.bench import *
def _soot(s,m,spots,k=.9,dirt=1.1):
    """burnt black round the hatches, muddy below"""
    G=s.g.get(m); 
    if G: G['D']=[min(1,max(0,.28+.5*nz(v[0]*1.1,v[1]*1.1,v[2]*1.4)+sum(k*max(0,1-(V3(v)-V3(c)).length/r) for c,r in spots)+max(0,dirt-v[2])*.35)) for v in G['V']]
soot=mark('finish/soot',_soot)
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
