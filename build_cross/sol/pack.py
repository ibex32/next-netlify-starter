from anim import *
import base64,cv2
from scipy.ndimage import gaussian_filter as gf
fall(C_+'090/90_18.bvh',90,166,22,'dieback'); fall(C_+'090/90_16.bvh',402,472,20,'dieface')
dash(C_+'143/143_01.bvh','dash',8,86,24,27,.86,9); dash(C_+'127/127_08.bvh','scram',13,73,20,34,.95,10)
used=sorted({i for p in PARTS for i in np.where(p['W'].max(0)>.02)[0]}); M_={b:i for i,b in enumerate(used)}; NB=len(used)+1; NF=len(frames)
bt=np.zeros((NF,NB,3,4),np.float32)
for f,(R,P_,Rg,G0) in enumerate(frames):
    for b,i in M_.items(): bt[f,i,:,:3]=R[b]; bt[f,i,:,3]=P_[b]-R[b]@HEAD[b]
    bt[f,NB-1,:,:3]=Rg; bt[f,NB-1,:,3]=G0
MATS=dict(torso=(.93,0),sleeve=(.93,0),leg=(.95,0),wool=(.93,0),boot=(.48,0),leather=(.5,0),canvas=(.95,0),paint=(.52,.15),paint2=(.62,.1),steel=(.42,.75),wood=(.55,0),faceA=(.62,0),hand=(.62,0),eye=(.12,0))
hardt={'paint','paint2','steel','wood','leather','canvas'}; O=dict(p=[],n=[],u=[],b=[],w=[],c=[],m=[]); IX=[]; nv=0; LEG=[]
import trimesh
allm=trimesh.util.concatenate([trimesh.Trimesh(p['P'],p['F'],process=False) for p in PARTS if p['pid'] in(0,)])
try: import embreex; ray=trimesh.ray.ray_pyembree.RayMeshIntersector(allm); 
except Exception as e: print('no embree',e); ray=None
rs=np.random.default_rng(1)
for p in PARTS:
    P,F=p['P'],p['F']; tile=[k for k,(x,y,w,h) in TILE.items() if x/AW<=p['uv'][0,0,0]<=(x+w)/AW and y/AH<=p['uv'][0,0,1]<=(y+h)/AH][0]; fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); ar=np.linalg.norm(fn,axis=1); ok=ar>1e-9; F=F[ok]; fn=fn[ok]; uv=p['uv'][ok]; un=fn/np.linalg.norm(fn,axis=1,keepdims=True); adj=defaultdict(list)
    key=np.round(P*4000).astype(int); kid={}; vk=[kid.setdefault(tuple(k),len(kid)) for k in key]
    for i,f in enumerate(F):
        for v in f: adj[vk[v]].append(i)
    cosl=np.cos(np.radians(38 if tile in hardt and p['name'] not in('stahlhelm','m1','ystrap','belt') else 80)); seen={}
    for i,f in enumerate(F):
        for c in range(3):
            v=f[c]; a=[j for j in adj[vk[v]] if un[j]@un[i]>cosl]; n=fn[a].sum(0); n/=np.linalg.norm(n)+1e-12; k=(v,tuple(np.round(uv[i,c],4)),tuple(np.round(n,1)))
            if k not in seen:
                seen[k]=nv; nv+=1; O['p'].append(P[v]); O['n'].append(n); O['u'].append(uv[i,c]); g=p.get('gun')
                if g: O['b'].append([NB-1]*3); O['w'].append([255,0,0])
                else:
                    w=p['W'][v]; t=np.argsort(-w)[:3]; q=w[t]/w[t].sum(); q=np.round(q*255).astype(int); q[0]+=255-q.sum(); O['b'].append([M_.get(x,0) for x in t]); O['w'].append(q)
                O['c'].append([255,255*p['cloth'],p['pid']]); LEG.append(tile=='leg'); r,m=MATS[tile]; O['m'].append([r*255,m*255])
            IX.append(seen[k])
P=np.array(O['p']);N_=np.array(O['n']); c=np.array(O['c'],float); nog=np.array([b[0]!=NB-1 for b in O['b']])
if ray is not None:
    d=rs.normal(size=(40,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); hit=np.zeros(nv); 
    for k in d: s=np.where((N_@k)[:,None]<0,-k,k); s=s+N_*.35; s/=np.linalg.norm(s,axis=1,keepdims=True); hit+=ray.intersects_any(P+N_*.006,s) 
    ao=1-hit/40; ao=np.clip(.25+ao*.95,0,1); ao=np.where(np.array(LEG),np.maximum(ao,.8),ao); c[nog,0]=ao[nog]*255
e=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
out=dict(nv=nv,nb=NB,nf=NF,clips=CL,stride=GF,p=e(np.round(P*16000),'<i2'),n=e(np.round(N_*127),'i1'),u=e(np.round(np.array(O['u'])*65535),'<u2'),b=e(O['b'],'u1'),w=e(O['w'],'u1'),c=e(np.round(c),'u1'),m=e(np.array(O['m']),'u1'),i=e(IX,'<u2'),bones=e(bt.astype(np.float16),'<f2'))
json.dump(out,open('site/art/soldier.json','w')); import os; print('verts',nv,'tris',len(IX)//3,'bones',NB,'frames',NF,'KB',os.path.getsize('site/art/soldier.json')//1024,'ray',ray is not None)
np.save('sol/hb.npy',np.array([HB]+hb))
probes=[('head',(0,.865,.045)),('spine01',(0,.50,.02)),('spine03',(0,.30,.02)),('root',(0,.08,0)),('lowerleg01.L',tuple(HEAD[BI['lowerleg01.L']])),('lowerleg01.R',tuple(HEAD[BI['lowerleg01.R']])),('foot.L',tuple(HEAD[BI['foot.L']])),('foot.R',tuple(HEAD[BI['foot.R']]))]
pr=[[ (R[BI[b]]@(np.array(q)-HEAD[BI[b]])+P_[BI[b]]).round(3).tolist() for b,q in probes]+[(Rg@[0,.06,.80]+G0).round(3).tolist()] for R,P_,Rg,G0 in frames]
out['probe']=pr; json.dump(out,open('site/art/soldier.json','w'))
