"""What fire leaves: wood ash with charcoal in it, and charred timber split into scales. Both drawn here.
python3 recipes/ash.py     writes materials/ground-ash and timber-charred"""
import os,sys,json,subprocess,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; r=np.random.default_rng(8); N=2048
def cloud(gx,gy,k=4,p=.55):
    o=np.zeros((N,N),np.float32); a=1.; t=0.
    for i in range(k): g=r.random((gy*2**i,gx*2**i)).astype(np.float32); g=np.pad(g,2,mode='wrap'); h,w=g.shape; X,Y=np.meshgrid(np.arange(N)/N*(w-4)+1.5,np.arange(N)/N*(h-4)+1.5); o+=a*cv2.remap(g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC); t+=a; a*=p
    return o/t
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def cells(n,sx,sy,warp=0):
    """scales: how far each spot is from the crack round it, and which scale it is in. Joins up at the edges"""
    from scipy.spatial import cKDTree
    P=r.random((n,2)); T=np.concatenate([P+[i,j] for i in(-1,0,1) for j in(-1,0,1)]); Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N; wx,wy=(cloud(12,12,3)-.5)*warp,(cloud(12,12,3)-.5)*warp; d,i=cKDTree(T*[sx,sy]).query(np.stack([(X+wx)*sx,(Y+wy)*sy],-1).reshape(-1,2),k=2,workers=-1); return (d[:,1]-d[:,0]).reshape(N,N).astype(np.float32),r.random(n)[i[:,0]%n].reshape(N,N).astype(np.float32)
def save(name,c,h,ro,depth,size,title,says,tags,sounds):
    m,l=name.split('-'); w=lambda a,s,ax:np.roll(a,s,ax); dx=(w(h,-1,1)-w(h,1,1))*depth; dy=(w(h,-1,0)-w(h,1,0))*depth; n=np.stack([-dx,dy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); f=f'{R}materials/{name}_'; c=np.clip(c,0,255).astype(np.uint8); cv2.imwrite(f+'c.webp',c[...,::-1],[64,86]); cv2.imwrite(f+'n.webp',((n*.5+.5)*255).astype(np.uint8)[...,::-1],[64,88]); ao=np.clip(.55+.6*(h-cv2.GaussianBlur(h,(0,0),14))+.35,0,1); cv2.imwrite(f+'orm.webp',(np.stack([np.zeros_like(ro),ro,ao],-1)*255).astype(np.uint8),[64,84]); cv2.imwrite(f'{R}cards/pics/matter-{name}.jpg',cv2.resize(c[...,::-1],(320,320),interpolation=cv2.INTER_AREA))
    K=json.load(open(R+'kit.json')); K['matter'][m]['looks'][l]=dict(name=title,size=[size,size],**{'from':'made'}); json.dump(K,open(R+'kit.json','w'),indent=1,ensure_ascii=False); json.dump(dict(id=f'matter/{m}/{l}',level='matter',name=title,says=says,aka=[],tags=tags,size=[size,size],licence='ours',state='new',recipe='recipes/ash.py',**{'from':'made'}),open(f'{R}cards/matter/{name}.json','w'),indent=1,ensure_ascii=False); print(name,c.mean((0,1)).round())
# ash: soft drifts, small lumps, charcoal of all sizes
a,b,f=cloud(5,5),cloud(24,24),cloud(200,200,3); d1,i1=cells(5200,1,1,.02); d2,i2=cells(2600,1,1,.03); lump=st(0,.006,d1)*(i1>.55); coal=st(.002,.007,d1)*(i1<.075)+st(.004,.012,d2)*(i2<.03); coal=np.clip(coal,0,1); h=a*.9+b*.5+f*.12+lump*.10+coal*.28; v=84+58*st(.3,.7,a*.5+b*.35+f*.15)+14*lump*(i1-.5)+22*(f-.5); c=np.stack([v*1.0,v*.985,v*.95],-1); c=c*(1-coal[...,None])+coal[...,None]*(np.array([26,24,23])+22*(f[...,None]-.4)); save('ground-ash',c,h,.97-.12*coal,9,1.6,'Wood ash','pale grey wood ash with bits of charcoal in it',['ash','fire','pyre','hearth','ground'],'mud')
# char: long scales across the grain, cracks between, ash on the edges. The grain runs left to right, like the other timbers
d,i=cells(1500,1,2.1,.05); g=cloud(3,160,3); f=cloud(120,120,3); k=st(0,.012,d); dome=np.clip(d/.03,0,1)**.5; h=dome*.8+g*.25; v=16+20*i*k+22*(g-.5)*k; c=np.stack([v*1.02,v,v*.98],-1); e=st(.45,.75,cloud(9,9))*st(.030,.004,d)*st(.35,.6,f)*.75; c=c*(1-e[...,None])+e[...,None]*np.array([128,124,118]); sheen=(i>.6)*k; save('timber-charred',c,h,np.clip(.72-.22*sheen+.25*e,0,1),14,1.,'Charred timber','burnt black timber cracked into scales, grey ash in the cracks',['burnt','fire','charcoal','pyre'],'timber')
