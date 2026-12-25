"""Packs forge pieces for a game: one file of shapes, all wearing one shared sheet of surfaces. Then measures what the player will really see, because a surface can pass on the shelf and arrive too blurred.
python3 forge/pack.py forge/games/standto [only,these] [--out kit.json] [--sheet kit_c.webp]
The folder holds list.json (name: recipe and options), layers.json (the sheet, top to bottom), tint.json (which layer stands for which surface, and its colour) and grit.json (layers with a close-up layer laid over them in the game)."""
import sys,os,json,base64,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(H),H,os.path.dirname(H)+'/recipes']; JOB=os.path.abspath(sys.argv[1])+'/'
from forge.structure import *; from importlib import import_module
LAY=json.load(open(JOB+'layers.json')); IX={k:i for i,k in enumerate(LAY)}; TINT=json.load(open(JOB+'tint.json'))
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def piece(rec,seed=1,tier='headset',ground=True,flakes=True,**kw):
    R=import_module('forge.assets.'+rec); fresh(); s=S(tier,seed); s.game=1; R.build(s,**kw); right_way(s); O=objects(s); smooth(O); soften(O,getattr(R,'ROUND',44)); shade(O,rays=36,ground=ground); GR=grime(O); V=[];F=[]
    for m,o in O.items(): b=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    T=BVHTree.FromPolygons(V,F,epsilon=0); DD=[V3((math.cos(a)*r,math.sin(a)*r,1)).normalized() for r,n in((0,1),(.35,4),(.8,5)) for a in[i*6.28/n+.3 for i in range(n)]]
    P_=[];N_=[];U_=[];C_=[];I_=[];b=0
    for m,o in O.items():
        me=o.data; me.calc_loop_triangles(); vi=np.array([l.vertex_index for l in me.loops]); N=np.array([n.vector[:] for n in me.corner_normals]); U=np.array([u.uv[:] for u in me.uv_layers['UVMap'].data]); W=np.array([c.color[:] for c in me.color_attributes['wear'].data]); P=np.array([v.co[:] for v in me.vertices]); L=np.array([t.loops[:] for t in me.loop_triangles])
        U=U-np.floor(U.min(0)); K=np.round(np.concatenate([P[vi],np.round(N,2),U],1),4 if np.abs(P).max()<2 else 3); q,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); v=vi[ix]; gm=GR[m][v] if m in GR else np.zeros(len(v)); n=N[ix]; p=P[v]; w=W[v]
        sn=np.zeros(len(v))
        for i in range(len(v)):
            if n[i][2]<.12: continue
            q0=V3(p[i])+V3(n[i])*.03; sn[i]=np.mean([T.ray_cast(q0,d,25)[0] is None for d in DD])
        lay,tint,sf=((TINT.get(m) or [m,[1,1,1]])[:2]+[1])[:3] if len(TINT.get(m) or [])<3 else TINT[m]; assert lay in IX,(m,lay); ao=w[:,0]**1.0; k=(.80+.40*w[:,1])*(1-.42*w[:,3])*(.30+.70*ao); col=np.clip(k[:,None]*np.array(tint)*.62,0,1)
        P_.append(p[:,[0,2,1]]*[1,1,-1]);N_.append(n[:,[0,2,1]]*[1,1,-1]);U_.append(U[ix]);C_.append(np.concatenate([col,sn[:,None]*sf,np.full((len(v),1),IX[lay]/255.),w[:,2:3],gm[:,None],np.zeros((len(v),1))],1)); I_.append(inv.ravel()[L]+b); b+=len(v)
    P,N,U,C,I=map(np.concatenate,(P_,N_,U_,C_,I_)); sc=30000/np.abs(P).max(); us=65000/max(1,U.max())
    return dict(s=round(sc,3),us=round(us,3),p=b64(np.round(P*sc).astype(np.int16)),n=b64(np.clip(np.round(N*127),-127,127).astype(np.int8)),u=b64(np.round(U*us).astype(np.uint16)),c=b64(np.clip(C*255+.5,0,255).astype(np.uint8)),i=b64(I.astype(np.uint16 if len(P)<65536 else np.uint32)),v=len(P),t=len(I))
def measure(J,sheet):
    """millimetres to a dot, layer by layer, over everything packed"""
    from PIL import Image; W,h_=Image.open(sheet).size; W=W//2 if h_<W*len(LAY) else W; T={}; gr=json.load(open(JOB+'grit.json')) if os.path.exists(JOB+'grit.json') else []; bad=0
    for k,g in J.items():
        d=lambda s,t:np.frombuffer(base64.b64decode(g[s]),t); P=d('p','<i2').reshape(-1,3)/g['s']; U=d('u','<u2').reshape(-1,2)/g['us']; C=d('c','u1').reshape(len(P),-1); I=d('i','<u2' if g['v']<65536 else '<u4').reshape(-1,3); a=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1); q,w=U[I[:,1]]-U[I[:,0]],U[I[:,2]]-U[I[:,0]]; u=np.abs(q[:,0]*w[:,1]-q[:,1]*w[:,0]); l=C[I[:,0],4]
        for x in np.unique(l): m=(l==x)&(u>1e-9); t=T.setdefault(LAY[x],[0,0]); t[0]+=a[m].sum(); t[1]+=u[m].sum()
    for k,(a,u) in sorted(T.items()):
        mm=float(np.sqrt(a/max(u,1e-9)))*1000/W; ok=mm<=2 or (k in gr and mm<=6.5); bad+=not ok; print(f'{k:9}{mm:5.1f} mm to a dot'+(' with the close-up layer' if k in gr else '')+('' if ok else '   BELOW THE FLOOR'))
    return bad
if __name__=='__main__':
    a=sys.argv[2:]; o=lambda k,d:a[a.index(k)+1] if k in a else d; L=json.load(open(JOB+'list.json')); only=a[0].split(',') if a and not a[0].startswith('--') else None; f=o('--out',JOB+'kit.json'); J=json.load(open(f)) if os.path.exists(f) else {}
    for k,q in L.items():
        if only is not None and k not in only: continue
        t0=time.time(); J[k]=piece(**q); print(k,J[k]['t'],'triangles',J[k]['v'],round(time.time()-t0,1),'s',flush=True)
    J={k:v for k,v in J.items() if k in L}; json.dump(J,open(f,'w'),separators=(',',':')); print(round(os.path.getsize(f)/1e6,2),'MB',sum(v['t'] for v in J.values()))
    import subprocess; subprocess.check_call(['node',H+'/pack_small.mjs',f,o('--small',JOB+'small/')])
    for k,v in J.items():
        q=max(abs(x) for x in np.frombuffer(base64.b64decode(v['p']),'<i2'))/v['s']*2; m=head_limit((q,))
        if v['t']>m: print(f"{k}: {v['t']:,} triangles, at most {m:,}   OVER THE LIMIT")
    if '--sheet' in a: sys.exit(1 if measure(J,o('--sheet','')) else 0)
