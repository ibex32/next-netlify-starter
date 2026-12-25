"""The top of the pyramid: takes a finished room and works its light out once, slowly and properly, so any phone can show it.
python3 forge.py light <seed> [name] [--fast]      or, for a house standing in a place: light street:2 lane-2 (the third house in street.html)      writes lit/<name>/: scene.glb (only what can be seen), v.webp (how much of each flame reaches each spot), fire.webp, candle.webp and still.webp (light that has bounced), lit.json
Open it with openLit in lit.js. The flames still flicker, because each one's light is kept apart. Nothing that moves is in here."""
import sys,os,json,base64,threading,http.server,functools,shutil,subprocess,ctypes,time,urllib.request,struct
import numpy as np,cv2,xatlas
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); T0=time.time(); say=lambda *a:print(f'{time.time()-T0:6.1f}s',*a,flush=True)
arg=[a for a in sys.argv[1:] if not a.startswith('--')]; seed=arg[0] if arg else '5'; at_home=seed.split(':') if ':' in seed else None; name=arg[1] if len(arg)>1 else f"room-{seed.replace(':','-')}"; fast='--fast' in sys.argv; OUT=f'lit/{name}/'; os.makedirs(OUT,exist_ok=True)
SO='/tmp/light.so'; subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','forge/light.c','-o',SO,'-lm']); C=ctypes.CDLL(SO); F=lambda a:np.ascontiguousarray(a,np.float32); ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p); f_=ctypes.c_float
# ---------- 1. the room exactly as the set designer and the fitter left it ----------
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R)); threading.Thread(target=S.serve_forever,daemon=True).start(); lib={}
def far(r):
    u=r.request.url
    if u not in lib: lib[u]=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'RuddlerKit/1.0'})).read()
    r.fulfill(body=lib[u],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
TAKE="""()=>{const b=(a)=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)},L=[],S=inside.room.group;S.updateMatrixWorld(true);const BK=inside.back;S.traverse(o=>{if(!o.isMesh||!o.userData.skin||o.geometry.drawRange.count===0)return;const g=o.geometry,n=g.attributes.position.count,P=new Float32Array(n*3),N=new Float32Array(n*3),U=new Float32Array(n*2),W=new Float32Array(n*4).fill(-1),v=o.position.clone(),MW=BK?o.matrixWorld.clone().premultiply(BK):o.matrixWorld,m3=o.normalMatrix.clone().getNormalMatrix(MW);for(let i=0;i<n;i++){v.fromBufferAttribute(g.attributes.position,i).applyMatrix4(MW).toArray(P,i*3);v.fromBufferAttribute(g.attributes.normal,i).applyMatrix3(m3).normalize().toArray(N,i*3);if(g.attributes.uv){U[i*2]=g.attributes.uv.getX(i);U[i*2+1]=g.attributes.uv.getY(i)}const w=g.attributes.wear;if(w)for(let k=0;k<4;k++)W[i*4+k]=w.getComponent(i,k)}L.push({skin:o.userData.skin,structure:inside.props[o.userData.skin[0]].kind==='structure',room:!!o.parent.userData.room,p:b(P),n:b(N),u:b(U),w:b(W),i:b(Uint32Array.from(g.index.array))})});const s=inside.room.set,R=inside.props[s.room].room;return{L,set:JSON.parse(JSON.stringify({room:s.room,name:s.name,when:s.when,seed:s.seed,fire:s.fire,items:s.items})),R,flames:inside.room.flames,moon:inside.w.uniforms.kMoon.value.toArray()}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']); g=b.new_page(viewport=dict(width=300,height=500)); g.set_default_timeout(300000); g.route('**/cdn.jsdelivr.net/**',far); g.add_init_script('window.HOLD=1'); 
    if at_home: g.goto(f'http://127.0.0.1:{S.server_port}/{at_home[0]}.html?dark'); g.wait_for_function('window.ready'); g.wait_for_function(f"!{at_home[0]}.H.busy"); g.evaluate(f"async()=>{{const X={at_home[0]},h=X.H.homes[{at_home[1]}];if(X.H.home)X.H.leave();await X.H.enter(h);window.inside={{room:X.H.room,props:X.H.props,w:X.w,back:h.m.clone().invert()}}}}")
    else: g.goto(f'http://127.0.0.1:{S.server_port}/inside.html?seed={seed}'); g.wait_for_function('window.ready')
    D=g.evaluate(TAKE); b.close()
A32=lambda s,t:np.frombuffer(base64.b64decode(s),t); M=[]
for o in D['L']:
    if o['skin'][1].startswith('glass'): continue
    M.append(dict(key=(o['structure'],o['skin'][0] if not o['structure'] else '',o['skin'][1]),room=o['room'],p=A32(o['p'],np.float32).reshape(-1,3),n=A32(o['n'],np.float32).reshape(-1,3),u=A32(o['u'],np.float32).reshape(-1,2),w=A32(o['w'],np.float32).reshape(-1,4),i=A32(o['i'],np.uint32).reshape(-1,3)))
RM=D['R']; fire=RM['hearth']['fire']; say(D['set']['name'],'|',D['set']['when'],'|',len(D['L']),'pieces',sum(len(m['i']) for m in M),'triangles',len(D['flames']),'small flames')
# ---------- 2. colours that light picks up when it bounces ----------
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
seen_={}
KIT=json.load(open('kit.json'))['matter']      # how pale each surface truly is, from its card
def honest(key):
    if not key[0]: return 1.
    a,b=key[2].split('/'); return KIT[a]['looks'][b].get('pale',1.)
gain={}
def albedo(key):
    if key in seen_: return seen_[key]
    st,id_,m=key; f=f"small/materials/{m.replace('/','-')}_c.webp" if st else None
    if not st:
        A=json.load(open(f'things/{id_}/asset.json')); q=A.get('pictures') or id_; f=f'small/things/{q}/{m}_c.webp'
    x=cv2.imread(f,cv2.IMREAD_UNCHANGED); a=lin(x[...,:3][...,::-1].astype(np.float32)/255).reshape(-1,3).mean(0) if x is not None else np.array([.2,.15,.1]); g=honest(key); seen_[key]=np.minimum(a*g,.9); gain[key]=g; return seen_[key]
# ---------- 3. throw away what nobody in the room can ever see ----------
allP=np.concatenate([m['p'][m['i']].reshape(-1,9) for m in M]); C.scene(len(allP),ptr(F(allP)))
W,H,Dp=RM['W'],RM['H'],RM['D']; rg=np.random.default_rng(1); E=rg.uniform([-W/2+.2,.2,-Dp/2+.2],[W/2-.2,1.95,Dp/2-.2],(5000,3)); a=np.zeros(len(E),np.float32); C.air(len(E),ptr(F(E)),ptr(a)); E=F(E[a<.35][:2000]); vis=np.zeros(len(allP),np.uint8); C.seen(len(E),ptr(E),len(allP),ptr(F(allP)),ptr(vis)); at=0; keep=0
for m in M:
    m['see']=vis[at:at+len(m['i'])].astype(bool); at+=len(m['i']); keep+=m['see'].sum()
say(f'{keep} of {len(allP)} triangles can be seen from inside ({len(E)} places looked from)')
# ---------- 4. unfold it all flat, small things at a finer grain ----------
SZ=2048; at=xatlas.Atlas(); parts=[]
for m in M:
    if not m['see'].any(): continue
    ix=m['i'][m['see']]; us,inv=np.unique(ix,return_inverse=True); ix=inv.reshape(-1,3).astype(np.uint32); size=np.ptp(m['p'][us],0).max(); k=1. if m['room'] else 1.45; parts.append({**m,'us':us,'ix':ix,'k':k}); at.add_mesh(F(m['p'][us]*k),ix)
co=xatlas.ChartOptions(); co.max_iterations=1; co.max_cost=3.; po=xatlas.PackOptions(); po.padding=2; po.bilinear=True; po.resolution=0; area=sum(np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1).sum()/2*p_['k']**2 for p_ in parts for q in [p_['p'][p_['us']][p_['ix']]]); po.texels_per_unit=float(np.sqrt(SZ*SZ*.56/area)); po.bruteForce=False
lo,hi=None,None
for tryn in range(5):
    at.generate(co,po); w,h=at.width,at.height; say(f'unfolded: {w} x {h}, {1000/po.texels_per_unit:.1f} mm a dot, {at.chart_count} charts, {area:.0f} m2')
    if max(w,h)<=SZ and max(w,h)>SZ*.93: break
    po.texels_per_unit=po.texels_per_unit*SZ/max(w,h)*(.985 if max(w,h)>SZ else .98)
V=[]
for i,p_ in enumerate(parts):
    vm,ix,uv=at[i]; o=p_['us'][vm]; V.append(dict(key=p_['key'],p=p_['p'][o],n=p_['n'][o],u=p_['u'][o],w=p_['w'][o],i=ix,l=uv*[w,h]/SZ if uv.max()<=1.001 else uv/SZ))
tP=np.concatenate([v['p'][v['i']].reshape(-1,9) for v in V]); tN=np.concatenate([v['n'][v['i']].reshape(-1,9) for v in V]); tU=np.concatenate([v['l'][v['i']].reshape(-1,6) for v in V]); g_=np.cross(tP[:,3:6]-tP[:,:3],tP[:,6:]-tP[:,:3]); g_/=np.linalg.norm(g_,axis=1,keepdims=True)+1e-20; g_*=np.sign((g_*(tN[:,:3]+tN[:,3:6]+tN[:,6:])).sum(1,keepdims=True)+1e-9)
def laid(sz):
    t=np.empty(sz*sz,np.int32); p=np.zeros((sz*sz,3),np.float32); n=np.zeros((sz*sz,3),np.float32); C.lay(len(tP),ptr(F(tU)),ptr(F(tP)),ptr(F(tN)),sz,ptr(t),ptr(p),ptr(n)); k=np.flatnonzero(t>=0); return k,F(p[k]),F(n[k]),F(g_[t[k]])
# ---------- 5. the lamps: colour as an eye that has been in the room a while sees it, not as a camera set for daylight would ----------
FIRE=np.array([1.,.56,.26]); CAN=np.array([1.,.63,.33]); L=[[fire[0],fire[1]+.20,fire[2],.15]]; K=[FIRE*(5.+7.*D['set']['fire'])]; G=[0]
for q in sorted([q for q in D['flames'] if q[3]<.1],key=lambda q:q[1])[:2]: L.append([q[0],q[1]+.035,q[2],.012]); K.append(CAN*.95); G.append(1)
moon=np.array([*D['moon'],*(np.array([.40,.66,1.])*(0. if at_home else 5.))]); sky=np.array([.036,.066,.120])*(.4 if at_home else 1.); L=F(L); Kc=F(K); G=np.array(G,np.int32); Al=F(np.concatenate([np.repeat(albedo(m['key'])[None],len(m['i']),0) for m in M]))
n1=SZ//2 if not fast else SZ//4; k,P,N,NG=laid(n1); I=np.zeros((len(k),9),np.float32); bad=np.zeros(len(k),np.uint8); spp=40 if fast else 90 if at_home else 160; say(f'bounced light: {len(k)} patches, {spp} paths each')
C.bounce(len(k),ptr(P),ptr(N),ptr(NG),ptr(Al),len(L),ptr(L),ptr(Kc),ptr(G),ptr(F(moon)),ptr(F(sky)),spp,5,ptr(I),ptr(bad)); J=np.empty_like(I); C.smooth(len(k),ptr(P),ptr(N),ptr(bad),9,f_(.05),ptr(I),ptr(J)); say(f'done, {bad.mean()*100:.1f}% buried')
def reach(P,N,bad,x,ch,rad):      # a buried patch borrows from the nearest open ones in the room itself, never from whatever lies next to it in the picture
    lost=np.flatnonzero(x[:,0]<0); ok=np.flatnonzero(x[:,0]>=0)
    if len(lost):
        from scipy.spatial import cKDTree
        d,q=cKDTree(P[ok]).query(P[lost],k=12,distance_upper_bound=rad[-1],workers=-1); hit=q<len(ok); q=ok[np.where(hit,q,0)]; w=np.maximum((N[q]*N[lost][:,None]).sum(2),.02)*hit/(d+.004); w=np.where(np.isfinite(w),w,0); t=w.sum(1,keepdims=True); x[lost]=np.where(t>0,(x[q]*w[...,None]).sum(1)/np.maximum(t,1e-9),0)
    return x
J=reach(P,N,bad,J,9,(.12,.25)); hurt=J[:,0]<0; J[hurt]=0
def picture(sz,k,x,bad):      # what is buried, and the gaps between pieces, take the colour of the nearest good dot
    im=np.zeros((sz*sz,x.shape[1]),np.float32); ok=np.zeros(sz*sz,np.uint8); g=x[:,0]>=0; im[k[g]]=x[g]; ok[k[g]]=1; _,lb=cv2.distanceTransformWithLabels(1-ok.reshape(sz,sz),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys=np.flatnonzero(ok); mp=np.zeros(lb.max()+1,np.int64); mp[lb.reshape(-1)[ys]]=ys; return im[mp[lb.reshape(-1)]].reshape(sz,sz,-1)
B=picture(n1,k,J,bad); n2=SZ if not fast else SZ//2; k2,P2,N2,G2=laid(n2); v=np.zeros((len(k2),len(L)),np.float32); say(f'flames: {len(k2)} patches'); C.lamps(len(k2),ptr(P2),ptr(N2),ptr(G2),len(L),ptr(L),12 if fast else 40,ptr(v)); b2=cv2.resize(picture(n1,k,bad[:,None].astype(np.float32),bad*0),(n2,n2),interpolation=cv2.INTER_NEAREST).reshape(-1)[k2].astype(np.uint8); u=np.empty_like(v); C.smooth(len(k2),ptr(P2),ptr(N2),ptr(b2),len(L),f_(.012),ptr(v),ptr(u)); u=reach(P2,N2,b2,u,len(L),(.03,.08,.2)); u[u[:,0]<0]=0; VI=picture(n2,k2,u,b2); VI=np.concatenate([VI,np.zeros((n2,n2,3-VI.shape[2]),np.float32)],2) if VI.shape[2]<3 else VI; say('flames done')
info=dict(set=D['set'],lamps=[dict(p=[float(x) for x in l[:3]],c=[float(x) for x in c],group=int(g)) for l,c,g in zip(L,Kc,G)],flames=D['flames'],scale={},size=SZ,tris=int(keep),was=int(len(allP)))
wr=lambda f,x,q:cv2.imwrite(OUT+f,np.clip(x*255+.5,0,255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
for i,nm in enumerate(['fire','candle','still']):
    x=np.maximum(B[...,i*3:i*3+3],0); mx=float(np.percentile(x,99.95))*1.15+1e-6; info['scale'][nm]=mx; wr(nm+'.webp',np.clip(x/mx,0,1)**.5,92)
wr('v.webp',np.sqrt(np.clip(VI,0,1)),92)
# ---------- 6. one mesh for each material ----------
heap={}
for q in V: heap.setdefault(q['key'],[]).append(q)
bf=[]; J_=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[]); off=0
def put(a,ty,ct,**x):
    global off; b=a.tobytes(); b+=b'\0'*(-len(b)%4); st=a.strides[0] if a.ndim>1 and a.strides[0]%4==0 else None; J_['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(b),**({'byteStride':st} if st and ty!='SCALAR' else {}))); bf.append(b); off+=len(b); J_['accessors'].append(dict(bufferView=len(J_['bufferViews'])-1,componentType=ct,count=len(a),type=ty,**x)); return len(J_['accessors'])-1
w8=(J*np.repeat([[.3,.59,.11]],3,0).reshape(-1)).sum(1); info['mean']=float(np.mean(w8[(bad==0)&(J[:,0]>=0)])); info['exposure']=min(4.,.30/info['mean']) if at_home else min(6.,.34/info['mean']); info['skins']=[]
for key,qs in heap.items():
    p_=np.concatenate([q['p'] for q in qs]).astype(np.float32); n_=np.concatenate([q['n'] for q in qs]); u_=np.concatenate([q['u'] for q in qs]).astype(np.float32); l_=np.concatenate([q['l'] for q in qs]).astype(np.float32); w_=np.concatenate([q['w'] for q in qs]); o=np.cumsum([0]+[len(q['p']) for q in qs]); ix=np.concatenate([q['i']+o[j] for j,q in enumerate(qs)]).astype(np.uint32)
    n8=np.zeros((len(n_),4),np.int8); n8[:,:3]=np.round(n_*127); at_=dict(POSITION=put(p_,'VEC3',5126,min=[float(x) for x in p_.min(0)],max=[float(x) for x in p_.max(0)]),NORMAL=put(n8,'VEC3',5120,normalized=True),TEXCOORD_0=put(u_,'VEC2',5126),TEXCOORD_1=put(l_,'VEC2',5126))
    if w_.min()>=0: at_['COLOR_0']=put(np.round(w_*255).astype(np.uint8),'VEC4',5121,normalized=True)
    J_['meshes'].append(dict(name=str(len(info['skins'])),primitives=[dict(attributes=at_,indices=put(ix.reshape(-1),'SCALAR',5125))])); J_['nodes'].append(dict(mesh=len(J_['meshes'])-1,name=str(len(info['skins'])))); J_['scenes'][0]['nodes'].append(len(J_['nodes'])-1); info['skins'].append([key[1] or None,key[2],round(gain[key],3)])
J_['buffers']=[dict(byteLength=off)]; js=json.dumps(J_).encode(); js+=b' '*(-len(js)%4); raw='/tmp/lit-raw.glb'; open(raw,'wb').write(b'glTF'+struct.pack('<II',2,28+len(js)+off)+struct.pack('<I',len(js))+b'JSON'+js+struct.pack('<I',off)+b'BIN\0'+b''.join(bf)); subprocess.check_call(['node','forge/fast.mjs','--one',raw,OUT+'scene.glb'],stdout=subprocess.DEVNULL); json.dump(info,open(OUT+'lit.json','w'))
say('written',{f:f'{os.path.getsize(OUT+f)/1e3:.0f} KB' for f in sorted(os.listdir(OUT))},len(heap),'draws')
