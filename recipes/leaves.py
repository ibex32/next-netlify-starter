"""Leaves and needles, laid out as sprays and cut round. Also the fir's bark. Each sheet is four sprays, two by two; every spray grows up from the middle of its bottom edge.
leaf/fir: 0.95 m sprays, from the needle scans in Poly Haven's fir_tree_01. leaf/oak, leaf/oak-brown: 0.5 m twigs, from ambientCG LeafSet016 and LeafSet012. All CC0.
leaf/beard: 1.2 m curtains of hanging moss, drawn here strand by strand; it grows from the whole bottom edge, so point it down.
leaf/willow: 0.7 m wands of narrow willow leaf, drawn here leaf by leaf.
leaf/reed, reedmace, sedge, and -dry for winter: fen plants, drawn here. reed: two lengths of stalk that join end to end (0.9 m), a plume, a snapped one. reedmace: two bunches of strap leaves (2 m), a brown head, a burst one. sedge: four tussocks (1 m).
python3 recipes/leaves.py [reeds] [fir] [oak] [oak-brown] [beard] [willow] [bark]       pictures are fetched into $KIT_DL"""
import os,sys,json,io,math,zipfile,urllib.request,numpy as np,cv2
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; DL=os.environ.get('KIT_DL','/home/claude/dl/models/'); UA={'User-Agent':'RuddlerKit/1.0 (personal project)'}; N=1024
rd=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read()
def haven(n,k,ext):
    f=f'{DL}{n}_{k}.{ext}'
    if not os.path.exists(f): os.makedirs(DL,exist_ok=True); open(f,'wb').write(rd(json.loads(rd('https://api.polyhaven.com/files/'+n))[k]['2k'][ext]['url']))
    return cv2.imread(f,cv2.IMREAD_UNCHANGED)
def ambient(n):
    z=zipfile.ZipFile(io.BytesIO(rd(f'https://ambientcg.com/get?file={n}_2K-JPG.zip'))); g=lambda k,m:cv2.imdecode(np.frombuffer(z.read(f'{n}_2K-JPG_{k}.jpg'),np.uint8),m); return g('Color',1),g('Opacity',0)
def pieces(c,a,least=4000,join=9):
    """cuts a scan into separate pieces: colour, cut-out, and where the stalk is"""
    k,L,S,_=cv2.connectedComponentsWithStats(cv2.dilate((a>60).astype(np.uint8),np.ones((join,join))))
    out=[]
    for i in range(1,k):
        x,y,w,h,n=S[i]
        if n<least: continue
        m=(L[y:y+h,x:x+w]==i); out.append((c[y:y+h,x:x+w,:3].astype(np.float32)/255,(a[y:y+h,x:x+w]/255.*m).astype(np.float32),(x,y)))
    return out
