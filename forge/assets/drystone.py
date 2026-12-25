"""A dry-stone field wall, laid stone by stone: two faces leaning together, a dark core, through-stones, and cope stones on edge along the top. Runs along x, both faces show.
what = run (joins the next at both ends), fall (the +x end has tumbled), gap (fallen in the middle), stub (both ends down), spill (loose stones only). lay() is for other recipes: any wall, any top, any holes."""
from forge.bench import *; from forge.bench.stone import *
ROUND=50; ST=('stone/hewn','stone/face','stone/face-dark'); SZ={'stone/hewn':1.6,'stone/face':1.5,'stone/face-dark':1.5,'stone/slates':2.5}
u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q); pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; nz=lambda *p:noise.noise(V3(p))
def life(r,what=None): return dict(what=what or pick(r,['run','run','fall','gap','stub']),L=u(r,2.2,3.2),H=u(r,.75,1.15),coarse=u(r,.8,1.35),moss=u(r,.05,.9),sag=u(r,0,.14))
pick_=lambda q:ST[int(q*3)%3]
def build(s,what='run',L=2.6,H=.95,coarse=1.,moss=.4,sag=.05,cope=1):
    s.mo=moss; o=s.off; wav=lambda x:H-sag*math.sin(math.pi*x/L)**2+.03*nz(x*1.6+o,2,2); ease=lambda t:max(0.,min(1.,t))
    ragged=lambda x:.10*nz(x*5+o,7,1)
    if what=='spill': return loose(s,16,0,0,1.1,.7,.36)
    T={'run':wav,'fall':lambda x:wav(x)*(1 if x<L-1.25 else max(.06,1-ease((x-L+1.25)/1.2)**.8+ragged(x)*.9)),'gap':lambda x:wav(x)*(1 if abs(x-L/2)>.85 else max(.16,.20+.80*ease((abs(x-L/2)-.12)/.73)+ragged(x))),'stub':lambda x:wav(x)*max(.05,min(ease((x+.05)/.75),ease((L+.05-x)/.95))**.8+ragged(x)*.8*(min(x,L-x)<.8))}[what]
    with s.at((-L/2,0,0)): lay(s,L,T,coarse=coarse,moss=moss,cope=bool(cope))
    if s.t!='far' or 0:
        if what in('fall','stub'): loose(s,17,L/2-.15,.0,.75,.72)
        if what=='stub': loose(s,10,-L/2+.1,0,.6,.6)
        if what=='gap': loose(s,11,0,.55,.8,.42); loose(s,9,.1,-.55,.75,.4)
