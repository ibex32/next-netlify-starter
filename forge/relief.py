"""Gives every surface real depth. Works the height of each point back out of the scan's bump picture and keeps it in the blue of the _orm picture
(white is the top). kit.json says how deep each look goes, in metres: relief. The page uses it to make the surface shift and shade like a real one,
and the builder uses it to push shapes in and out. python3 forge/relief.py            only surfaces that have no depth yet
python3 forge/relief.py ground/turf   that one again.   all: every one again (each time costs a little sharpness, so rarely)"""
import os,sys,json,glob,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
DEEP={'timber':.006,'timber/oak':.016,'timber/oak-brown':.016,'timber/oak-silver':.016,'timber/oak-dark':.012,'timber/oak-worn':.010,'timber/charred':.010,'stone':.012,'stone/slates':.035,'stone/field':.035,'stone/mossy':.03,'stone/cobble':.03,'stone/flags':.012,'stone/face':.022,'stone/face-dark':.022,'stone/face-warm':.022,'stone/mortar':.010,'plaster':.007,'mud':.022,'bark':.014,'roof/shingle':.016,'roof/thatch':.03,'roof/slate':.014,'roof/slate-one':.004,'ground':.02,'moss':.02,'straw':.012,'cloth/hessian':.002,'cloth/burlap':.0015,'cloth/homespun':.003,'cloth/fleece':.016,'cloth/flax':.001,'cloth/sack':.002,'food/crust':.004,'clay':.0015,'snow':.012,'sand':.012}
FINE={'roof/shingle':16,'roof/slate':16,'roof/thatch':7}      # pictures of whole roofs: keep the steps between tiles, forget the slow swell of the roof
def height(n,k0=2.2):
    """Frankot and Chellappa: the smoothest surface whose slopes match, and it still tiles"""
    f=n.astype(np.float32)/127.5-1; z=np.maximum(f[...,0],.2); gx=-f[...,2]/z; gy=f[...,1]/z; H,W=gx.shape; u=np.fft.fftfreq(W)*2*np.pi; v=np.fft.fftfreq(H)*2*np.pi; U,V=np.meshgrid(u,v); d=U*U+V*V; d[0,0]=1; F=(-1j*U*np.fft.fft2(gx)-1j*V*np.fft.fft2(gy))/d; F[0,0]=0; k=np.sqrt(U*U+V*V)*W/(2*np.pi); F*=k*k/(k*k+k0**2); h=np.real(np.fft.ifft2(F)); lo,hi=np.percentile(h,[.7,99.3]); return np.clip((h-lo)/(hi-lo),0,1)
def main(only):
    K=json.load(open(R+'kit.json')); 
    for m,v in K['matter'].items():
        for l,L in v['looks'].items():
            i=f'{m}/{l}'; deep=DEEP.get(i,DEEP.get(m))
            if m in('iron','leaf') or not deep or (i not in only if only and 'all' not in only else 'all' not in only and 'relief' in L): continue
            p=f'{R}materials/{m}-{l}_'; o=cv2.imread(p+'orm.webp'); n=cv2.imread(p+'n.webp')
            if o is None or n is None: continue
            h=height(cv2.resize(n,(1024,1024) if n.shape[0]>1024 else n.shape[1::-1],interpolation=cv2.INTER_AREA),FINE.get(i,2.2))
            if i in FINE: c=cv2.resize(cv2.cvtColor(cv2.imread(p+'c.webp'),cv2.COLOR_BGR2GRAY),h.shape[::-1],interpolation=cv2.INTER_AREA).astype(np.float32); c=cv2.GaussianBlur(c,(0,0),1); c=np.clip(.62+(c-cv2.GaussianBlur(c,(0,0),14))/34,0,1); h=np.clip(.45*h+.55*c,0,1)      # the dark between them is depth
            h=cv2.resize((h*255).astype(np.uint8),o.shape[1::-1],interpolation=cv2.INTER_CUBIC); o[...,0]=h; cv2.imwrite(p+'orm.webp',o,[64,90]); L['relief']=deep; print(f'{i:22} {deep*1000:.0f} mm deep, evenly spread' if .3<np.median(h)/255<.7 else f'{i:22} {deep*1000:.0f} mm deep, lopsided {np.median(h)/255:.2f}')
    json.dump(K,open(R+'kit.json','w'),indent=1,ensure_ascii=False)
if __name__=='__main__': main(sys.argv[1:])
