import pickle,sys,numpy as np,cv2; from look2 import shot; from common import *
from base import nr,fine,cavity
R=pickle.load(open(OUT+'heads.pkl','rb')); g=R['geo']; it=[]; n=sys.argv[2].split(',')
for k,nm in enumerate(n):
    h=R[nm]; P=h['P']; F=g['F']; uv=g['uv']; H,W=h['h'].shape; key={}; # split at uv seams, subdivide, sample
    vv=np.concatenate([P[F].reshape(-1,3),uv.reshape(-1,2)],1); u,i=np.unique(np.round(vv,6),axis=0,return_inverse=True); f=i.reshape(-1,3); a=u
    import trimesh
    for _ in range(2): p2,f2,idx=None,None,None; m=trimesh.remesh.subdivide(a,f); a,f=m[0],m[1]
    q=a[:,:3]; import scipy.ndimage as nd; xy=[a[:,4]*H-.5,a[:,3]*W-.5]; s=lambda I:nd.map_coordinates(I,xy,order=1,mode='nearest') if I.ndim==2 else np.stack([nd.map_coordinates(I[...,k],xy,order=1,mode='nearest') for k in range(3)],1)
    c=s(h['im']); t=trimesh.Trimesh(q,f,process=False); q0,inv=np.unique(np.round(q,6),axis=0,return_inverse=True); N=nr(q0,inv[f])[inv]; q=q+N*(s(h['h'])*.0011)[:,None]; q0s=np.zeros_like(q0); np.add.at(q0s,inv,q); q0s/=np.bincount(inv)[:,None]; c0=np.zeros_like(q0); np.add.at(c0,inv,c); c0/=np.bincount(inv)[:,None]; it.append((q0s+[(k-(len(n)-1)/2)*.27*0,0,0],inv[f],c0,.55,0,k))
    for cc,r in h['eyes']:
        sp=trimesh.creation.uv_sphere(r*.985,count=[60,60]); w=sp.vertices/r; d=np.hypot(w[:,0],w[:,1]+.03); col=np.where((d<.42)[:,None],np.array(h['eye'])/255*.62*(.7+.6*np.clip(d/.42,0,1))[:,None],[.70,.66,.63]); col=np.where((d<.17)[:,None],[.02,.02,.02],col); col=np.where(((d>.38)&(d<.45))[:,None],col*.5,col); it.append((sp.vertices+cc,sp.faces,col,.08,0,k))
import look2
if __name__=='__main__':
    views=[float(v) for v in sys.argv[3].split(',')]; out=[]
    for k in range(len(n)): shot(f'/tmp/h{k}.png',[i[:5] for i in it if i[5]==k],views,W=420*len(views),H=560,cy=.815,span=.30,s=24); out.append(cv2.imread(f'/tmp/h{k}.png'))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[i:i+2]) for i in range(0,len(out),2)]))
