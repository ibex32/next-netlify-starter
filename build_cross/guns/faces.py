"""Moving faces: for every head vertex in the men's meshes, how it moves when the mouth opens, the lids close and the face tightens. From the same anatomy library the heads came from."""
import sys,os,json,base64,pickle,numpy as np
os.chdir('/home/claude/trench/ger'); sys.argv=['x']; sys.path.insert(0,'.')
from common import _z
from base import V
from scipy.spatial import cKDTree
R=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def tg(n,s=1): k='targets/expression/units/caucasian/'+n; d=np.zeros_like(V); d[_z[k+'.index'].astype(int)]=_z[k+'.vector'].astype(float)*1e-4*s; return d
SHAPE=dict(open=tg('mouth-open')+.25*tg('mouth-depression'),lid=tg('eye-left-closure')+tg('eye-right-closure')+.25*tg('eyebrows-left-down')+.25*tg('eyebrows-right-down'),strain=1.0*tg('mouth-depression-retraction')+.35*tg('mouth-part-later')+.9*tg('eyebrows-left-inner-up')+.9*tg('eyebrows-right-inner-up')+.55*tg('eye-left-opened-up')+.55*tg('eye-right-opened-up')+.5*tg('neck-platysma'))
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
C0=np.array([0,.715,.02])
def HS(P): k=S(.70,.76,P[:,1]); return C0+(P-C0)*(1+.065*k)[:,None]
def morphed(P,d): return HS(P+d)-HS(P)
import trimesh
def bind(Pv,Nv,Q,F):
    """where each game vertex sits on the original face: triangle and position in it. The normal decides between two lips that touch"""
    A,B,C=Q[F[:,0]],Q[F[:,1]],Q[F[:,2]]; fn=np.cross(B-A,C-A); ar=np.linalg.norm(fn,axis=1); ok=ar>1e-12; F=F[ok]; A,B,C,fn=A[ok],B[ok],C[ok],fn[ok]/ar[ok][:,None]; T=cKDTree((A+B+C)/3); k=30; _,I=T.query(Pv,k); X=np.repeat(Pv[:,None],k,1).reshape(-1,3); J=I.reshape(-1); cp=trimesh.triangles.closest_point(np.stack([A[J],B[J],C[J]],1),X); d=np.linalg.norm(cp-X,axis=1).reshape(-1,k); nd=(fn[J]*np.repeat(Nv,k,0)).sum(1).reshape(-1,k); b=np.argmin(d+.0035*(1-nd),1); r=np.arange(len(Pv)); t=I[r,b]; cp=cp.reshape(-1,k,3)[r,b]; ba=trimesh.triangles.points_to_barycentric(np.stack([A[t],B[t],C[t]],1),cp); return F[t],np.clip(ba,0,1),d[r,b],nd[r,b]
