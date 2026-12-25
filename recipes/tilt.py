"""Old wagon cloth, 2.4 m to the sheet so it does not repeat like cowhide: our sailcloth with its big stains taken out, then weathered again: grey bloom, rain streaks, handled dirt.
python3 recipes/tilt.py     writes materials/cloth-tilt, cloth-waxed and cloth-hessian. Run once"""
import os,sys,json,subprocess,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; r=np.random.default_rng(4); N=2048
def cloud(gx,gy,k=4):      # soft noise that joins up at the edges
    o=np.zeros((N,N),np.float32); a=1.; t=0.
    for i in range(k): g=r.random((gy*2**i,gx*2**i)).astype(np.float32); g=np.pad(g,2,mode='wrap'); h,w=g.shape; X,Y=np.meshgrid(np.arange(N)/N*(w-4)+1.5,np.arange(N)/N*(h-4)+1.5); o+=a*cv2.remap(g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC); t+=a; a*=.55
    return o/t
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def sheet(src,name,tint,grime,title,says,size=2.4,flat=.9):
    P=[cv2.imread(f'{R}materials/{src}_{k}.webp') for k in('c','n','orm')]; P=[np.tile(cv2.resize(p,(N//2,N//2),interpolation=cv2.INTER_AREA),(2,2,1)) for p in P]; c=P[0].astype(np.float32); L=cv2.GaussianBlur(np.tile(c,(1,1,1)),(0,0),40,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT_101); c=c-(L-L.mean((0,1)))*flat
    c=c/c.mean((0,1))*np.array(tint[::-1],np.float32); a,b,s=cloud(4,4),cloud(9,9),cloud(40,2,3); g=st(.42,.70,a*.6+b*.4)*.55+st(.50,.72,s)*.40+st(.60,.75,b)*.25; dk=np.array([.30,.34,.38],np.float32); c=c*(1-g[...,None]*grime*(1-dk)); m=st(.56,.70,cloud(6,6))[...,None]*.35*grime; c=c*(1-m)+m*c.mean(2,keepdims=True)*np.array([.75,.95,.92],np.float32)
    f=f'{R}materials/cloth-{name}_'; c=np.clip(c,0,255).astype(np.uint8); cv2.imwrite(f+'c.webp',c,[64,86]); cv2.imwrite(f+'n.webp',P[1],[64,88]); cv2.imwrite(f+'orm.webp',P[2],[64,84]); cv2.imwrite(f'{R}cards/pics/matter-cloth-{name}.jpg',cv2.resize(c,(320,320),interpolation=cv2.INTER_AREA))
    K=json.load(open(R+'kit.json')); K['matter']['cloth']['looks'][name]=dict(name=title,size=[size,size],**{'from':'made'}); json.dump(K,open(R+'kit.json','w'),indent=1,ensure_ascii=False)
    json.dump(dict(id=f'matter/cloth/{name}',level='matter',name=title,says=says,aka=[],tags=['cloth','wagon','sack'],size=[size,size],source=f'matter/{src.replace("-","/")}',licence='ours',state='new',**{'from':'made'}),open(f'{R}cards/matter/cloth-{name}.json','w'),indent=1,ensure_ascii=False); print(name,c.mean((0,1))[::-1].round())
sheet('cloth-sail','tilt',(128,119,98),.75,'Wagon cloth','old grey-brown canvas, rain-streaked and grimy, for wagon tilts and awnings')
sheet('cloth-sail','waxed',(74,61,44),.6,'Waxed canvas','dark brown waxed canvas, stained, for wagon covers and tarpaulins')
sheet('cloth-sack','hessian',(98,87,68),.7,'Old sacking','dull brown coarse sacking, dirty from use',size=1.2)
