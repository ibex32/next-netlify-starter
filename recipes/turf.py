"""Dried peat turf: matted brown fibre and root threads, shrinkage cracks, a paler crust. The kit's older mud/peat is wet and shows its threads like noodles.   python3 recipes/turf.py     writes materials/mud-turf"""
import os,sys; sys.argv=['x']; exec(open(os.path.dirname(os.path.abspath(__file__))+'/ash.py').read().split('# ash: soft')[0]); r=np.random.default_rng(21)
fib=np.zeros((N,N),np.float32); tone=np.zeros((N,N),np.float32)
for i in range(5200):      # threads, mostly lying flat the way the moss grew, laid on a sheet that joins up
    x,y=r.random(2)*N; a=r.normal(0,.30); L=int(40+150*r.random()**2); w=1+int(r.random()<.14); v=float(.35+.65*r.random()); P=[]
    for k in range(9): P.append((x,y)); x+=math.cos(a)*L/8 if 0 else np.cos(a)*L/8; y+=np.sin(a)*L/8; a+=r.normal(0,.14)
    P=np.array(P); 
    for dx in(-N,0,N):
        for dy in(-N,0,N):
            Q=(P+[dx,dy]).round().astype(np.int32)
            if Q[:,0].max()<0 or Q[:,0].min()>N or Q[:,1].max()<0 or Q[:,1].min()>N: continue
            cv2.polylines(fib,[Q],False,v,w,cv2.LINE_AA)
d,i=cells(240,1,1.6,.10); d2,i2=cells(2600,1,1.5,.04); a,b,f=cloud(5,7),cloud(26,40),cloud(170,220,3); crack=st(.0035,.0,d)*st(.42,.60,a)+.6*st(.0016,.0,d2)*st(.45,.62,cloud(8,8)); crack=np.clip(crack,0,1); h=a*.5+b*.5+f*.30+fib*.16-crack*.55; v=.62+.55*st(.25,.75,a*.4+b*.35+f*.25)+.16*(i-.5); base=np.array([62,46,33],np.float32); c=base*v[...,None]; c=c+fib[...,None]*np.array([26,20,12])*(.4+.9*b[...,None]); crust=st(.52,.72,cloud(10,12))[...,None]*.35; c=c*(1-crust)+crust*np.array([92,78,62]); c=c*(1-.72*crack[...,None]); save('mud-turf',c,h,.95-.05*fib,11,1.,'Dried turf','dry cut peat, brown and fibrous, cracked as it shrank',['peat','fuel','turf','fen'],'mud')
