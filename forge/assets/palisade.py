"""Four metres of settlement wall: tarred trunks set in the ground, sharpened, with a walk behind. Stands along x, outside faces -y."""
from forge.structure import *
def build(s,L=4.0,H=5.2):
    x=0.; i=0
    while x<L-.05:
        d=.30+.12*s.p.random(); h=H*(.94+.12*s.p.random()); lean=(s.p.random()-.5)*.05; tw=(s.p.random()-.5)*.03; c=-L/2+x+d/2; n=(3 if s.pc else 1); a,b=V3((c,0,-.5)),V3((c+lean,tw,h-.45)); s.beam(a,b,d,d,'timber/weathered',up=(0,1,0),ch=d*.29,warp=.02,segs=n,damp=[1,1,1,1][0]*.6,moss=.18,taper=.92)
        if s.t!='far' : s.beam(b,b+V3((0,0,.50)),d*.92,d*.92,'timber/weathered',up=(0,1,0),ch=d*.26,segs=1,taper=.12,ends=False)
        x+=d*(.985); i+=1
    for z in(1.3,3.1): s.beam((-L/2,.26,z),(L/2,.26,z),.20,.18,segs=3 if s.pc else 1)
    s.beam((-L/2,1.35,3.55),(L/2,1.35,3.55),.18,.20,segs=2)
    k=16 if s.full else 1
    for q in range(k): w=1.15/k if 0 else L/k; s.beam((-L/2+w*(q+.5),.32,3.70),(-L/2+w*(q+.5),1.50,3.70),w-.012,.05,'timber/brown',up=(0,0,1),segs=1,ch=.004,moss=.1)
    for x_ in(-L/2+.6,L/2-.6): s.beam((x_,1.35,-.4),(x_,1.35,4.75),.18,.18,up=(0,1,0),damp=.4); s.beam((x_,1.35,2.6),(x_,.4,3.5),.12,.12,up=(1,0,0)); s.t!='far' and s.beam((x_,2.6,-.2),(x_,1.40,3.0),.17,.17,up=(1,0,0),damp=.5)
    s.beam((-L/2,1.35,4.55),(L/2,1.35,4.55),.09,.11,segs=2)
