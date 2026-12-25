"""Light for a place out of doors, kept in the air: a grid of points, each knowing what comes to it from the sky, off the ground and walls, and from windows and lamps, and from which side.
Anything that stands or walks there takes its light from the points round it. The moon stays live, because its shadows are sharp.
python3 forge.py airlight <page> [name] [--fast]      page: street (its page must set window.street with w, land and H). Writes lit/<name>/air.bin.gz and air.json; open with openAir in lit.js"""
import sys,os,json,base64,threading,http.server,functools,shutil,subprocess,ctypes,time,urllib.request,gzip
import numpy as np,cv2; from scipy import ndimage; from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); T0=time.time(); say=lambda *a:print(f'{time.time()-T0:6.1f}s',*a,flush=True)
arg=[a for a in sys.argv[1:] if not a.startswith('--')]; page=arg[0] if arg else 'street'; name=arg[1] if len(arg)>1 else page; fast='--fast' in sys.argv; OUT=f'lit/{name}/'; os.makedirs(OUT,exist_ok=True)
SO='/tmp/air.so'; subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','forge/light.c','-o',SO,'-lm']); C=ctypes.CDLL(SO); F=lambda a:np.ascontiguousarray(a,np.float32); ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
X0,X1,Z0,Z1,CELL,TALL=-30,30,-42,46,.5,9
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R)); threading.Thread(target=S.serve_forever,daemon=True).start(); lib={}
def far(r):
    u=r.request.url
    if u not in lib: lib[u]=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'RuddlerKit/1.0'})).read()
    r.fulfill(body=lib[u],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
TAKE="""async page=>{const X=window[page],w=X.w,b=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)},f3=a=>{const n=a.count,o=new Float32Array(n*3);for(let i=0;i<n;i++){o[i*3]=a.getX(i);o[i*3+1]=a.getY(i);o[i*3+2]=a.getZ(i)}return o},shapes={},stand=[],lit=[],doors=[];
for(const C of w.crowds){if(/grass|fern|nettle|lantern/.test(C.id))continue;if(!shapes[C.id]){const {A,P}=await w.asset(C.id),L=/tree/.test(C.id)?P.far||P.headset:P.headset||P.pc;shapes[C.id]={kind:A.kind,pictures:A.pictures||C.id,parts:L.map(({matter,g})=>({matter,p:b(f3(g.attributes.position)),i:b(Uint32Array.from(g.index.array))}))}}
 for(const m of C.M){stand.push([C.id,[...m.elements]]);for(const s of C.A.lit||[]){const e=m.elements;lit.push([e[0]*s[0]+e[4]*s[1]+e[8]*s[2]+e[12],e[1]*s[0]+e[5]*s[1]+e[9]*s[2]+e[13],e[2]*s[0]+e[6]*s[1]+e[10]*s[2]+e[14]])}}}
const g=w.land.geometry;const ground={p:b(f3(g.attributes.position)),i:b(Uint32Array.from(g.index.array)),path:b(Float32Array.from({length:g.attributes.wear.count},(_,i)=>g.attributes.wear.getX(i)))};
if(X.H){X.H.doors.updateMatrixWorld(true);X.H.doors.traverse(o=>{if(!o.isMesh)return;const G=o.geometry,v=o.position.clone(),n=G.attributes.position.count,p=new Float32Array(n*3);for(let i=0;i<n;i++)v.fromBufferAttribute(G.attributes.position,i).applyMatrix4(o.matrixWorld).toArray(p,i*3);doors.push({p:b(p),i:b(Uint32Array.from(G.index.array))})});for(const h of X.H.homes)for(const q of h.panes){if(q===h.panes.at(-1))continue;q.updateWorldMatrix(true,false);const e=q.matrixWorld.elements;lit.push([e[12]+e[8]*.14,e[13],e[14]+e[10]*.14])}}
return{shapes,stand,lit,doors,ground,posts:w.lamps.filter(l=>l.light).map(l=>[l.p.toArray(),l.c.toArray(),l.power]),hour:w.H,moon:w.uniforms.kMoon.value.toArray()}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']); g=b.new_page(viewport=dict(width=600,height=400)); g.set_default_timeout(300000); g.route('**/cdn.jsdelivr.net/**',far); g.add_init_script('window.HOLD=1'); g.goto(f'http://127.0.0.1:{S.server_port}/{page}.html?dark'); g.wait_for_function('window.ready'); D=g.evaluate(TAKE,page); b.close()
A32=lambda s,t:np.frombuffer(base64.b64decode(s),t); KIT=json.load(open('kit.json'))['matter']; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); memo={}
def albedo(kind,pics,m):
    k=(kind,m if kind=='structure' else pics+m)
    if k not in memo:
        x=cv2.imread(f"small/materials/{m.replace('/','-')}_c.webp" if kind=='structure' else f'small/things/{pics}/{m}_c.webp',-1)
        if x is None: memo[k]=np.array([.15,.12,.09]); return memo[k]
        y=lin(x[...,:3][...,::-1]/255.).reshape(-1,3); y=y[x[...,3].reshape(-1)>128] if x.shape[2]==4 else y; a,q=m.split('/') if kind=='structure' else (0,0); memo[k]=np.minimum(y.mean(0)*(KIT[a]['looks'][q].get('pale',1) if a in KIT and q in KIT[a]['looks'] else 1),.9)
    return memo[k]
TR=[];AL=[];SO_=[];foot=[]
def add(p,al,solid=255): TR.append(p.astype(np.float32).reshape(-1,9)); AL.append(np.repeat(np.asarray(al,np.float32)[None],len(TR[-1]),0)); SO_.append(np.full(len(TR[-1]),solid,np.uint8))
G={k:[(q['matter'],A32(q['p'],np.float32).reshape(-1,3)[A32(q['i'],np.uint32)]) for q in s['parts']] for k,s in D['shapes'].items()}
for id_,m in D['stand']:
    M=np.array(m).reshape(4,4).T
    if not(X0-14<M[0,3]<X1+14 and Z0-14<M[2,3]<Z1+14): continue
    lo,hi=np.full(3,1e9),np.full(3,-1e9)
    for mt,p in G[id_]:
        q=p@M[:3,:3].T+M[:3,3]; lo=np.minimum(lo,q.min(0)); hi=np.maximum(hi,q.max(0)); leaf=mt.startswith('leaf'); add(q,(.04,.03,.02) if mt.startswith('glass') else albedo(D['shapes'][id_]['kind'],D['shapes'][id_]['pictures'],mt),105 if leaf else 255)
    if id_.startswith(('home','house')): foot.append(M)
gp=A32(D['ground']['p'],np.float32).reshape(-1,3); gi=A32(D['ground']['i'],np.uint32).reshape(-1,3); pa=A32(D['ground']['path'],np.float32); c=gp[gi].mean(1); k=(c[:,0]>X0-16)&(c[:,0]<X1+16)&(c[:,2]>Z0-16)&(c[:,2]<Z1+16); gi=gi[k]; TR.append(gp[gi].reshape(-1,9)); t=pa[gi].mean(1,keepdims=True); AL.append((np.array([[.085,.068,.045]])*(1-t)+np.array([[.19,.145,.10]])*t).astype(np.float32)); SO_.append(np.full(len(gi),255,np.uint8))
for d in D['doors']: add(A32(d['p'],np.float32).reshape(-1,3)[A32(d['i'],np.uint32)],(.12,.09,.06))
P=np.concatenate(TR); A=F(np.concatenate(AL)); C.scene(len(P),ptr(F(P))); C.solidity(ptr(np.concatenate(SO_)),len(P)); say(len(P),'triangles,',len(D['stand']),'things,',len(D['lit']),'lit windows,',len(D['posts']),'lamps on posts')
hr=D['hour']; amb=hr['amb']*2.2; sky=F([*(np.array(hr['top'])*amb),*(np.array(hr['hor'])*amb),*D['moon'],*(np.array(hr['moon'])*amb)]); moon=F([*D['moon'],*(np.array(hr['moon'])*hr['key'])])
W=F([[*q,.16] for q in D['lit']]); WN=np.zeros((len(W),3),np.float32); C.outward(len(W),ptr(W),ptr(WN)); W[:,:3]+=WN*.22; WC=F(np.repeat([[1.5,.80,.36]],len(W),0)); L=F([[*q[0],.10] for q in D['posts']]); LC=F([np.array(q[1])*q[2]*9 for q in D['posts']])
NX,NZ=int((X1-X0)/CELL),int((Z1-Z0)/CELL); y0=float(gp[(np.abs(gp[:,0])<X1)&(gp[:,2]>Z0)&(gp[:,2]<Z1),1].min())-.2; NY=int(TALL/CELL); gx,gy,gz=[a+(np.arange(n)+.5)*CELL for a,n in((X0,NX),(y0,NY),(Z0,NZ))]; pos=np.stack(np.meshgrid(gz,gy,gx,indexing='ij'),-1)[...,::-1].reshape(-1,3)
from scipy.interpolate import LinearNDInterpolator,griddata
near=(np.abs(gp[:,0])<X1+3)&(gp[:,2]>Z0-3)&(gp[:,2]<Z1+3); hgt=griddata(gp[near][:,[0,2]],gp[near][:,1],(pos[:,0].reshape(NZ,NY,NX)[:,0],pos[:,2].reshape(NZ,NY,NX)[:,0]),method='linear'); up=pos[:,1].reshape(NZ,NY,NX)>hgt[:,None]+.03; do=np.flatnonzero(up.reshape(-1)); o=np.zeros((len(pos),17),np.float32); o[:,16]=1; q=np.zeros((len(do),17),np.float32); spp=48 if fast else 160; say(f'{NX} x {NY} x {NZ} points, {len(do)} of them in the air, {spp} looks each')
C.in_air(len(do),ptr(F(pos[do])),ptr(A),len(L),ptr(L),ptr(LC),len(W),ptr(W),ptr(WN),ptr(WC),ptr(sky),ptr(moon),spp,ptr(q)); o[do]=q; say('done')
for M in foot:      # shut inside a house is not out of doors
    pass
bad=(o[:,16]>.5)|((o[:,12]<=.004)&(o[:,13:16].sum(1)<.05)); V=o[:,:16].reshape(NZ,NY,NX,16); bad=bad.reshape(NZ,NY,NX); say(f'{bad.mean()*100:.0f}% underground, walled in or buried'); ix=ndimage.distance_transform_edt(bad,return_distances=False,return_indices=True); V=V[tuple(ix)]; V=np.stack([ndimage.gaussian_filter(V[...,i],.8 if i<13 else .35) for i in range(16)],-1)
lum=lambda a:a@[.3,.59,.11]; sc=[float(np.percentile(V[...,a:a+3],99.9))*1.1+1e-6 for a in(0,6)]; enc=lambda a,s:np.clip(np.sqrt(np.clip(a/s,0,1))*255+.5,0,255); lean=lambda d,l:np.clip((d/np.maximum(l[...,None],1e-6)/2.2*.5+.5)*255+.5,0,255); B=np.zeros((NZ,5*NY,NX,4),np.uint8)
B[:,0:NY,:,:3]=enc(V[...,:3],sc[0]); B[:,0:NY,:,3]=np.clip(V[...,12]*2*255,0,255); B[:,NY:2*NY,:,:3]=lean(V[...,3:6],lum(V[...,:3])); B[:,2*NY:3*NY,:,:3]=enc(V[...,6:9],sc[1]); B[:,3*NY:4*NY,:,:3]=lean(V[...,9:12],lum(V[...,6:9])); B[:,4*NY:,:,:3]=enc(V[...,13:16],1.)
# rounded off where no eye would know, which more than halves it on the road
q=lambda a,k:np.clip(np.round(a.astype(float)/k)*k,0,255).astype(np.uint8)
for c in(0,2): B[:,c*NY:(c+1)*NY]=q(B[:,c*NY:(c+1)*NY],3)
for c in(1,3): B[:,c*NY:(c+1)*NY]=q(ndimage.gaussian_filter(B[:,c*NY:(c+1)*NY].astype(float),(.8,.8,.8,0)),10)
B[:,4*NY:]=q(B[:,4*NY:],8)
open(OUT+'air.bin.gz','wb').write(gzip.compress(B.tobytes(),9,mtime=0)); json.dump(dict(size=[NX,NY,NZ],cell=CELL,at=[X0,y0,Z0],scale=sc,posts=len(L)),open(OUT+'air.json','w')); say('written',f"{os.path.getsize(OUT+'air.bin.gz')/1e6:.1f} MB", f'{B.nbytes/1e6:.0f} MB in memory','scale',sc)
im=np.concatenate([np.clip((V[:,4+0,:,:3]/sc[0])**.45,0,1),np.clip((V[:,4,:,6:9]/sc[1])**.45,0,1),np.clip(V[:,4,:,13:16],0,1)],1); cv2.imwrite('/tmp/air.png',(im[...,::-1]*255).astype(np.uint8).repeat(5,0).repeat(5,1))
