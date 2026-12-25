import numpy as np,json,base64,os,sys
import glob; R={os.path.basename(f)[4:-4]:np.load(f,allow_pickle=True).item() for f in sorted(glob.glob('/home/claude/trench/dress/w/one_*.npy'))}; b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); J={}
R.pop('coatb',None)
for k,g in R.items():
    L=[]
    for p,f,u,m,n,a in g['L']:
        o=np.argsort(-m,1)[:,:4]; w=np.take_along_axis(m,o,1); w/=w.sum(1,keepdims=True); W=np.round(w*255).astype(int); W[:,0]+=255-W.sum(1); u=u-np.floor(u.min(0)); L.append(dict(p=b64(np.round(p*16000).astype('<i2')),n=b64(np.clip(np.round(n*127),-127,127).astype('i1')),u=b64(np.round(u*8000).astype('<u2')),b=b64(o.astype('u1')),w=b64(np.clip(W,0,255).astype('u1')),a=b64(np.clip(a*200,0,255).astype('u1')),i=b64(f.astype('<u2')),t=len(f)))
    J[k]=dict(lay=g['lay'],L=L)
J['poncho']=dict(J['zelt'],lay='linen'); f='/home/claude/trench/site/art/dress.json'; json.dump(J,open(f,'w'),separators=(',',':')); print(os.path.getsize(f)//1000,'KB',{k:[q['t'] for q in v['L']] for k,v in J.items()})