class Sheet:
    def __init__(s): s.c=np.zeros((N,N,3),np.float32); s.a=np.zeros((N,N),np.float32)
    def lay(s,c,a,M,tint=(1,1,1),shadow=.45,soft=5):
        """one piece over what is there, with the shade it throws on the layer below"""
        f=dict(flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT); k=max(1e-3,math.sqrt(abs(np.linalg.det(M[:,:2])))); 
        if k<.7: c=cv2.GaussianBlur(c,(0,0),.42/k); a=cv2.GaussianBlur(a,(0,0),.42/k)
        A=np.clip(cv2.warpAffine(a,M,(N,N),flags=cv2.INTER_LINEAR)*1.25,0,1); C=cv2.warpAffine(c,M,(N,N),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*np.array(tint,np.float32)
        sh=cv2.GaussianBlur(A,(0,0),soft); s.c*=(1-shadow*np.clip(sh,0,1))[...,None]; s.c=s.c*(1-A[...,None])+C*A[...,None]; s.a=np.maximum(s.a,A)
    def stem(s,p,q,w0,w1,col):
        n=12; m=np.zeros((N,N),np.uint8)
        for i in range(n): a=[p[k]+(q[k]-p[k])*i/n for k in(0,1)]; b=[p[k]+(q[k]-p[k])*(i+1)/n for k in(0,1)]; cv2.line(m,[int(v*16) for v in a],[int(v*16) for v in b],255,max(1,round(w0+(w1-w0)*i/n)),cv2.LINE_AA,4)
        A=m.astype(np.float32)/255; s.c=s.c*(1-A[...,None])+np.array(col,np.float32)*A[...,None]; s.a=np.maximum(s.a,A)
def put(base,k,ang,at,flat=1.,flip=1):
    """moves a piece so its stalk sits at a point, turned (0 is straight up) and sized. flat squeezes it, as a leaf seen partly edge on"""
    c,s=math.cos(ang),math.sin(ang); M=np.array([[c,-s],[s,c]])@np.diag([k*flat*flip,k]); t=np.array(at)-M@np.array(base); return np.hstack([M,t[:,None]]).astype(np.float32)
def save(S,name,q=86):
    """fills in behind the edges, so no pale line shows round a leaf"""
    c=np.vstack([np.hstack([S[0].c,S[1].c]),np.hstack([S[2].c,S[3].c])]); a=np.vstack([np.hstack([S[0].a,S[1].a]),np.hstack([S[2].a,S[3].a])]); m=(a>.5).astype(np.float32); mean=(c*m[...,None]).sum((0,1))/m.sum(); F=c*m[...,None]; W=m.copy(); out=F.copy()
    for r in(2,6,18,60): w=cv2.GaussianBlur(m,(0,0),r); f=cv2.GaussianBlur(F,(0,0),r)/np.maximum(w,1e-4)[...,None]; k=np.clip(1-W,0,1)*(w>.002); out+=f*k[...,None]; W=np.clip(W+k,0,1)
    out+=mean*(1-W)[...,None]; im=np.dstack([np.clip(out[...,::-1],0,1),np.clip(a,0,1)]); f=f'{R}materials/leaf-{name}_c.webp'; Image.fromarray((im*255+.5).astype(np.uint8),'RGBA').save(f,quality=q,method=6,exact=True); print(name,'covers',round(float(m.mean()),3),'mean colour',(mean[::-1]*255).round(),os.path.getsize(f)//1000,'KB')
def fir():
    c=haven('fir_tree_01','twig_diff','png'); a=haven('fir_tree_01','twig_alpha','png'); a=(a if a.ndim==2 else a[...,0]).copy(); a=(a/257).astype(np.uint8) if a.dtype==np.uint16 else a; c=(c/257).astype(np.uint8) if c.dtype==np.uint16 else c; a[:,:360]=0; a[1720:]=0; a[1400:,1900:]=0; P=pieces(c,a,3000,3); P.sort(key=lambda p:-p[1].size); print(len(P),'pieces',[p[1].shape for p in P])
    def base(p): h,w=p[1].shape; r=p[1][int(h*.97):]; x=np.arange(w); return (float((r*x).sum()/max(r.sum(),1e-3)),h*.985)
    B=[base(p) for p in P]; S=[]; r=np.random.default_rng(5); PX=N/.95; brown=(.10,.13,.17)
    for q,(L,wide,gap,sk) in enumerate([(.90,.52,.088,0),(.90,.47,.094,.05),(.92,.32,.078,0),(.88,.33,.090,.22)]):
        s=Sheet(); x0,y0=N/2,N-3; bend=(r.random()-.5)*.18; ax=lambda t:(x0+bend*t*t*N,y0-t*L*PX); T=[]
        n=int(L/gap)
        for i in range(n):
            t=.06+.90*i/n; l=wide*(min(1,(t+.10)/.34)**.8)*(1-t)**.62*1.12
            for sd in(-1,1):
                if r.random()<sk or l<.05: continue
                T.append((t+gap*.25*sd,sd,l*(.8+.4*r.random()),sd*(math.radians(58-20*t)+.16*(r.random()-.5))))
        s.stem(ax(0),ax(.5),7,5,brown); s.stem(ax(.5),ax(.93),5,2,brown)
        for t,sd,l,an in T:          # side twigs, the lowest first
            p=ax(t); m=max(1,round(l/.115)); e=(p[0]+math.sin(an)*l*PX,p[1]-math.cos(an)*l*PX); s.stem(p,(p[0]+(e[0]-p[0])*.7,p[1]+(e[1]-p[1])*.7),3.4,1.6,brown)
            for j in range(m):
                u=(j+.05)/m; at=(p[0]+(e[0]-p[0])*u,p[1]+(e[1]-p[1])*u); big=j==m-1; k_=int(r.integers(0,4)) if big or l>.2 else int(r.integers(1,len(P))); h=P[k_][1].shape[0]; ln=min(.30,(l*(1-u))*1.10 if big else l*.55+.05); g=.74+.36*r.random(); s.lay(P[k_][0],P[k_][1],put(B[k_],ln*PX/h,an+(r.random()-.5)*.24,at,.62,1 if r.random()<.5 else -1),(g*.92,g,g*.96),.38,4)
        for t in np.linspace(.12,.80,8): k_=int(r.integers(0,4)); h=P[k_][1].shape[0]; ln=.26 if t<.7 else .20; g=.85+.3*r.random(); s.lay(P[k_][0],P[k_][1],put(B[k_],ln*PX/h,(r.random()-.5)*.35,ax(t),.5,1),(g*.92,g,g*.96),.35,4)
        g=.34*np.array([1.02,.97,.90],np.float32); lum=s.c.mean(2,keepdims=True); s.c=np.clip((lum+(s.c-lum)*.80)*g/.34*.62,0,1); S.append(s)     # dark forest green, not Christmas
    save(S,'fir')
def oak(name,src,tone,sat,seed,n=17):
    c,a=ambient(src); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5))); P=pieces(c,cv2.erode(a,np.ones((3,3))),20000,3); 
    if name=='oak-brown': P=[(np.rot90(p[0],1).copy(),np.rot90(p[1],1).copy(),0) for p in P]; P=[(p[0][::-1].copy(),p[1][::-1].copy(),0) if p[1][:40].sum()<p[1][-40:].sum() else p for p in P]
    B=[]; 
    for p in P: h,w=p[1].shape; q=p[1][int(h*.96):]; B.append((float((q*np.arange(w)).sum()/max(q.sum(),1e-3)),h*.99))
    print(name,len(P),'leaves'); r=np.random.default_rng(seed); PX=N/.5; S=[]; brown=(.13,.17,.21)
    for q in range(4):
        s=Sheet(); x0,y0=N/2,N-3; b=(r.random()-.5)*.25; L=.36+.04*r.random(); ax=lambda t:(x0+b*t*t*N,y0-t*L*PX); s.stem(ax(0),ax(.5),9,7,brown); s.stem(ax(.5),ax(1),7,4,brown); T=[]
        for i_,sd in enumerate((-1,1,-1,1,-1,1)[:5+q%2]): t=(.12,.17,.40,.46,.68,.72)[i_]+.05*r.random(); p=ax(t); an=sd*(1.0-.35*t+.2*r.random()); l=(.165,.165,.13,.13,.08,.08)[i_]*(.85+.3*r.random()); e=(p[0]+math.sin(an)*l*PX,p[1]-math.cos(an)*l*PX); s.stem(p,e,5,3,brown); T.append((e,an))
        T.append((ax(1),b*2)); J=[]
        for e,an in T:               # oak leaves come in bunches at the twig ends
            m=8 if e is T[-1][0] else 6; J+=[(e,an+(-1.75+3.5*(i+.3*r.random())/(m-1)),.082+.045*r.random()) for i in range(m)]
        J+=[(ax(t),(1 if i%2 else -1)*(.8+.6*r.random()),.075+.04*r.random()) for i,t in enumerate(np.linspace(.42,.85,n-13 if n>13 else 3))]; J.sort(key=lambda j:-abs(j[1]))
        for e,an,l in J:
            k_=int(r.integers(len(P))); h=P[k_][1].shape[0]; g=(.66+.55*r.random()); w=(.90+.2*r.random()); at=(e[0]+(r.random()-.5)*16,e[1]+(r.random()-.5)*16); s.lay(P[k_][0],P[k_][1],put(B[k_],l*PX/h,an,at,.55+.45*r.random(),1 if r.random()<.5 else -1),(tone[0]*g,tone[1]*g,tone[2]*g*w),.5,9)
        lum=s.c.mean(2,keepdims=True); s.c=np.clip(lum+(s.c-lum)*sat,0,1); S.append(s)
    save(S,name)
