"""Two spruce boughs from above, stem at the left, tip at the right: needles on every twig, snow lying in pads along them."""
import sys; sys.path[:0]=['/home/claude/trench/guns']; from proplib import *
S=2; W,Hh=1024*S,512*S; out=[]
for v in(0,1):
    rng=np.random.default_rng(31+v); lay_=[np.zeros((Hh,W,3),np.uint8) for _ in range(1)][0]; al=np.zeros((Hh,W),np.uint8); snow=np.zeros((Hh,W),np.float32); wood=np.zeros((Hh,W),np.uint8); tw=[]
    def twig(x,y,a,L,dep):
        n=max(4,int(L/(9*S))); pts=[(x,y)]; 
        for i in range(n): a=(a*.86+rng.normal(0,.05)) if dep==0 else a+rng.normal(0,.05); x+=math.cos(a)*L/n; y+=math.sin(a)*L/n; pts.append((x,y))
        tw.append((pts,dep,L)); 
        if dep<2:
            m=int(L/((17 if dep==0 else 15)*S)); 
            for i in range(1,m):
                t=i/m; q=pts[int(t*n)]; sd=1 if i%2 else -1; l=L*(.33 if dep==0 else .40)*(1-t)**.75*(.75+.5*rng.random())*(min(1,.45+t*2.5) if dep==0 else 1)
                if l>14*S: twig(q[0],q[1],a*.4+sd*rng.uniform(.62,.98) if dep==0 else a+sd*rng.uniform(.5,.9),l,dep+1)
    twig(8*S,Hh/2,rng.normal(0,.03),W*.93,0)
    st=[]
    for pts,dep,L in tw:
        P=np.array(pts); 
        for i in range(len(P)-1):
            d=P[i+1]-P[i]; l=np.hypot(*d); a=math.atan2(d[1],d[0]); k=int(l/(1.25*S))
            for j in range(k): t=rng.random(); q=P[i]+d*t; sd=rng.choice((-1,1)); st.append((q[0],q[1],a+sd*rng.uniform(.35,1.05),rng.uniform(6.5,12.5)*S*(1 if dep else 1.1),rng.random()))
        cv2.polylines(wood,[np.round(P*8).astype(np.int32)],False,255,int((5-1.5*dep)*S*.7),cv2.LINE_AA,3)
    rng.shuffle(st); st=sorted(st,key=lambda s:s[4]>.45)
    for x,y,a,l,r in st:
        c=(20+int(16*r),30+int(30*r),18+int(12*r)) if r<.93 else (72,62,36); p=(int(x*8),int(y*8)); q=(int((x+math.cos(a)*l)*8),int((y+math.sin(a)*l)*8)); cv2.line(lay_,p,q,c,max(1,int(.95*S)),cv2.LINE_AA,3); cv2.line(al,p,q,255,max(1,int(.95*S)),cv2.LINE_AA,3)
    X,Y=np.meshgrid(np.arange(W)/(W/1.5),np.arange(Hh)/(W/1.5)); p3=np.stack([X,Y,np.full_like(X,v*4.)],-1); n1,n2,n3=fb(p3,7,4),fb(p3,24,4),fb(p3,90,3)
    for pts,dep,L in tw:   # snow: a soft ridge along each twig, thicker near the stem
        P=np.array(pts); m=np.zeros((Hh,W),np.uint8); cv2.polylines(m,[np.round(P*8).astype(np.int32)],False,255,int((12.5-3.*dep)*S),cv2.LINE_AA,3); snow=np.maximum(snow,gf(m.astype(np.float32)/255,2.6*S)*(1-.08*dep)) if dep<2 or L>30*S else snow
    A=np.clip(al.astype(np.float32)/255*1.25+wood/255.,0,1); base=(lay_.astype(np.float32)/255)**2.2/np.maximum(al.astype(np.float32)/255,.05)[...,None]; base=np.clip(base,0,.3); base=mixc(base,rgb:=np.array([.050,.036,.024],np.float32),(wood>100)*.8); base*=(.75+.6*n2)[...,None]
    h=snow+(n2-.5)*1.1+(n1-.5)*1.5+(n3-.5)*.5-.10*X/1.5; sm=ss(.46,.66,h)*ss(.12,.3,snow); hh=gf(np.clip(h,.3,1.4)*sm,1.5*S); sh=np.clip(1+(np.gradient(hh,axis=0)*-9-np.gradient(hh,axis=1)*4)*.9,.55,1.18); sc=np.array([.66,.72,.80],np.float32)*(sh*(.86+.2*n3)*(.80+.2*ss(.4,.9,h)))[...,None]
    edge=ss(.60,.42,h)*sm; sc=sc*(1-.35*edge)[...,None]; C=mixc(base,sc,sm); A=np.maximum(A,ss(.35,.55,h)*ss(.10,.24,snow)); C=np.where((A>.02)[...,None],C,0)
    # fill colour outward so edges never go dark or white
    k=A>.5; ii=edt(~k,return_distances=False,return_indices=True); C=np.where(k[...,None],C,C[ii[0],ii[1]]); rs=lambda a:cv2.resize(a.astype(np.float32),(W//S,Hh//S),interpolation=cv2.INTER_AREA); out.append((rs(C),rs(A)))
C=np.concatenate([o[0] for o in out]); A=np.concatenate([o[1] for o in out]); s=np.where(C<=.0031308,C*12.92,1.055*np.clip(C,0,1)**(1/2.4)-.055); Image.fromarray((np.clip(np.dstack([s,A]),0,1)*255+.5).astype(np.uint8)).save(A_+'bough.webp',quality=88,method=6); print('cover',A.mean())