if __name__=='__main__':
    out={}
    for tag,pk in(('para','../para/w/heads.pkl'),('heer','w/heads.pkl')):
        H=pickle.load(open(pk,'rb')); F=H['geo']['F']; j=json.load(open(f'../site/art/{tag}.json')); P=R(j['p'],'<i2').reshape(-1,3)/16000; N=R(j['n'],'i1').reshape(-1,3)/127.; K=R(j['k'],'u1'); M=np.zeros((len(P),9)); G={}
        if (F.reshape(-1,3)[:5]>=0).all() and np.median([(np.cross(H[list(j['men'])[0]]['P'][F[:,1]]-H[list(j['men'])[0]]['P'][F[:,0]],H[list(j['men'])[0]]['P'][F[:,2]]-H[list(j['men'])[0]]['P'][F[:,0]])*(H[list(j['men'])[0]]['P'][F[:,0]]-np.array([0,.8,.02]))).sum(1)])<0: F=F[:,::-1]
        for n in j['men']:
            L=j['men'][n]; v=np.unique(np.concatenate([(lambda I:I[l['b']:l['b']+l['h']])(R(l['i'],'<u2')) for l in L])); sk=v[K[v]==3]; ey=v[K[v]==4]; P0=H[n]['P']; f,b,d,nd=bind(P[sk],N[sk],HS(P0),F)
            for q,nm in enumerate(('open','lid','strain')): D=morphed(P0,SHAPE[nm]); M[sk,q*3:q*3+3]=(D[f]*b[...,None]).sum(1)*(d<.003)[:,None]
            G[n]=[[round(float(x),4) for x in HS(np.asarray(c)[None])[0]]+[round(float(r*1.065),4)] for c,r in H[n]['eyes']]; near=(P[sk][:,2]>.09)&(P[sk][:,1]>.74)&(P[sk][:,1]<.80)
            print(tag,n,len(sk),'off by mm max',round(d.max()*1000,2),'median',round(float(np.median(d))*1000,3),'normals agree',round(float((nd>.5).mean()),3),'mouth moves mm',round(np.linalg.norm(M[sk,:3],axis=1).max()*1000,1),'lids',round(np.linalg.norm(M[sk,3:6],axis=1).max()*1000,1),'eye verts to centre',[round(float(np.linalg.norm(P[ey]-g[:3],axis=1).min()),4) for g in G[n]])
        print(tag,'largest',np.abs(M).max(0).round(4)); out[tag]=dict(M=M,eyes=G)
    pickle.dump(out,open('/tmp/faces.pkl','wb'))
    # packed: eight signed bytes a vertex. Skin: mouth (3), lid up-down, lid in-out, strain (3). Eyeballs: where the point sits from the middle of the eye (3)
    SC=dict(o=.036,l=.012,s=.020,e=.02); js={'sc':SC}; b64=lambda a:base64.b64encode(a.tobytes()).decode(); i8=lambda a,s:np.clip(np.round(a/s*127),-127,127).astype(np.int8)
    # the lips: the lowest still point of the upper one, the highest moving point of the lower one, and how wide the slit is
    od=np.linalg.norm(SHAPE['open'],axis=1); body=np.unique(pickle.load(open('w/heads.pkl','rb'))['geo']['F']); bx=V[body]; mid=(np.abs(bx[:,0])<.004)&(bx[:,1]>.745)&(bx[:,1]<.785)&(bx[:,2]>.135); mu=body[mid&(od[body]<.006)]; ml=body[mid&(od[body]>.02)]; U_=mu[np.argmin(V[mu][:,1]-.4*V[mu][:,2])]; L_=ml[np.argmax(V[ml][:,1]+.4*V[ml][:,2])]; print('upper lip',V[U_].round(4),'lower lip',V[L_].round(4),'gap mm',round(float(np.linalg.norm(V[U_]-V[L_])*1000),2),'lower moves',(SHAPE['open'][L_]*1000).round(1))
    cr=body[(np.abs(bx[:,1]-V[U_][1])<.006)&(bx[:,2]>.11)&(od[body]>.003)&(od[body]<.02)&(np.abs(bx[:,0])>.015)&(np.abs(bx[:,0])<.034)]; W_=float(np.abs(V[cr][:,0]).max()) if len(cr) else .025; W_=min(W_,.0245); print('mouth half width',W_)
    for tag in out:
        js.setdefault('lip',{}); Hh=pickle.load(open('../para/w/heads.pkl' if tag=='para' else 'w/heads.pkl','rb'))
        for n in out[tag]['eyes']: q=HS(Hh[n]['P']); js['lip'][n]=[round(float(x),5) for x in (*((q[U_]+q[L_])/2),W_,*morphed(Hh[n]['P'],SHAPE['open'])[L_],*morphed(Hh[n]['P'],SHAPE['strain'])[U_],*morphed(Hh[n]['P'],SHAPE['strain'])[L_])]
        M=out[tag]['M']; j=json.load(open(f'../site/art/{tag}.json')); P=R(j['p'],'<i2').reshape(-1,3)/16000; K=R(j['k'],'u1'); D=np.zeros((len(P),8),np.int8); D[:,:3]=i8(M[:,:3],SC['o']); D[:,3]=i8(M[:,4],SC['l']); D[:,4]=i8(M[:,5],SC['l']); D[:,5:]=i8(M[:,6:],SC['s'])
        for n in j['men']:
            v=np.unique(np.concatenate([(lambda I:I[l['b']:l['b']+l['h']])(R(l['i'],'<u2')) for l in j['men'][n]])); e=v[K[v]==4]; c=np.array([g[:3] for g in out[tag]['eyes'][n]]); w=np.argmin(np.linalg.norm(P[e][:,None]-c[None],axis=2),1); D[e]=0; D[e,:3]=i8(P[e]-c[w],SC['e'])
        ix=np.where((D!=0).any(1))[0]; js[tag]=dict(i=b64(ix.astype('<u2')),d=b64(D[ix])); print(tag,len(ix),'moving points')
    json.dump(js,open('../site/art/faces.json','w')); print(os.path.getsize('../site/art/faces.json')//1024,'KB')
