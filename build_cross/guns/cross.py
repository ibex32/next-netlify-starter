import sys; sys.path[:0]=['/home/claude/trench/guns']; from kit import *; from proplib import finish,fb; import numpy as np
reset(); OBJ.clear()
def stone(w,h,d,y,bev,part='body',x=0,z=0,cuts=5,taper=1,k=.010):
    """a dressed block: chamfered, then worn and knocked about"""
    o=box(w,h,d,x,y+h/2,z,'stone','body',0); bm=bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        if v.co.y>y+h/2: v.co.x=x+(v.co.x-x)*taper; v.co.z=z+(v.co.z-z)*taper
    bmesh.ops.bevel(bm,geom=[e for e in bm.edges],offset=bev,segments=2,profile=.6,affect='EDGES'); n=max(1,int(max(w,h,d)/.05)); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.09],cuts=cuts,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=bm.faces)
    P=np.array([v.co[:] for v in bm.verts],np.float32); N=np.array([v.normal[:] for v in bm.verts]); q=(fb(P+7,5,4)-.5)*k*1.6+(fb(P,21,3)-.5)*k; ch=np.clip((fb(P+3,6.5,3)-.62)/.12,0,1)*np.array([1. if sum(abs(c)>.35 for c in n)>1 else .25 for n in N])*k*4.0
    for v,a,b in zip(bm.verts,q,ch): v.co+=v.normal*float(a-b)
    bm.to_mesh(o.data); bm.free(); o['ang']=48; return o
stone(1.30,.20,1.30,-.12,.022,k=.012); stone(.98,.20,.98,.08,.020,k=.010); stone(.62,.62,.62,.28,.018,taper=.90,cuts=7,k=.009); stone(.70,.09,.70,.90,.022,k=.007)
stone(.24,1.62,.20,.99,.035,taper=.86,cuts=9,k=.007); stone(.96,.21,.175,2.02,.032,cuts=7,k=.007); stone(.215,.42,.172,2.22,.032,cuts=4,k=.007)
for s in(1,-1): stone(.12,.30,.17,1.975,.03,x=s*.47,cuts=3,k=.006)
stone(.32,.12,.17,2.60,.03,cuts=3,k=.006); box(.17,.075,.012,0,2.36,.092,'plate','body',.002,(0,0,.03))
# the figure, much weathered: only the shape of a man left
loft([(-.0,0,.030,.030,2)],'stone') if 0 else None
def fig(path,r,flat=.8): o=sweep(path,r,'stone','body',9,flat,round_=9); o['ang']=70; return o
fig([(0,2.17,.115),(.005,2.02,.135),(.012,1.86,.122),(.0,1.74,.115)],.052,.8); [fig([(s*.02,2.10,.118),(s*.14,2.135,.115),(s*.27,2.165,.108),(s*.38,2.185,.100)],.021,.9) for s in(1,-1)]; fig([(0,1.75,.118),(.035,1.60,.145),(.018,1.46,.122),(0,1.30,.112)],.034,.9); fig([(-.015,1.75,.112),(.0,1.60,.128),(-.012,1.46,.112),(-.005,1.30,.108)],.032,.9); lathe([(-.055,.004),(-.045,.026),(-.01,.040),(.030,.036),(.052,.012)],'stone',at=(.018,2.225,.132),axis=(.25,1,.35),n=12); fig([(-.055,1.80,.128),(.0,1.775,.142),(.055,1.80,.128)],.026,.8)
finish('cross',['stone','plate'],1024,aodist=.35,rays=48,ground=0.0,margin=.004,cull=60,keep=('stone',))
