"""The gate of a settlement: two timber towers, a walk between them, great doors under it. Outside faces -y. The doors are their own part."""
from forge.bench import *; from forge.bench.wall import *; from forge.bench.roof import roof
def build(s,gap=3.7,T=2.5,H=6.4):
    for sd in(-1,1):
        cx=sd*(gap/2+T/2); x0=cx-T/2; h=T/2
        for a in(-h,h):
            for b in(-h,h): s.beam((cx+a,b,-.6),(cx+a*.97,b*.97,H),.34,.34,up=(0,1,0),segs=3,damp=.7)
        for z in(1.6,3.3,4.7,H-.1):
            for a in(-h,h): s.beam((cx-h-.1,a,z),(cx+h+.1,a,z),.20,.24,segs=2); s.beam((cx+a,-h-.1,z),(cx+a,h+.1,z),.20,.24,segs=2)
        for i,(o,dx,out) in enumerate((((x0,-h,0),(1,0,0),(0,-1,0)),((x0+T,h,0),(-1,0,0),(0,1,0)),((x0,h,0),(0,-1,0),(-1,0,0)),((x0+T,-h,0),(0,1,0),(1,0,0)))):
            o,dx,out=V3(o),V3(dx),V3(out); x=0; hole=(T*.32,T*.68,3.75,4.35)
            while x<T-.02:
                w=min(T-x,.19+.11*s.r.random()) if s.full else T/3; c=x+w/2
                for z0,z1 in ([(0,H)] if not(hole[0]<c<hole[1] and s.t!='far') else [(0,hole[2]),(hole[3],H)]): s.beam(o+dx*c+V3((0,0,z0-.05*s.r.random()*s.full))+out*.02,o+dx*(c+s.j(.006)*s.pc)+V3((0,0,z1))+out*.02,w-.008*s.full,.045,'timber/weathered',up=out,ch=.004,segs=1,damp=.6 if z0<.1 else 0,ends=s.full)
                x+=w
            for q in range(1): k=s.p.random(); s.t!='far' and s.beam(o+dx*.15+V3((0,0,1.75))+out*.07,o+dx*(T-.15)+V3((0,0,3.2))+out*.07,.16,.09,up=out,segs=2) if k<.7 else None
        s.wood=getattr(s,'wood','timber/weathered'); s.board='timber/brown'; s.mo=.5; s.cover=getattr(s,'cover','shingle'); s.patch=s.bald=0; roof(s,cx,-h-.35,h+.35,h,H,2.9,.05,over=.38); [gable(s,cx,y,o,h,H,2.9,.05,'lit' if (o<0 and sd<0) else 'dark') if 0 else s.add('timber/brown',[V3((cx-h,y,H-.05)),V3((cx+h,y,H-.05)),V3((cx,y,H+2.75))],[(0,1,2) if o<0 else (2,1,0)],[(0,0),(0,1.2),(1.4,.6)] if o<0 else [(1.4,.6),(0,1.2),(0,0)]) for y,o in((-h,-1),(h,1))]
    L=gap/2+.3
    for y in(-.95,.95): s.beam((-L,y,3.72),(L,y,3.72),.30,.36,segs=3); s.beam((-L,y*1.12,5.0),(L,y*1.12,5.0),.12,.12,segs=2)
    n=16 if s.full else 1
    for i in range(n): w=gap/n; s.beam((-gap/2+w*(i+.5),-1.15,3.94),(-gap/2+w*(i+.5),1.15,3.94),w-.012,.06,'timber/brown',up=(0,0,1),segs=1,ch=.004,moss=.15)
    k=int(gap/.27) if s.full else 3
    for i in range(k): w=gap/k; c=-gap/2+w*(i+.5); s.beam((c,-1.08,3.85),(c,-1.08,5.35+.12*s.r.random()),w-.012,.05,'timber/weathered',up=(0,-1,0),segs=1,ch=.004)
    for sd in(-1,1): s.t!='far' and s.beam((sd*gap/2,-.95,2.3),(sd*(gap/2-.95),-.95,3.55),.20,.20,up=(0,1,0),segs=2)
