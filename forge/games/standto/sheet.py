"""the shared surface sheet: 20 surfaces of 1024, ten down and two across (a WebP cannot be taller than 16,383). Colour and bumps. Run it in this folder, with where to put the pictures: python3 sheet.py <folder>"""
import cv2,numpy as np,json
from PIL import Image,ImageDraw,ImageFont
import os,sys; M=os.path.abspath('../../../materials')+'/'; S='/home/claude/dl/surf/'; N=1024; K=N/512; rs=lambda a:cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA)
L=json.load(open('layers.json')); rg=np.random.default_rng(4)
def fbm(a,b,p=.55,sd=0):
    r=np.random.default_rng(sd); o=np.zeros((N,N),np.float32); w=1
    for k in range(a,b+1): n=2**k; g=np.pad(r.random((n,n),np.float32),2,mode='wrap'); q=cv2.resize(g,None,fx=N/n,fy=N/n,interpolation=cv2.INTER_CUBIC); m=int(2*N/n); o+=w*q[m:m+N,m:m+N]; w*=p
    return (o-o.min())/(o.max()-o.min())
def pic(f,mean,sat=1.,con=1.):
    a=rs(cv2.imread(f)[:,:,:3]).astype(np.float32); g=a.mean(2,keepdims=True); a=g+(a-g)*sat; m=a.mean((0,1)); return np.clip((a-m)*con+m/m.mean()*mean,0,255) if mean else a
