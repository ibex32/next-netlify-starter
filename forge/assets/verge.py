"""What grows where nobody treads: along the foot of a wall, a fence, the edge of a yard. A strip along x, its back (-z in the page) to the wall. Taller at the wall, thinning towards the yard. Winter: mostly dead grass, a few docks still green, last year's stalks standing. Bends, so nothing to touch"""
from forge.bench import *; from forge.bench.growth import greens
SOFT=True; GR,DR='leaf/sedge','leaf/sedge-dry'
def life(r,**k): return dict(W=u(r,.5,1.7),D=u(r,.16,.5),tall=u(r,.32,.72),dry=u(r,.45,1),full=u(r,.35,1),docks=int(r.random()*4),stalks=int(r.random()*r.random()*7),lie=u(r,.1,.8))
def build(s,W=1.1,D=.3,tall=.4,dry=.8,full=.7,docks=1,stalks=2,lie=.3):
    r=s.r; q=s.p.random((4,3)); clump=lambda x:max(.15,min(1.25,.75+1.1*nz(x*2.3+s.off,3.,1))); wind=(q[0,0]-.5)*1.2; k={'master':1,'pc':1,'headset':.62,'far':.3}[s.t]; big=1/k**.35
    for i in range(int((40+80*full)*W*k*(1+D))+3):
        x=(r.random()-.5)*W; e=1-min(1,abs(x)/(W/2))**3*.6; y=D*(.5-r.random()**1.5); c=clump(x); back=(y+D/2)/D
        if r.random()>c+.15: continue
        L=tall*c*e*(.55+.45*back)*(.65+.6*r.random())*big; a=r.random()*6.283; ln=lie*(.25+.6*r.random()); d=(wind*.4+(r.random()-.5)*.35,-ln*(1.1-.5*back),1); up=(math.cos(a),math.sin(a),0)
        s.spray(DR if r.random()<dry else GR,(x,y,-.03),d,up,L,int(r.integers(4)),1.05,sag=.15,fold=0 if not s.pc else .16,n=2 if s.pc else 1,out=(0,-.25,.9),sky=.50+.45*(1-back)*r.random(),rnd=.15+.75*r.random())
    if s.t!='far':
        for i in range(int(docks)): greens(s,((s.p.random()-.5)*W*.85,-D*(.05+.4*s.p.random()),-.01),'dock',.8+.6*s.p.random(),.5)
    for i in range(int(stalks)):
        t=s.p.random(6); a=V3(((t[0]-.5)*W*.9,D*(.45-.6*t[1]),-.05)); b=a+V3(((t[2]-.5)*.22,-.10*t[3],tall*(1.0+.8*t[4])))
        if s.t=='far': continue
        s.stick(a,b,.009,.009,'bark/willow',up=(0,1,0),ch=0,segs=2,warp=.012,ends=False,taper=.5)
        if s.pc:
            for j in range(4): p=a.lerp(b,.72+.07*j); s.stick(p,p+V3((r.normal()*.035,r.normal()*.035,.05)),.007,.010,'bark/willow',up=(0,1,0),ch=0,segs=1,ends=False,taper=.4)
