"""Leaves and needles, laid out as sprays and cut round. Also the fir's bark. Each sheet is four sprays, two by two; every spray grows up from the middle of its bottom edge.
leaf/fir: 0.95 m sprays, from the needle scans in Poly Haven's fir_tree_01. leaf/oak, leaf/oak-brown: 0.5 m twigs, from ambientCG LeafSet016 and LeafSet012. All CC0.
python3 recipes/leaves.py [fir] [oak] [oak-brown] [bark]       pictures are fetched into $KIT_DL"""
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
def bark():
    for k,o,q in(('bark_diff','c',84),('bark_nor_gl','n',88),('bark_arm','orm',80)): i=cv2.resize(haven('fir_tree_01',k,'jpg'),(N,N),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{R}materials/bark-fir_{o}.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
if __name__=='__main__':
    w=sys.argv[1:] or['fir','oak','oak-brown','bark']
    if 'fir' in w: fir()
    if 'oak' in w: oak('oak','LeafSet016',(.55,.63,.64),.66,11)
    if 'oak-brown' in w: oak('oak-brown','LeafSet012',(.55,.60,.68),.85,23)
    if 'bark' in w: bark()