def beard():
    """old man's beard: threads that wander down, cling together in ropes, and fray"""
    r=np.random.default_rng(31); S=[]; PX=N/1.2; way=lambda n,amp:(lambda y:y-y[0])(np.convolve(np.pad(np.interp(np.linspace(0,1,n),np.linspace(0,1,7),np.concatenate([[0],np.cumsum(r.normal(size=6))])),6,mode='edge'),np.hanning(15)[1:-1]/np.hanning(15).sum(),'valid'))*amp*PX
    for q,(ropes,long,thick,loose) in enumerate([(17,.98,1.,70),(14,.84,1.2,60),(12,1.05,.8,90),(19,.70,.85,70)]):
        c=np.zeros((N,N,3),np.float32); a=np.zeros((N,N),np.float32)
        def thread(x,y,l,path,w,g,fine=1.):
            n=max(8,int(l*PX/7)); k=np.convolve(np.cumsum(r.normal(size=n+6)),np.ones(7)/7,'valid'); k=(k-k[0])*fine; t=np.linspace(0,1,n); X=x+path(t)+k; Y=y-t*l*PX; p=np.stack([X,Y],1); x0,x1=int(max(0,X.min()-6)),int(min(N,X.max()+7)); y0,y1=int(max(0,Y.min()-6)),int(min(N,Y.max()+7))
            if x1<=x0 or y1<=y0: return p
            m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.polylines(m,[np.round((p-[x0,y0])*16).astype(np.int32)],False,255,w,cv2.LINE_AA,4); A=(m/255.).astype(np.float32); ys=np.arange(y0,y1)[:,None]; tone=g*(.62+.55*np.clip((N-ys)/N,0,1)); d=c[y0:y1,x0:x1]; d*=(1-A)[...,None]; d+=(np.array([.215,.320,.280],np.float32)*tone[...,None])*A[...,None]; a[y0:y1,x0:x1]=np.maximum(a[y0:y1,x0:x1],A); return p
        for i in range(loose): sw=way(40,.012); thread(N*(.08+.84*r.random()),N-1,long*(.12+.5*r.random()**1.6),lambda t,sw=sw:np.interp(t,np.linspace(0,1,40),sw),1,.5+.5*r.random())      # single threads between the ropes
        for x0 in N*(.08+.84*(r.permutation(ropes)+.9*r.random(ropes))/ropes):
            l=long*(.30+.70*r.random()**.8)*(1-.4*abs(x0/N-.5)); wide=.034*thick*(.45+1.1*r.random()); base=.62+.40*r.random(); sway=way(40,.016); 
            for j in range(int(46*thick*(.6+wide*12))):
                f=.12+.88*r.random()**.8; off=r.normal()*wide*PX*.6; g=base*(.55+.8*r.random()); own=way(40,.0035)
                p=thread(x0+off,N-1,l*f,lambda t,f=f,off=off,own=own:np.interp(t*f,np.linspace(0,1,40),sway)+np.interp(t,np.linspace(0,1,40),own)-off*.92*np.clip(t*f*1.25,0,1)**.8,1 if r.random()<.8 else 2,g)
                for h in range(int(1+3*l*f)):    # frayed ends that part from the rope and hang beside it
                    e=p[int(r.integers(len(p)//5,len(p)))]; dr=r.normal()*.022*PX; thread(e[0],e[1],.05+.16*r.random(),lambda t,dr=dr:dr*t**.6,1,g*(.9+.4*r.random()),.8)
        s=Sheet(); s.c=np.clip(c,0,1); s.a=np.clip(a*1.15,0,1); S.append(s)
    save(S,'beard')
def blade(s,P,W,col,back=.0,rib=1.25,shade=.35,twist=0.,vary=None,ss=3):
    """one narrow leaf, drawn: P its middle line in pixels, W its half width at each point. The two halves catch the light differently, with a pale rib between. twist: how far the light side changes over along it"""
    P=np.asarray(P,float); W=np.asarray(W,float); d=np.gradient(P,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); q=np.stack([-d[:,1],d[:,0]],1); A,B=P+q*W[:,None],P-q*W[:,None]; lo=np.floor(np.minimum(A.min(0),B.min(0))-6).astype(int); hi=np.ceil(np.maximum(A.max(0),B.max(0))+7).astype(int); lo=np.maximum(lo,0); hi=np.minimum(hi,N)
    if (hi-lo).min()<2: return
    w,h=(hi-lo)*ss; f=lambda X:np.round((X-lo)*ss*16).astype(np.int32); tone=np.zeros((h,w),np.float32); m=np.zeros((h,w),np.uint8); n=len(P)
    for i in range(n-1):
        t=i/(n-1); k=1+(.17 if vary is None else vary)*math.sin(twist*t*6.28+1.2); 
        for E,g in((A,k),(B,2-k)): c=f(np.array([P[i],P[i+1],E[i+1],E[i]])); cv2.fillConvexPoly(tone,c,float(g*(.86+.22*t)),cv2.LINE_8,4); cv2.fillConvexPoly(m,c,255,cv2.LINE_8,4); cv2.polylines(m,[c],True,255,1,cv2.LINE_8,4); tone[(m>0)&(tone==0)]=g*(.86+.22*t)
    if rib>1: cv2.polylines(tone,[f(P[:max(2,int(n*.9))])],False,float(rib),max(1,int(ss*.6)),cv2.LINE_8,4); tone[m==0]=0
    sz=(hi[0]-lo[0],hi[1]-lo[1]); a=cv2.resize(m.astype(np.float32)/255,sz,interpolation=cv2.INTER_AREA); g=cv2.resize(tone,sz,interpolation=cv2.INTER_AREA)/np.maximum(a,1e-3); C=np.array(col,np.float32)*g[...,None]; y0,y1,x0,x1=lo[1],hi[1],lo[0],hi[0]; c=s.c[y0:y1,x0:x1]; b=s.a[y0:y1,x0:x1]; sh=cv2.GaussianBlur(a,(0,0),3.5); c*=(1-shade*np.clip(sh,0,1))[...,None]; c[:]=c*(1-a[...,None])+np.clip(C,0,1)*a[...,None]; b[:]=np.maximum(b,a)
def lance(p,an,l,w,r,bend=.35,n=11,belly=.42):
    """the middle line and widths of a lance-shaped leaf: from p, at an angle (0 is straight up), l long, w wide, curving over"""
    t=np.linspace(0,1,n); b=bend*(r.random()-.35)*(1 if an>0 else -1)*1.4; A=an+b*t**1.3; st=l/(n-1); P=np.array(p,float)+np.concatenate([[[0,0]],np.cumsum(np.stack([np.sin(A[1:])*st,-np.cos(A[1:])*st],1),0)]); return P,np.maximum(.4,w/2*np.where(t<belly,(t/belly)**.6,((1-t)/(1-belly))**.85))
def willow():
    r=np.random.default_rng(41); S=[]; PX=N/.70; green=np.array([.215,.385,.320]); pale=np.array([.400,.500,.450]); wood=(.13,.20,.24)
    for q,(sides,gap,thin) in enumerate([(6,.0150,.05),(5,.0165,.10),(7,.0150,.08),(4,.0190,.22)]):
        s=Sheet(); J=[]
        def wand(o,a0,L,w0):
            b=(r.random()-.5)*.5; m=24; T=np.linspace(0,1,m); A=a0*(1-.35*T)+b*T; X=np.array(o,float)+np.concatenate([[[0,0]],np.cumsum(np.stack([np.sin(A[1:]),-np.cos(A[1:])],1)*L*PX/(m-1),0)]); at=lambda t:(np.array([np.interp(t,T,X[:,0]),np.interp(t,T,X[:,1])]),float(np.interp(t,T,A)))
            for i in range(m-1): s.stem(X[i],X[i+1],max(1,w0*(1-.7*i/m)),max(1,w0*(1-.7*(i+1)/m)),wood)
            for i in range(int(L/gap)):
                t=.05+.94*i*gap/L; sd=1 if i%2 else -1
                if r.random()<thin: continue
                p,an=at(t); J.append((p,an+sd*(.72-.40*t+.35*(r.random()-.5)),(.060+.050*r.random())*(1-.35*t)*(.8+.4*min(1,t*4))))
            p,an=at(1.); J.extend((p,an+(r.random()-.5)*.8,.045+.02*r.random()) for _ in range(2)); return at
        at=wand((N/2,N-3),(r.random()-.5)*.16,.60,7)
        for i in range(sides): t=.06+.62*(i+.6*r.random())/sides; p,an=at(t); wand(p,an+(1 if i%2 else -1)*(.62+.25*r.random()),(.40-.30*t)*(.8+.35*r.random()),4)
        r.shuffle(J)
        for p,an,l in J: P,W=lance(p,an,l*PX,(.0105+.0045*r.random())*PX,r,.55); under=r.random()<.24; g=.70+.55*r.random(); blade(s,P,W*(.55+.45*r.random()),(pale if under else green)*g*np.array([.9+.2*r.random(),1,.85+.35*r.random()]),twist=r.random()*.6)
        S.append(s)
    save(S,'willow')
GREEN=dict(leaf=(.235,.420,.345),stem=(.27,.45,.42),dead=(.33,.50,.57)); DRY=dict(leaf=(.375,.545,.635),stem=(.34,.52,.62),dead=(.26,.38,.46))
def reed(name,C,plume,dry):
    """common reed. Its leaves come off alternately, stand up, then fold over in the wind and all blow one way"""
    r=np.random.default_rng(61+dry); S=[]; PX=N/.90; leaf,stem_,dead=[np.array(C[k]) for k in('leaf','stem','dead')]
    def stalk(s,X,w=7.5):
        X=np.array(X,float); blade(s,X,np.full(len(X),w/2),stem_*(.80+.25*r.random()),rib=1.35,shade=.2,vary=.28)
        for t in np.linspace(.12,.88,4): i=int(t*(len(X)-1)); d=X[i+1]-X[i]; d/=np.linalg.norm(d); blade(s,[X[i]-d*3,X[i],X[i]+d*3],[w*.62]*3,stem_*.62,rib=1,shade=0)
    def leaf_(s,p,an,l,tone=1.,limp=0.):
        c=leaf if r.random()>(.55 if dry else .14) else dead; P,W=lance(p,an,l*PX,(.020+.011*r.random())*PX*(.6 if dry else 1),r,0,n=20,belly=.28); t=np.linspace(0,1,20); w=(1 if an>0 else -1); k=(1.0+1.5*r.random()+limp)*(1.25 if dry else 1); A=an+w*k*np.clip(t-.18,0,1)**1.5*(.5+.9*r.random()); A=np.clip(A,-2.75,2.75); st=l*PX/19; P=np.array(p,float)+np.concatenate([[[0,0]],np.cumsum(np.stack([np.sin(A[1:]),-np.cos(A[1:])],1)*st,0)]); blade(s,P,W*(.55+.45*r.random()),c*(.62+.62*r.random())*tone*np.array([.9+.2*r.random(),1,.92+.16*r.random()]),twist=r.random()*1.3,vary=.24)
    for q in range(4):
        s=Sheet(); x=N/2; y=N-1; T=np.linspace(0,1,24); wob=lambda a:np.sin(T*3.14)*a*(r.random()-.5)
        if q<2: J=[(t,(1 if i%2 else -1)*(.42+.35*r.random()),.30+.24*r.random()) for i,t in enumerate(np.linspace(.03,.60,6-q)+.05*r.random(6-q))]; X=np.stack([x+wob(26),y-T*(N-1)],1)
        elif q==2: J=[(.02,-.5,.36),(.13,.42,.33),(.26,-.36,.26)]; b=.20+.12*r.random(); X=np.stack([x+b*np.clip(T-.35,0,1)**2*N*.75,y-T*N*.80],1)
        else: J=[(.05,.6,.40),(.18,-.7,.42),(.34,.5,.36),(.42,-.5,.30)]; k=.52; X=np.concatenate([np.stack([x+np.linspace(0,14,14),y-np.linspace(0,k*N,14)],1),np.stack([x+14+np.linspace(8,.27*N,10),y-k*N+np.linspace(2,.20*N,10)**1.0],1)])
        at=lambda t:X[min(len(X)-1,int(t*(len(X)-1)))]; bk=[j for j in J if r.random()<.5]
        for t,an,l in bk: leaf_(s,at(t),an,l,.8,q==3)
        stalk(s,X)
        for t,an,l in J:
            if (t,an,l) not in bk: leaf_(s,at(t),an,l,1.,q==3)
        if q==2:      # the plume: wisps off a nodding stem, all hanging to the lee
            pc=np.array(plume); B=[]
            for i in range(120): t=.50+.50*(i+r.random())/120; f=1-((t-.50)/.50); B.append((t,(1 if r.random()<.70 else -1),(.055+.125*f**.7*min(1,(1-f)*4+.3))*(.5+.7*r.random())))
            r.shuffle(B)
            for t,sd,l in B:      # each wisp starts up along the stem, then its own weight lays it over
                p=at(t); a=.18+sd*(.10+.30*r.random()); g=.55+.75*r.random(); n=max(5,int(l*PX/7)); P=[np.array(p,float)]; turn=(.045+.075*r.random())*(1 if r.random()<.8 else -.6)
                for i in range(n): a+=turn+r.normal()*.03; P.append(P[-1]+np.array([math.sin(a),-math.cos(a)])*7)
                P=np.array(P); blade(s,P,np.linspace(1.1,.5,len(P)),pc*g*.85,rib=1,shade=.05)
                for i in range(2,len(P)):
                    for _ in range(2): d=a*(i/n)+.15+r.normal()*.30; ll=8+13*r.random(); q0=P[i]+r.normal(size=2)*1.6; e=q0+np.array([math.sin(d),-math.cos(d)])*ll; blade(s,[q0,(q0+e)/2,e],[.5,1.1+.7*r.random(),.35],pc*g*(.75+.6*r.random()),rib=1,shade=.05)
        S.append(s)
    save(S,name)
def reedmace(name,C,dry):
    """strap leaves that rise straight from the mud, and the brown head like a poker"""
    r=np.random.default_rng(71+dry); S=[]; PX=N/2.; leaf,stem_,dead=[np.array(C[k]) for k in('leaf','stem','dead')]
    for q in range(2):
        s=Sheet(); n=13-2*q; J=sorted([(i,r.random()) for i in range(n)],key=lambda j:j[1])
        for i,_ in J:
            u=(i+.5)/n*2-1; l=(1.15+.78*r.random())*(1-.12*abs(u)); an=u*.17+r.normal()*.03; m=26; T=np.linspace(0,1,m); A=an+u*.35*T**2+r.normal()*.10*T; kn=r.random()<(.45 if dry else .16)
            if kn: k=.45+.4*r.random(); A=np.where(T>k,A+np.sign(u+.01)*(1.6+.9*r.random()),A)      # snapped over
            P=np.array([N/2+u*.10*PX,N-1.])+np.concatenate([[[0,0]],np.cumsum(np.stack([np.sin(A[1:]),-np.cos(A[1:])],1)*l*PX/(m-1),0)]); W=(.0085+.0035*r.random())*PX*np.where(T<.7,1,((1-T)/.3)**.7)*(.8+.2*np.sin(T*9+i)); c=leaf if r.random()>(.4 if dry else .12) else dead; blade(s,P,np.maximum(W,.5),c*(.60+.62*r.random())*np.array([.92+.16*r.random(),1,.92+.2*r.random()]),twist=.4+r.random(),vary=.26)
        S.append(s)
    PX=N/.8
    for q in range(2):
        s=Sheet(); T=np.linspace(0,1,20); b=(r.random()-.5)*50; x=lambda t:N/2+b*t*t; top=.50 if q==0 else .46; Y=lambda h:N-1-h*PX; X=np.stack([x(T*top/.75),[Y(h) for h in T*top]],1); blade(s,X,np.full(20,4.6),stem_*.85,rib=1.3,shade=0,vary=.3); L=.165; Z=np.linspace(0,1,22); H=np.stack([x((top+Z*L)/.75),[Y(top+z*L) for z in Z]],1); W=.0135*PX*np.minimum(1,np.minimum(Z,1-Z)*9+.45)**.6; brown=np.array([.085,.135,.215])*(1.25 if dry else 1)
        blade(s,H,W,brown,rib=1.12,shade=0,vary=.36)
        for _ in range(1500): z=r.random(); o=r.normal()*.5; k=int(z*21); p=H[k]+np.array([o*W[k]*.95,0]); blade(s,[p,p+[r.normal(),-5-4*r.random()]],[.9,.5],brown*(.75+.75*r.random())*(1-.35*max(0,o)),rib=1,shade=0) if abs(o)<1 else None
        e=np.stack([x((top+L+Z*.10)/.75),[Y(top+L+z*.10) for z in Z]],1); blade(s,e,np.linspace(4.,1.,22),stem_*(.9 if not dry else .8),rib=1,shade=0)
        if q==1:      # gone to seed: the fluff bursts out of one side
            fl=np.array([.50,.60,.66])
            for _ in range(2600): z=.10+.75*r.random(); k=int(z*21); p=H[k]+np.array([r.normal()*W[k]*.7+W[k]*.45,r.normal()*6]); a=r.normal()*.8+.9; l=8+26*r.random()**2; blade(s,[p,p+np.array([math.sin(a),-math.cos(a)*.6+.3])*l],[1.1,.5],fl*(.55+.6*r.random()),rib=1,shade=.03)
        S.append(s)
    save(S,name)
def sedge(name,C,dry):
    """a tussock: fine blades that fountain out and lie over"""
    r=np.random.default_rng(83+dry); S=[]; PX=N/1.; leaf,stem_,dead=[np.array(C[k]) for k in('leaf','stem','dead')]
    for q,(n,spread,tall) in enumerate([(74,.95,.86),(60,.75,.94),(82,1.25,.74),(50,.60,.97)]):
        s=Sheet(); J=[(r.normal()*.52,r.random()) for _ in range(n)]
        for i,(u,z) in enumerate(J):
            u=max(-1.1,min(1.1,u)); old=i<n*(.65 if dry else .35); l=tall*(.55+.5*r.random())*(1-.15*abs(u)); m=20; T=np.linspace(0,1,m); A=u*spread*.55+np.sign(u+r.normal()*.1)*(.55+1.5*r.random())*T**2.1*(1.25 if old else .8); P=np.array([N/2+u*.05*PX+r.normal()*9,N-1.])+np.concatenate([[[0,0]],np.cumsum(np.stack([np.sin(A[1:]),-np.cos(A[1:])],1)*l*PX/(m-1),0)]); W=np.maximum(.6,(.0028+.0020*r.random())*PX*np.where(T<.5,1,((1-T)/.5)**.7)); c=dead if old else leaf; blade(s,P,W,c*(.50+.70*r.random())*np.array([.9+.2*r.random(),1,.92+.2*r.random()]),twist=r.random(),vary=.2,shade=.22)
            if q in(1,3) and not old and r.random()<.28:
                for k in(12,14,16): p=P[k]; e=p+np.array([r.normal()*5+6,8.]); blade(s,[p,(p+e)/2+[2,0],e],[1.5,4.2,1.],np.array([.10,.16,.22])*(.8+.6*r.random()),rib=1,shade=.1)
        S.append(s)
    save(S,name)
def reeds():
    for d,x in((GREEN,''),(DRY,'-dry')): k=int(bool(x)); reed('reed'+x,d,(.40,.50,.57) if k else (.21,.245,.315),k); reedmace('reedmace'+x,d,k); sedge('sedge'+x,d,k)
def greens():
    """kitchen garden leaves in winter: a broad cabbage leaf, a frilled kale leaf, a fan of leeks, an old leaf gone yellow. The leaves are one photograph (LeafSet005) poured into the outline of each; the leeks are drawn"""
    c5,a5=ambient('LeafSet005'); a5=a5 if a5.ndim==2 else a5[...,0]; C,A,_=[p for p in pieces(c5,a5,3000,9) if p[1].shape[1]<500][0]; C,A=C[40:-62],A[40:-62]; h,w=A.shape; S=[]; yy,xx=np.mgrid[0:N,0:N].astype(np.float32); r=np.random.default_rng(97)
    x=np.arange(w); on=A>.6; lo=np.array([np.argmax(m) if m.any() else w/2 for m in on]); hi=np.array([w-1-np.argmax(m[::-1]) if m.any() else w/2 for m in on]); f=lambda v:cv2.GaussianBlur(v.astype(np.float32)[None],(0,0),9)[0]; mid=np.interp(np.arange(h),[0,h-1],[(lo[2]+hi[2])/2,(lo[-3]+hi[-3])/2]); L_,R_=f(lo)+7,f(hi)-7
    def rough(sd,k,oct_=2):
        o=np.zeros((N,N),np.float32); g=np.random.default_rng(sd)
        for i in range(oct_): n=int(k*2**i); o+=cv2.resize(g.normal(size=(n,n)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)/2**i
        return o
    def leaf(wide,long,shape,frill,tone,sat,sd,spoil=0.):
        """shape: half widths from stalk to tip. frill: how far the edge runs in and out"""
        s=Sheet(); g=np.random.default_rng(sd); v=(N-1-yy)/(long*N); v0=v[:,:1]; x0=N/2+(g.random()-.5)*60*np.clip(v0,0,1)**2; dx=(xx-x0)/(N/2); sg=dx>0; W=np.interp(v0[:,0],np.linspace(0,1,len(shape)),shape,right=0)[:,None]*wide*np.sqrt(np.clip((1-v0)/.10,0,1)); ed=np.zeros((N,2),np.float32)
        for k in range(2):
            t=v0[:,0]*long; q=np.zeros(N)
            for fr,am in((7,.5),(13,.55),(23,.45),(41,.22)): q+=am*np.sin(6.283*fr*t*(1+.3*np.sin(t*5+g.random()*6))+g.random()*6)
            ed[:,k]=q
        E=W*(1+frill*np.where(sg,ed[:,1:],ed[:,:1])); u=np.abs(dx)/np.maximum(E,1e-4); vv=np.clip(v+.012*rough(sd+1,9)*np.clip(u,0,1),0,1); y=((1-vv)*(h-1)).astype(np.float32); yi=y.astype(int); uu=np.clip(u,0,1); m=mid[yi]; X=np.where(sg,m+uu*(R_[yi]-m),m-uu*(m-L_[yi])).astype(np.float32)
        c=cv2.remap(C,X,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); lum=c.mean(2,keepdims=True); lum=lum/np.maximum(cv2.GaussianBlur(lum,(0,0),70)[...,None],.05); puck=rough(sd+2,24)[...,None]; tone=np.array(tone,np.float32); c=tone*np.clip(lum,.3,2.)**1.25*(1+.07*puck)*(1+.10*rough(sd+5,4)[...,None])
        rib=np.exp(-(dx/(.030*(1.15-v.clip(0,1))))**2)[...,None]; c=c*(1-rib*.75)+np.array([.36,.50,.44],np.float32)*rib*.75; edge=np.clip((uu-.86)/.14,0,1)[...,None]; c*=1+.22*edge; s.a=(np.clip((1-u)*E*N/2/1.6,0,1)*(v<1)*(v>=0)).astype(np.float32)
        if spoil: k=np.clip(rough(sd+3,5)[...,None]*.55+uu[...,None]**2*1.1-.55,0,1)*spoil; c=c*(1-k)+np.array([.09,.17,.26],np.float32)*k*(1+.2*puck)
        hole=rough(sd+9,30); s.a*=np.clip((hole+(2.15 if spoil else 2.75))*6,0,1); st=(np.abs(dx)<.030)&(v<.12); s.a=np.maximum(s.a,st.astype(np.float32)); s.c=np.clip(c,0,1).astype(np.float32); S.append(s)
    leaf(.92,.96,(.04,.10,.34,.66,.88,.97,1.,.98,.90,.76,.58),.035,(.165,.270,.215),1,11); leaf(.62,.98,(.05,.07,.30,.62,.82,.92,1.,.97,.88,.70,.45),.13,(.110,.195,.148),1,23)
    s=Sheet(); PX=N/.6; blue=np.array([.25,.37,.31]); T=np.linspace(0,1,24)
    for i in range(9):
        sd=1 if i%2 else -1; lv=(8-i)//2/4; l=(.36+.19*(1-lv)+.05*r.random()); an=sd*(.10+.62*lv)+r.normal()*.03; A=an+sd*(.25+.9*r.random())*np.clip(T-.35,0,1)**1.6*2.; X=np.array([N/2+sd*lv*8,N-1.-lv*.16*PX*.7])+np.concatenate([[[0,0]],np.cumsum(np.stack([np.sin(A[1:]),-np.cos(A[1:])],1)*l*PX/23,0)]); W=(.0135+.004*r.random())*PX*np.where(T<.6,1,((1-T)/.4)**.6).clip(.05); blade(s,X,W,blue*(.62+.5*r.random()),twist=.3+r.random(),vary=.22,rib=1.2)
    L=np.array([[N/2,N-1.],[N/2,N-1-.09*PX],[N/2,N-1-.19*PX]]); blade(s,L,[.017*PX,.0155*PX,.018*PX],np.array([.52,.66,.62])*.8,rib=1,vary=.25); S.append(s)
    leaf(.80,.88,(.04,.10,.30,.60,.84,.95,1.,.96,.86,.7,.5),.06,(.150,.300,.350),1,41,1.); save(S,'greens')
def sward():
    """short bitten grass, seen from a standing height: a few broad blades to a tuft, or it blurs to a blob. Two tufts still green, two dead. Half have been cropped square by geese and goats"""
    r=np.random.default_rng(131); S=[]; live=np.array([.115,.225,.185]); dead=np.array([.215,.325,.385])
    for q,(n,spread,old) in enumerate([(24,.62,.22),(19,.95,.35),(23,.75,.85),(16,1.1,.95)]):
        s=Sheet()
        for i in range(n):
            x=(r.random()-.5)*.66; gone=r.random()<old; l=N*(.38+.52*r.random())*(1-.55*abs(x)); m=14; T=np.linspace(0,1,m); u=x*1.7*spread+r.normal()*.22; A=u+np.sign(u)*(.25+.9*r.random())*T**1.7*(1. if gone else .6); P=np.array([N*(.5+x*.62),N-1.])+np.concatenate([[[0,0]],np.cumsum(np.stack([np.sin(A[1:]),-np.cos(A[1:])],1)*l/(m-1),0)]); bit=r.random()<.45; W=N*(.0125+.0075*r.random())*np.where(T<.45,1,((1-T)/.55)**(.35 if bit else .8)); W=np.maximum(W,3. if bit else 1.5); c=dead if gone else live
            blade(s,P,W,c*(.55+.65*r.random())*np.array([.9+.2*r.random(),1,.92+.16*r.random()]),twist=r.random(),vary=.18,shade=.18,rib=1.12)
        S.append(s)
    save(S,'sward'); f=f'{R}materials/leaf-sward_c.webp'; i=cv2.imread(f,-1); cv2.imwrite(f,cv2.resize(i,(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,90])
def bark():
    for k,o,q in(('bark_diff','c',84),('bark_nor_gl','n',88),('bark_arm','orm',80)): i=cv2.resize(haven('fir_tree_01',k,'jpg'),(N,N),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{R}materials/bark-fir_{o}.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
if __name__=='__main__':
    w=sys.argv[1:] or['fir','oak','oak-brown','beard','willow','reeds','bark']
    if 'fir' in w: fir()
    if 'oak' in w: oak('oak','LeafSet016',(.55,.63,.64),.66,11)
    if 'oak-brown' in w: oak('oak-brown','LeafSet012',(.55,.60,.68),.85,23)
    if 'beard' in w: beard()
    if 'willow' in w: willow()
    if 'reeds' in w: reeds()
    if 'bark' in w: bark()
    if 'greens' in w: greens()
    if 'sward' in w: sward()
