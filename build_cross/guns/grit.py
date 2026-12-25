"""The close-up layer every painted or metal thing shares: tiles of scanned paint, rust and dirt, half a metre across. Left: bumps in red and green, light and dark in blue. Right: gloss."""
import sys; sys.path[:0]=['/home/claude/trench/guns']; from scan import *; from scan import _c; from PIL import Image; N=512
def tile(n,k,cut,at=(0,0),ch=None):
    a=pic(n,k); H=a.shape[0]; c=int(H*cut); 
    if cut<1:       # a piece cut out of a bigger picture, its edges melted together so it repeats
        b=c//6; y,x=int(at[1]*H),int(at[0]*H); q=np.roll(a,(-y,-x),(0,1))[:c+b,:c+b].copy(); r=np.linspace(0,1,b,dtype=np.float32); sh=(-1,1)+(1,)*(a.ndim-2)
        q[:b]=q[:b]*r.reshape(sh)+q[c:c+b]*(1-r.reshape(sh)); w=r.reshape((1,-1)+(1,)*(a.ndim-2)); q[:,:b]=q[:,:b]*w+q[:,c:c+b]*(1-w); a=q[:c,:c]
    return cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA)
rows=[]
for n,cut,at,kn,kl,kr in(('green_metal_rust',.5,(.45,.45),7.,2.2,6.),('rusty_metal_04',.27,(.6,.62),1.1,.40,1.1),('mud',1,(0,0),.8,.6,1.),('snow_02',.4,(.2,.2),2.2,1.6,1.5),('cloth',1,(0,0),1.6,.8,.8),('stone-face',.34,(.1,.1),1.1,.8,1.),('plaster-limewash',.24,(.3,.2),2.4,1.6,1.5),('timber-weathered',.25,(.05,.3),1.6,.8,1.5)):
    if n in('mud','cloth'): M='/home/claude/forge/materials/'+{'mud':'mud-churned_','cloth':'cloth-tilt_'}[n]; rd=lambda e:cv2.resize(cv2.imread(M+e+'.webp')[:1024 if n=='mud' else 700,:1024 if n=='mud' else 700,::-1],(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255; c,nn,r=rd('c')**2.2,rd('n'),rd('orm')[...,1]
    elif '-' in n:
        M='/home/claude/forge/materials/'+n+'_'; Q=lambda e:cv2.imread(M+e+'.webp')[:,:,::-1].astype(np.float32)/255; _c.update({(n,'c'):Q('c')**2.2,(n,'n'):Q('n'),(n,'r'):Q('orm')[...,1]}); c,nn,r=[tile(n,k,cut,at) for k in 'cnr']
    else: c,nn,r=[tile(n,k,cut,at) for k in 'cnr']
    d=(nn[...,:2]-.5); d-=d.mean((0,1)); l=flat(lum(c),40); l/=l.mean(); r=r-cv2.GaussianBlur(r,(0,0),60); print(n,'bump',np.abs(d).mean().round(3),'light',l.std().round(3),'gloss',r.std().round(3))
    rows.append(np.hstack([np.dstack([d*kn+.5,.5+(l-1)*.5*kl]),np.repeat((.5+r*kr)[...,None],3,2)]))
Image.fromarray((np.clip(np.vstack(rows),0,1)*255+.5).astype(np.uint8)).save('/home/claude/trench/site/art/grit.webp',quality=90,method=6)
