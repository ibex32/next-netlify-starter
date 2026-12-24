"""The field cap's peak hung below the cap like a brim. Tuck it up under the band, narrower. (Run once on the baked file.)"""
import json,base64,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
F='/home/claude/trench/site/art/heer.json'; R=lambda s,t:np.frombuffer(base64.b64decode(s),t); j=json.load(open(F))
if not j.get('capfixed'):
    P=(R(j['p'],'<i2').reshape(-1,3)/16000).copy(); _,w=np.unique(np.round(P*2000).astype(int),axis=0,return_inverse=True); w=w.reshape(-1); S=set()
    for n in('Brandt','Vogt'):
        L=j['men'][n][0]; I=R(L['i'],'<u2')[:L['b']].reshape(-1,3); q=I[(P[I][:,:,1]>.80).all(1)]; a=w[q]; G=coo_matrix((np.ones(len(a)*2),(np.r_[a[:,0],a[:,1]],np.r_[a[:,1],a[:,2]])),shape=(w.max()+1,)*2); _,lab=cc(G,False); l=lab[a[:,0]]
        for c in np.unique(l):
            v=np.unique(q[l==c]); p=P[v]
            if p[:,2].max()>.2 and p[:,2].min()>.07 and p[:,1].max()<.87: S|=set(v.tolist())
    v=np.array(sorted(S)); p=P[v]; f=np.clip((p[:,2]-.084)/.136,0,1); p[:,0]*=.88; p[:,2]=.084+(p[:,2]-.084)*.94-.004; p[:,1]+=.0135-.010*f**1.5; P[v]=p; j['p']=base64.b64encode(np.round(P*16000).astype('<i2').tobytes()).decode(); j['capfixed']=1; json.dump(j,open(F,'w')); print('moved',len(v))