def nor(f,flip=False): return rs(cv2.imread(f)[:,:,:3])
flat=np.full((N,N,3),(255,128,128),np.uint8)
def bump(h,k): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.stack([np.ones_like(h),gy,-gx],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return ((n*.5+.5)*255).astype(np.uint8)
C={};B={}
C['stone']=pic(S+'castle_wall_slates_d.jpg',118,.42,1.05); B['stone']=nor(S+'castle_wall_slates_n.jpg')
C['hewn']=pic(M+'stone-hewn_c.webp',142,.8,1.2); B['hewn']=nor(M+'stone-hewn_n.webp')
C['lime']=pic(M+'plaster-limewash_c.webp',196,.45,1.25); st=np.clip((fbm(2,7,.6,2)-.52)*3,0,1)[...,None]; C['lime']=C['lime']*(1-.22*st)+np.array([120,135,142])*.22*st; B['lime']=nor(M+'plaster-limewash_n.webp')
C['slate']=pic(M+'roof-slate_c.webp',88,.8,1.25); B['slate']=nor(M+'roof-slate_n.webp')
C['wood']=pic(M+'timber-weathered_c.webp',112,.62,1.25); B['wood']=nor(M+'timber-weathered_n.webp')
C['char']=pic(M+'timber-charred_c.webp',36,1,.8); B['char']=nor(M+'timber-charred_n.webp')
sc=fbm(3,8,.7,5); w=np.clip((fbm(2,6,.6,6)-.62)*4,0,1); g=np.full((N,N,3),150,np.float32)*(.86+.28*sc)[...,None]; g=g*(1-w[...,None]*.35)+np.array([60,74,92])*w[...,None]*.35; C['paint']=pic(M+'iron-olive_c.webp',150,.30,1.25); B['paint']=nor(M+'iron-olive_n.webp')
a=pic(M+'iron-forged_c.webp',0); r1=fbm(3,8,.72,8)[...,None]; C['rust']=pic(M+'iron-rust_c.webp',72,1.0,1.1); B['rust']=nor(M+'iron-rust_n.webp')
C['canvas']=pic(M+'cloth-tilt_c.webp',104,1.,1.); B['canvas']=nor(M+'cloth-tilt_n.webp')
C['silk']=pic(M+'cloth-sail_c.webp',178,.35,.5); B['silk']=bump(fbm(2,5,.5,11),5)
C['straw']=pic(M+'roof-thatch_c.webp',122,1.25,1.2); B['straw']=nor(M+'roof-thatch_n.webp')
C['earth']=pic(M+'mud-churned_c.webp',84,.7,1.1); B['earth']=nor(M+'mud-churned_n.webp')
C['bark']=pic(M+'bark-fir_c.webp',72,.8,1.3); B['bark']=nor(M+'bark-fir_n.webp')
sp=rg.random((N,N)).astype(np.float32); sp=cv2.GaussianBlur(sp,(0,0),1.0); sp=(sp-sp.mean())/sp.std(); q=fbm(2,7,.6,12); C['granite']=(np.array([146,146,144])*(1+.10*sp+.28*(q-.5))[...,None]); B['granite']=bump(sp*.05+q,3)
C['wool']=pic(M+'cloth-wool_c.webp',96,1.,.8); B['wool']=nor(M+'cloth-wool_n.webp')
C['oak']=pic(M+'timber-oak_c.webp',112,.6,1.15); B['oak']=nor(M+'timber-oak_n.webp')
a=rs(cv2.imread(M+'cloth-wool_c.webp')[:,:,:3]).astype(np.float32).mean(2); a=a/cv2.GaussianBlur(a,(0,0),40*K); f=fbm(2,6,.6,31); C['coat']=(np.clip((a-1)*1.5+1,.4,1.7)*(.86+.28*f)*142)[...,None]*np.ones(3); B['coat']=nor(M+'cloth-wool_n.webp')
# a splinter pattern of our own: hard-edged shards of brown and green over tan, with fine rain
n5=N; N=512; sp_=np.zeros((N,N,3),np.uint8); sp_[:]=(104,136,150); r2=np.random.default_rng(8)
for col,n_,sz in(((58,84,72),30,86),((44,60,88),24,72)):
    for _ in range(n_):
        c0=r2.integers(0,N,2); k_=r2.integers(4,7); an=np.sort(r2.random(k_)*6.283); pt=np.stack([np.cos(an)*r2.uniform(.35,1.,k_)*sz,np.sin(an)*r2.uniform(.25,.8,k_)*sz],1)
        for ox in(-N,0,N):
            for oy in(-N,0,N): cv2.fillPoly(sp_,[(pt+c0+[ox,oy]).astype(np.int32)],col)
for _ in range(420): x_,y_=r2.integers(0,N,2); cv2.line(sp_,(int(x_),int(y_)),(int(x_)+3,int(y_)+int(r2.integers(10,30))),(52,74,64),1)
N=n5; sp_=cv2.resize(sp_,(N,N),interpolation=cv2.INTER_CUBIC); w_=(np.clip((a-1)*.8+1,.6,1.4)*(.86+.28*f))[...,None]; C['splinter']=sp_.astype(np.float32)*w_; B['splinter']=nor(M+'cloth-sail_n.webp')
C['burlap']=pic(M+'cloth-hessian_c.webp',128,.8,1.25); B['burlap']=nor(M+'cloth-hessian_n.webp')
# painted signs, 2 across and 4 down
im=Image.new('RGB',(N,N),(70,74,52)); 
class Pen:
    """draws in the old 512 numbers at whatever size the sheet is"""
    def __init__(s,d): s.d=d
    def f(s,c): return [tuple(v*K for v in p) for p in c] if hasattr(c[0],'__len__') else [v*K for v in c]
    def rectangle(s,c,fill=None,outline=None,width=1): s.d.rectangle(s.f(c),fill=fill,outline=outline,width=int(width*K))
    def line(s,c,fill=None,width=1): s.d.line(s.f(c),fill=fill,width=int(width*K))
    def polygon(s,c,fill=None): s.d.polygon(s.f(c),fill=fill)
    def text(s,c,t,font=None,fill=None,anchor=None): s.d.text(tuple(s.f(c)),t,font=font,fill=fill,anchor=anchor)
    def textlength(s,t,font=None): return s.d.textlength(t,font=font)/K
d=Pen(ImageDraw.Draw(im)); import glob
F=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)]; f_=lambda n:next((f for f in F if n in f),F[0]); bold=f_('DejaVuSansCondensed-Bold') if any('DejaVuSansCondensed-Bold' in f for f in F) else f_('Bold')
def T(x,y,s,h,col,w=None,j=0):
    k=h
    while w and d.textlength(s,font=ImageFont.truetype(bold,int(k*K)))>w: k-=1
    fo=ImageFont.truetype(bold,int(k*K)); W=d.textlength(s,font=fo); X=x-W/2
    for c in s: d.text((X,y+(rg.random()-.5)*j),c,font=fo,fill=col,anchor='lm'); X+=d.textlength(c,font=fo)
