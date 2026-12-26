"""What gets dropped on the way from the stack to the door: a thin scatter of straw, trodden where people walk, thicker where a load was put down. what=straw. Lies on the ground, so it is soft: nothing to touch"""
from forge.bench import *; from forge.bench.growth import straws
SOFT=True
def life(r,**k): return dict(W=u(r,1.4,3.),D=u(r,.9,2.2),thick=u(r,.2,1),clumps=int(r.random()*5),long=u(r,.2,1))
def build(s,W=2.,D=1.5,thick=.5,clumps=2,long=.5):
    q=s.p.random((8,5)); C=[((a[0]-.5)*W*.6,(a[1]-.5)*D*.6,.16+.30*a[2]) for a in q[:1+int(clumps)]]
    lump=lambda x,y:sum(.022*math.exp(-((x-a)**2+(y-b)**2)/(c*c)) for a,b,c in C); z=lambda x,y:lump(x,y)-.052
    def at(k):      # thick in the lumps, then trailing off downwind in a ragged edge
        i=int(k[0]*97)%len(C) if k[4]<.62 else -1; a=k[1]*6.283; r=k[2]**.7
        if i>=0: c=C[i]; return c[0]+math.cos(a)*r*c[2]*1.7*(1+long),c[1]+math.sin(a)*r*c[2]*1.5
        return math.cos(a)*r*W/2,math.sin(a)*r*D/2
    if s.full: straws(s,z,W,D,int((520 if s.pc else 110)*W*D*(.25+.75*thick)/2),at)
    else: straws(s,z,W,D,24,at)
    if s.full:
        for i,(x,y,c) in enumerate(C):
            sd=s.r.random()*50; s.sheet('straw/rotten',lambda a,b,x=x,y=y,c=c:(lambda f,r:V3((x+math.cos(f)*r*(1+.35*long),y+math.sin(f)*r,.022*(1-b**2)-.022+.014*nz(math.cos(f)*3*b+sd,math.sin(f)*3*b,2)*(1-b))))(a*6.283,b*c*(1+.45*nz(math.cos(a*6.283)*1.6+sd,math.sin(a*6.283)*1.6,1)+.2*nz(math.cos(a*6.283)*5+sd,math.sin(a*6.283)*5,1))),16 if s.pc else 9,4 if s.pc else 2,1.,None,lambda a,b:.6,rnd=.4,span=(6*c,c))
