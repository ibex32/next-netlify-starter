"""A door on its own, so it can swing. Hinge at the origin, the leaf runs along +x, the room is on the +y side (three.js: -z)."""
from forge.structure import *; from forge.assets.house import iron,ring
u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q)
def life(r): return dict(H=1.86,W=.925,wood=['timber/weathered','timber/brown','timber/worn'][int(r.random()*3)],style=['ledged','braced','plain'][int(r.random()*3)])
def build(s,H=1.86,W=.925,wood='timber/weathered',style='ledged'):
    s.fine=True; q=s.p.random(6); n=4 if s.full else 1; w=W/n; y=-.025
    for i in range(n): s.beam((w*(i+.5),y,.012+s.j(.006)*s.full),(w*(i+.5),y,H-.012-abs(s.j(.008))*s.full),w-.005*s.full,.034,wood,up=(0,1,0),damp=.35)
    if s.t=='hit': return
    L=[.30,H*.52,H-.28] if style!='plain' else [.32,H-.30]
    for z in L: s.beam((.05,y+.030,z),(W-.05,y+.030,z+s.j(.006)),.13,.028,wood,up=(0,1,0))      # the ledges, on the room side
    if style=='braced': [s.beam((W-.10,y+.030,a+.07),(.10,y+.030,b-.07),.10,.026,wood,up=(0,1,0)) for a,b in zip(L,L[1:])]
    for z in(L[0]+.0,L[-1]): iron(s,V3((.005,y-.021,z)),V3((W*.78,y-.021,z)),V3((0,-1,0)),.050,.008)
    if s.full: z=H*.50+.10*q[0]; ring(s,V3((W-.12,y-.030,z)),V3((0,-1,0)),.048); s.beam((W-.20,y+.052,z+.02),(W+.012,y+.052,z+.02),.032,.014,'iron/forged',up=(0,1,0),segs=1); s.beam((W-.12,y+.046,z-.10),(W-.12,y+.046,z+.10),.030,.012,'iron/forged',up=(0,1,0),segs=1)