def cell(i,j,c): d.rectangle((i*256,j*128,i*256+255,j*128+127),fill=c); return i*256+128,j*128+64
for i,(n,k) in enumerate((('BASTOGNE','9 km'),('HOUFFALIZE','13 km'))): x,y=cell(i,0,(24,44,98)); d.rectangle((i*256+7,7,i*256+248,120),outline=(222,222,212),width=5); T(x,46,n,46,(226,226,216),220); T(x,92,k,34,(226,226,216))
x,y=cell(0,1,(196,190,170)); T(x,y-28,'MINES SWEPT',34,(24,22,20),226,5); T(x,y+22,'TO HEDGES',34,(24,22,20),200,5)
x,y=cell(1,1,(58,62,40)); T(x-20,y-24,'BN  C P',44,(214,210,190),190,5); d.line((302,218,452,218),fill=(214,210,190),width=8); d.polygon(((448,202),(480,218),(448,234)),fill=(214,210,190))
x,y=cell(0,2,(206,198,172)); T(x,y-22,'ACHTUNG',42,(26,20,18),226,4); T(x,y+26,'MINEN',42,(130,26,18),200,4)
x,y=cell(1,2,(150,148,142)); d.rectangle((256,256,511,300),fill=(150,40,32)); T(x,278,'N 15',34,(220,216,204)); T(x,y+22,'BASTOGNE 9',36,(40,38,36),230)
x,y=cell(0,3,(73,76,50)); import math; d.polygon([(x+math.sin(a*math.pi/5)*(52 if a%2==0 else 20),y-math.cos(a*math.pi/5)*(52 if a%2==0 else 20)) for a in range(10)],fill=(204,202,186))
x,y=cell(1,3,(92,94,88)); [d.rectangle(q,fill=(210,208,196)) for q in((x-15,y-50,x+15,y+50),(x-50,y-15,x+50,y+15))]; [d.rectangle(q,fill=(24,24,24)) for q in((x-8,y-50,x+8,y+50),(x-50,y-8,x+50,y+8))]
s=np.array(im)[:,:,::-1].astype(np.float32); we=fbm(3,8,.75,15); ch=np.clip((we-.66)*9,0,1)[...,None]; s=s*(.8+.32*fbm(2,6,.6,16))[...,None]; s=s*(1-ch*.8)+np.array([44,60,84])*ch*.8; C['signs']=s; B['signs']=bump(we,2)
two=lambda q:np.hstack([np.vstack(q[:10]),np.vstack(q[10:]+[np.zeros_like(q[0])]*(20-len(q)))]); A=os.path.abspath(sys.argv[1])+'/'
assert len(L)==20,'ten down and two across: the game counts on it'
cv2.imwrite(A+'kit_c.webp',two([np.clip(C[k],0,255).astype(np.uint8) for k in L]),[cv2.IMWRITE_WEBP_QUALITY,80]); cv2.imwrite(A+'kit_n.webp',two([B[k] for k in L]),[cv2.IMWRITE_WEBP_QUALITY,78]); print(*[(f,Image.open(A+f).size,os.path.getsize(A+f)//1000) for f in('kit_c.webp','kit_n.webp')])
