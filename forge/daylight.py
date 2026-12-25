"""Looks at a piece from every side for holes nobody meant. Matt, 25 December 2026: corners let light through and a roof had no underside, and only looking caught it.
  python3 forge/daylight.py                 everything solid
  python3 forge/daylight.py wall-field-a    one or more, with where the faults are
open   how much of what you see is the back of a surface. Backs are not drawn, so you would see straight through
slit   chinks of light with stone, plaster or timber close on both sides
Meant to be open (a cart, a fence, a ruin)? Slits there are allowed for: only solid wall on both sides counts."""
import os,sys,json,glob,struct,numpy as np,cv2; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path.insert(0,R+'forge')
from floor import glb; import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
LIM=json.load(open(R+'forge/daylight.json')) if os.path.exists(R+'forge/daylight.json') else dict(open_most=.25,slit_most=.22,owed={})
BOTH=('leaf','cloth','rope','glass','bark/twig','straw/loose'); WALL=('stone','plaster','roof','timber/boards')
def load(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); names=[m.get('name') for m in J['meshes']]; V=[];F=[];K=[];c=0
    for m,P,U,I in glb(f): V.append(P); F.append(I+c); K+=[m]*len(I); c+=len(P)
    return np.vstack(V),np.vstack(F),np.array(K)
def see(f,res=420,both=()):
    V,F,K=load(f); two=np.array([k.startswith(BOTH) or k in both for k in K]); wall=np.array([k.startswith(WALL) for k in K]); T=trimesh.Trimesh(V,F,process=False); N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; kk=np.round(V[F]*1500).astype(np.int64); kk=np.take_along_axis(kk,np.lexsort((kk[...,2],kk[...,1],kk[...,0]),axis=1)[...,None],1).reshape(len(F),9); _,iv=np.unique(kk,axis=0,return_inverse=True); iv=iv.ravel(); od=np.argsort(iv,kind='stable'); same=np.flatnonzero(iv[od][1:]==iv[od][:-1]); tw=same[(N[od[same]]*N[od[same+1]]).sum(1)<-.5]; two[od[tw]]=two[od[tw+1]]=True      # a sheet with a front and a back
    ray=RayMeshIntersector(T); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2; px=max(2*r/res,.004); n=int(2*r/px); u=(np.arange(n)-n/2)*px; A,B=np.meshgrid(u,u[::-1]); seen=back=slit=0; where=[]; dirs=[(a*45+11,e) for a in range(8) for e in(3,)]+[(a*60+30,32) for a in range(6)]+[(a*90+20,-9) for a in range(4)]
    for az,el in dirs:
        a,e=np.radians(az),np.radians(el); d=-np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); x=np.cross(d,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,d); O=c-d*r*1.5+A[...,None]*x+B[...,None]*y; o=O.reshape(-1,3).copy(); g0=max(lo[1],0. if lo[1]>-1.5 else lo[1])+.03; dead=np.zeros(len(o),bool)      # the ground hides whatever is under it, and nobody looks up through it
        if d[1]>0: t0=(g0-o[:,1])/d[1]; m0=t0>0; o[m0]+=d*t0[m0,None]; dead=m0&(np.abs(o[:,0]-c[0])<(hi[0]-lo[0])/2+.25)&(np.abs(o[:,2]-c[2])<(hi[2]-lo[2])/2+.25)
        h=ray.intersects_first(o,np.broadcast_to(d,o.shape)); hit=h>=0; bk=np.zeros(len(h),bool); bk[hit]=((N[h[hit]]@d)>.02)&~two[h[hit]]
        if hit.any():
            q0=V[F[h[hit],0]]; t=((q0-o[hit])*N[h[hit]]).sum(1)/np.where(np.abs(N[h[hit]]@d)<1e-6,1e-6,N[h[hit]]@d); low=o[hit][:,1]+d[1]*t<g0; bk[np.where(hit)[0][low]]=False
        bk&=~dead; ok=(hit|dead).reshape(n,n); W=np.zeros(len(h),bool); W[hit]=wall[h[hit]]; W=W.reshape(n,n); bk=cv2.morphologyEx(bk.reshape(n,n).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))>0
        g=max(3,int(round(.05/px))|1); L=~ok&(cv2.morphologyEx(W.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(g,g)))>0)
        # the open sky just past an edge is not a chink: it has to be shut in all round
        m,lab,st,_=cv2.connectedComponentsWithStats((~ok).astype(np.uint8),connectivity=4); big=np.isin(lab,[i for i in range(m) if st[i][4]>(.10/px)**2*3]); L&=~big
        seen+=ok.sum(); back+=bk.sum(); slit+=L.sum()
        for M,w in((bk,'back'),(L,'slit')):
            if M.sum()>3: q=np.argwhere(M); j=q[len(q)//2]; t=h.reshape(n,n)[j[0],j[1]]; p=V[F[t]].mean(0) if t>=0 else O[j[0],j[1]]; where.append((int(M.sum()),w,f'from {az:.0f} deg',K[t] if t>=0 else '',[round(float(v),2) for v in p] if t>=0 else ''))
    return dict(open=round(float(100*back/max(seen,1)),2),slit=round(float(100*slit/max(seen,1)),3)),sorted(where,key=lambda w:-w[0])[:5]
def main(a):
    only=[x for x in a if x[:2]!='--']; new=ok=0; old=[]; owed=LIM['owed']; ch=None
    if '--changed' in a: import subprocess as sp; ch={q.split('things/')[1].split('/')[0] for q in sp.run(['git','status','--short','-uall','things'],cwd=R,capture_output=True,text=True).stdout.split('\n') if 'things/' in q}      # the whole shelf takes five minutes, so check looks at what you touched
    for f in sorted(glob.glob(R+'things/*/asset.json')):
        i=f.split('/')[-2]; A=json.load(open(f)); D=os.path.dirname(f)
        if (only and i not in only) or (ch is not None and i not in ch) or A.get('soft') or A.get('room') or str(A.get('matter')).startswith('leaf'): continue
        bad=[]
        for t in('pc','headset'):
            if not os.path.exists(f'{D}/{t}.glb'): continue
            r,w=see(f'{D}/{t}.glb',both=[k for k,m in (A.get('materials') or {}).items() if m.get('cut') or m.get('two')]); b=[f'{t} {k} {r[k]}%' for k,l in(('open',LIM['open_most']),('slit',LIM['slit_most'])) if r[k]>l]; bad+=b
            if only: print(i,t,r); [print('   ',*q) for q in w if b]
        if not bad: ok+=1; continue
        if '--owe' in a: owed[i]='; '.join(bad); continue
        if i in owed and not only: old.append(i); continue
        new+=1; print(f'YOU CAN SEE THROUGH  {i}: '+'; '.join(bad))
    if '--owe' in a: json.dump(LIM,open(R+'forge/daylight.json','w'),indent=1,ensure_ascii=False)
    print(f'daylight: {ok} pass, {len(old)} known and owed, {new} newly open'); return 1 if new else 0
if __name__=='__main__': sys.exit(main(sys.argv[1:]))
