"""Short grass where people, geese and goats have been: a ragged patch of bitten blades a few centimetres high, thick in some places and gone in others, with a flat rosette of dock here and there. Lies over ground/turf and hides that it is a picture. Bends, so nothing to touch"""
from forge.bench import *; from forge.bench.growth import greens
SOFT=True; BL='leaf/sward'      # tufts 0 and 1 on the sheet are green, 2 and 3 dead
def life(r,**k): return dict(W=u(r,1.3,2.5),D=u(r,1.1,2.),tall=u(r,.055,.13),dry=u(r,.35,.95),full=u(r,.4,1),docks=int(r.random()*r.random()*4),lie=u(r,.5,1.3),rank=int(r.random()*3))
def build(s,W=1.8,D=1.4,tall=.08,dry=.65,full=.7,docks=1,lie=.9,rank=1):
    r=s.r; q=s.p.random((8,4)); way=q[0,0]*6.283; k={'master':1.5,'pc':1,'headset':.42,'far':.14}[s.t]; big=1/k**.38 if k<1 else 1
    R=[(V3(((a[0]-.5)*W*.6,(a[1]-.5)*D*.6,0)),.10+.14*a[2]) for a in q[1:1+int(rank)]]      # tufts the goat left: longer, round a dropping or a stone
    for i in range(int(480*W*D*k*(.45+.55*full))):
        a=r.random()*6.283; t=r.random()**.62; e=.80+.42*nz(math.cos(a)*1.5+s.off,math.sin(a)*1.5,1); x,y=math.cos(a)*t*e*W/2,math.sin(a)*t*e*D/2; c=.62+1.15*nz(x*2.2+s.off,y*2.2+4.,2)-.35*t**3
        long=max([0]+[1-(V3((x,y,0))-p).length/w for p,w in R])
        if r.random()>c+long: continue
        L=tall*(.6+.8*r.random())*(1+1.7*long)*(.75+.4*min(1,c))*big; f=way+r.normal()*1.1; ln=lie*(.35+.9*r.random())*(1-.6*long); az=r.random()*6.283; d=(math.cos(f)*ln,math.sin(f)*ln,1); up=(math.cos(az),math.sin(az),0)
        s.spray(BL,(x,y,-.010),d,up,L,int(r.integers(2))+2*(r.random()<dry-.3*long+.5*nz(x*1.7+9,y*1.7+s.off,3)),1.15,sag=.12,fold=0 if not s.pc else .14,n=1,out=(0,0,1),sky=.62+.33*r.random(),rnd=.1+.8*r.random())
    if s.t!='far':
        for i in range(int(docks)): greens(s,((s.p.random()-.5)*W*.7,(s.p.random()-.5)*D*.7,-.02),'dock',.32+.25*s.p.random(),.6)
