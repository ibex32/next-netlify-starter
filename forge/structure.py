"""Big things: houses, walls, trees. They share the kit's scanned materials and keep only their own wear, one value per point, so a village needs no more pictures than a hut.
python3 forge/structure.py <recipe> <id> [seed] [key=value ...]      writes things/<id>/ : pc, headset, far and hit versions, and asset.json"""
import sys,os,json; from forge_boot import *; from mathutils.bvhtree import BVHTree; import bmesh; from contextlib import contextmanager
from forge.form import Form,OAK,FACES
V3=Vector; from mathutils.geometry import area_tri as _tri; import functools
def mark(uid,f):
    """says that this is a shared tool: what it lays is counted as shared, and the asset's card names it"""
    @functools.wraps(f)
    def w(s,*a,**k):
        s.used[uid]=s.used.get(uid,0)+1; s.deep+=1
        try: return f(s,*a,**k)
        finally: s.deep-=1
    return w
PLANKS={'timber/weathered':(9,.057,2.0),'timber/silver':(9,.057,2.0),'timber/brown':(13,.038,1.8)}     # boards in the picture, where the first starts, metres across
class S(Form):
    """collects pieces by material. t is the tier being built; every piece gets its own random number so no two boards match.
    A recipe may set these, and the parts it borrows obey them: wood, board, cover (surfaces), mo (moss), bald and patch (how much has gone or been mended), fine (seen at arm's length), lod"""
    def __init__(s,t,seed):
        # p decides what gets built, and is asked the same questions in every version. r is only for decoration
        noise.seed_set(1)      # Blender seeds its noise from the clock when it starts: without this the same seed grew a different tree each time
        s.t=t; s.seed=seed; s.r=np.random.default_rng(seed); s.p=np.random.default_rng(seed+1000); s.g={}; s.lit=[]; s.smoke=[]; s.hooks=[]; s.doors=[]; s.tops=[]; s.flames=[]; s.room=None; s.off=float(np.random.default_rng(seed+2000).random()*90); s.M=None; s.tone=0.; s.used={}; s.deep=0; s.area={}; s.lod=1.; s.wood='timber/weathered'; s.board='timber/brown'; s.mo=.3; s.bald=s.patch=0.; s.cover='shingle'; s.pc=t in('master','pc'); s.full=t in('master','pc','headset')
    @contextmanager
    def at(s,p,turn=0):
        """with s.at((x,y,z),degrees): everything built inside is moved and turned. off shifts the noise, so no two pieces share a pattern"""
        was=s.M; m=Matrix.Translation(V3(p))@Matrix.Rotation(math.radians(turn),4,'Z'); s.M=was@m if was else m; off=s.off; s.off+=17.3+p[0]*3.1+p[1]*1.7
        try: yield
        finally: s.M=was; s.off=off
    def world(s,p): return s.M@V3(p) if s.M else V3(p)
    def light(s,p): q=s.world(p); s.lit.append([round(q.x,2),round(q.z,2),round(-q.y,2)])
    def smokes(s,p): q=s.world(p); s.smoke.append([round(q.x,2),round(q.z,2),round(-q.y,2)])
    def step(s,p):
        """where somebody leaving by the door first puts a foot on the ground. Written to asset.json as doors, so a village knows where the path starts"""
        q=s.world(p); s.doors.append([round(q.x,2),round(q.z,2),round(-q.y,2)])
    def hook(s,p):
        """a place to hang something: a lantern, a sign. Written to asset.json as hooks"""
        q=s.world(p); s.hooks.append([round(q.x,2),round(q.z,2),round(-q.y,2)])
    def top(s,x0,x1,y0,y1,z,kind='table'):
        """a place where things get put down. Written to asset.json, so the set designer knows"""
        a,b=s.world((x0,y0,z)),s.world((x1,y1,z)); s.tops.append([round(v,3) for v in(min(a.x,b.x),max(a.x,b.x),min(-a.y,-b.y),max(-a.y,-b.y),a.z)]+[kind])
    def flame(s,p,size=.05): q=s.world(p); s.flames.append([round(q.x,3),round(q.z,3),round(-q.y,3),size])
    def lathe(s,m,prof,c=(0,0,0),seg=20,size=.6,moss=0,damp=0,wob=.0,rnd=None):
        """thrown on a wheel: prof is [(radius, height)...] from the bottom up, outside then back down inside"""
        k=seg if s.pc else max(8,seg//2) if s.full else 7; c=V3(c)
        if s.pc and len(prof)>6:      # round the profile off between its points, keeping sharp lips sharp
            q=[]; n=len(prof)
            for i in range(n-1):
                p0,p1,p2,p3=prof[max(0,i-1)],prof[i],prof[i+1],prof[min(n-1,i+2)]; q.append(p1)
                if math.dist(p1,p2)>size*.055 and p1[0]>1e-5 and p2[0]>1e-5: q+=[tuple(.5*(2*p1[d]+(p2[d]-p0[d])*t+(2*p0[d]-5*p1[d]+4*p2[d]-p3[d])*t*t+(3*p1[d]-p0[d]-3*p2[d]+p3[d])*t**3) for d in(0,1)) for t in(.33,.67)]
            prof=q+[prof[-1]]
        P=[V3(p) for p in[(r,0,h) for r,h in prof]]; run=[0]; sd=s.off
        for a,b in zip(P,P[1:]): run.append(run[-1]+(b-a).length)
        n=len(prof)-1; idx=lambda v:min(n,int(round(v*n)))
        def fn(u,v): r,h=prof[idx(v)]; a=2*math.pi*u; r*=1+wob*math.sin(a*2+sd)+wob*.6*math.sin(a*3+sd*2); return c+V3((r*math.cos(a),r*math.sin(a),h))
        R=max(r for r,h in prof); V=[fn(i/k,j/n) for j in range(n+1) for i in range(k+1)]; F=[];U=[]; W=k+1; o=s.r.random(2)
        for j in range(n):
            for i in range(k): f=(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i); F.append(f); U+=[(o[0]+2*math.pi*R*(q%W)/k/size,o[1]+run[q//W]/size) for q in f]
        s.add(m,V,F,U,rnd,moss,damp)
    def tube(s,m,path,w,t,side=(0,1,0),size=.5,seg=8):
        """a bent strap or handle in one skin: w across, t thick"""
        P=[V3(p) for p in path]; n=len(P)-1; k=seg if s.pc else 5; sd=V3(side); f=lambda a,b:(lambda i:(lambda d:P[i]+sd*(math.cos(a*6.2832)*w/2)+d.cross(sd).normalized()*(math.sin(a*6.2832)*t/2))((P[min(n,i+1)]-P[max(0,i-1)]).normalized()))(int(round(b*n))); L=sum((b-a).length for a,b in zip(P,P[1:])); s.sheet(m,f,k,n,size,span=(2*(w+t),L))
    def warp(s,f):
        """bends the whole thing after it is built, the same way in every version, so what you touch still fits what you see"""
        for G in s.g.values(): G['V']=[tuple(f(V3(v))) for v in G['V']]
        for L in(s.lit,s.smoke,s.hooks,s.doors):
            for q in L: p=f(V3((q[0],-q[2],q[1]))); q[:]=[round(p.x,2),round(p.z,2),round(-p.y,2)]
    def add(s,m,V,F,U,rnd=None,moss=0,damp=0,sky=1.,N=None):
        if s.M: V=[s.M@V3(v) for v in V]; N=None if N is None else [s.M.to_3x3()@V3(n) for n in N]
        if s.pc: k_=(m,s.deep>0); s.area[k_]=s.area.get(k_,0.)+sum(_tri(V[f[0]],V[f[i]],V[f[i+1]]) for f in F for i in range(1,len(f)-1))
        G=s.g.setdefault(m,dict(V=[],F=[],U=[],R=[],M=[],D=[],A=[],N=[])); b=len(G['V']); G['V']+=[tuple(v) for v in V]; G['F']+=[tuple(b+i for i in f) for f in F]; G['U']+=U; k=min(1,max(0,(s.r.random()*.8+.1 if s.tone else s.r.random())+s.tone)) if rnd is None else rnd; G['R']+=[k]*len(V); G['M']+=[moss]*len(V) if np.isscalar(moss) else list(moss); G['D']+=[damp]*len(V) if np.isscalar(damp) else list(damp); G['A']+=[sky]*len(V) if np.isscalar(sky) else list(sky)
        if N is not None: G['N']+=[tuple(n) for n in N]
    def spray(s,m,a,d,up,L,cell,wide=1.,sag=0.,fold=.25,n=2,out=None,sky=1.,rnd=None):
        """a cut-out spray of leaves (materials/leaf-*): grows from a towards d, its flat side facing up. cell: which of the four on the sheet.
        out: the way the whole crown faces here, so a thousand flat cards light like one soft mass. sky: how much sky reaches it"""
        a,d=V3(a),V3(d).normalized(); x=d.cross(V3(up)); x=x if x.length>1e-4 else d.orthogonal(); x.normalize(); u=x.cross(d); W=L*wide/2; u0,v0=(cell%2)*.5,.5-(cell//2)*.5; V=[];U=[];F=[];q=a.copy(); w=3 if fold else 2; e=d.copy()
        for i in range(n+1):
            t=i/n
            if i: e=(e+V3((0,0,-sag/n))).normalized(); q=q+e*L/n
            for j in range(w): k=j/(w-1)*2-1; V.append(q+x*W*k+(-u*W*fold*abs(k) if fold else V3())); U.append((u0+.5*j/(w-1),v0+.5*t))
        for i in range(n):
            for j in range(w-1): b=i*w+j; F.append((b,b+1,b+w+1,b+w))
        o=(u*.8+V3(out)).normalized() if out is not None else u; s.add(m,V,F,[U[i] for f in F for i in f],rnd,sky=sky,N=[o]*len(V))
    def cloth(s,m,K,at=(0,0,0),size=.6,light=.35,rnd=None):
        """a fall from soft.py, set down here. The lighter versions are the same fall with fewer points"""
        from forge import soft; n=sum(len(f)-2 for f in K[1]); V,F,U=soft.thin(K,n if s.pc else max(120,int(n*light)) if s.full else 220); s.add(m,[V3(v)+V3(at) for v in V],F,[(u/size,w/size) for u,w in U],rnd)
    def j(s,a): return (s.r.random()-.5)*2*a
    def strip(s,m):   # one board out of the picture
        n,o,sz=PLANKS.get(m,(1,0,1.)); k=s.r.integers(n); return 1-(o+(k+.10)/n),1-(o+(k+.90)/n),sz,s.r.random()
    def stick(s,a,b,w,h,m='timber/weathered',up=(0,0,1),ch=.014,warp=.006,segs=2,moss=0,damp=0,ends=True,taper=1):
        """a plain squared stick from a to b. beam (form.py) calls this for thin things and for the plain versions"""
        a,b=V3(a),V3(b); d=(b-a); L=d.length; d.normalize(); u=V3(up); x=u.cross(d)
        if x.length<1e-4: x=V3((1,0,0)).cross(d)
        x.normalize(); y=d.cross(x); n=segs if s.pc else 1; c=ch if s.pc else 0; v0,v1,sz,o=s.strip(m); P=[]
        for i in range(n+1):
            t=i/n; k=1+(taper-1)*t; X,Y=w/2*k,h/2*k; q=a.lerp(b,t)+(x*s.j(warp)+y*s.j(warp) if s.pc and 0<t<1 else V3())
            P.append([q+x*p+y*z for p,z in ([(-X+c,-Y),(X-c,-Y),(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c)] if c else [(-X,-Y),(X,-Y),(X,Y),(-X,Y)])])
        k=len(P[0]); V=[];F=[];U=[]
        per=[0]; 
        for i in range(k): per.append(per[-1]+(P[0][(i+1)%k]-P[0][i]).length)
        for i in range(n):
            for q in range(k): e=(q+1)%k; i0=len(V); V+=[P[i][q],P[i][e],P[i+1][e],P[i+1][q]]; F.append((i0,i0+1,i0+2,i0+3)); A=o+L*i/n/sz; B=o+L*(i+1)/n/sz; ka=(q%2)*.12*(v1-v0); kb=ka+(v1-v0-ka)*min(1,(per[q+1]-per[q])/max(w,h)); U+=[(A,v0+ka),(A,v0+kb),(B,v0+kb),(B,v0+ka)]      # the whole width of a board across each face: one line of it, stretched, looked like combed hair
        if ends:
            for R,fl in((P[0],1),(P[-1],0)): i0=len(V); V+=R; f=tuple(i0+i for i in range(k)); F.append(f[::-1] if fl else f); U+=[(o+.02*math.cos(i),v0+(v1-v0)*(.5+.4*math.sin(i*6.28/k))) for i in range(k)]
        s.add(m,V,F,U,moss=moss,damp=damp)
    def sheet(s,m,fn,nu,nv,size,moss=None,damp=None,flip=False,rnd=None,uvs=None,span=None):
        """a surface: fn(u,v) gives a point. The picture is laid on in metres. span: how far round and how far up it is, for closed lumps whose edges meet"""
        P=[[V3(fn(i/nu,j/nv)) for i in range(nu+1)] for j in range(nv+1)]; V=[p for r in P for p in r]; du=(P[0][-1]-P[0][0]).length; dv=(P[-1][0]-P[0][0]).length; du,dv=span or(du,dv); o=s.r.random(2) if uvs is None else uvs; W=nu+1; F=[];U=[]
        for j in range(nv):
            for i in range(nu): f=(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i); f=f[::-1] if flip else f; F.append(f); U+=[(o[0]+du*(q%W)/nu/size,o[1]+dv*(q//W)/nv/size) for q in f]
        g=lambda f_:0 if f_ is None else [f_(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; s.add(m,V,F,U,rnd,g(moss),g(damp))
    def block(s,c,dx,dy,dz,m='stone/slates',size=2.5,rough=.02,rot=0,k=3,moss=0,damp=0):
        """a lump of dressed stone, corners knocked about"""
        if s.pc and m in FACES: g=s.own(); return s.slab(c,dx,dy,dz,FACES[m][int(g.random()*len(FACES[m]))],rot=rot,tip=.05,moss=moss,damp=damp)      # one stone is one stone, not a picture of a wall
        n=k if s.pc else 1; c=V3(c); R=Matrix.Rotation(rot,3,'Z'); sd=s.r.random()*90
        def pt(p): q=V3((p[0]*dx/2,p[1]*dy/2,p[2]*dz/2)); f=1-.10*sum(abs(a)>.99 for a in p)/3 if s.pc else 1; q=q*f if s.pc else q; return c+R@(q+(noise.noise_vector(q*3.1+V3((sd,0,0)))*rough if s.pc else V3()))
        for ax in range(3):
            for sg in(-1,1):
                def fn(u,v,ax=ax,sg=sg): p=[0,0,0]; p[ax]=sg; p[(ax+1)%3]=(u*2-1)*sg; p[(ax+2)%3]=v*2-1; return pt(p)
                s.sheet(m,fn,n,n,size,(lambda u,v:moss) if moss else None,(lambda u,v:damp) if damp else None)
for k_,u_ in dict(beam='form/beam',masonry='form/stonework',slab='form/slab',flags='form/flagstones',cloth='form/cloth',lathe='form/turned',tube='form/strap',spray='form/leaf-spray').items(): setattr(S,k_,mark(u_,getattr(S,k_)))
def split(L,step): n=max(1,round(L/step)); return [i/n*L for i in range(n+1)]
TWO=('leaf','glass','bark/twig','straw/loose','food/fish')
def right_way(s):
    """turns every face to look outwards, and gives a back to any thin sheet that can be seen from both sides. Backs are not drawn, so without this you look straight through. Works by asking each face which of its sides can see out"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    V=[];T=[];W=[];c=0; ks=list(s.g)
    for k in ks:
        G=s.g[k]; V.append(np.array(G['V'],float).reshape(-1,3)); [(T.append((c+f[0],c+f[i],c+f[i+1])),W.append((ks.index(k),j))) for j,f in enumerate(G['F']) for i in range(1,len(f)-1)]; c+=len(G['V'])
    if not T: return
    V=np.vstack(V); T=np.array(T); W=np.array(W); lo,hi=V[:,2].min(),V[:,2].max(); g=0. if lo<-.02 and hi>.1 else lo-.002; X=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); a=np.linalg.norm(X,axis=1); N=X/np.maximum(a,1e-14)[:,None]; r=np.random.default_rng(5); b=len(V); q=400.
    ray=RayMeshIntersector(trimesh.Trimesh(np.vstack([V,[(-q,-q,g),(q,-q,g),(q,q,g),(-q,q,g)]]),np.vstack([T,[(b,b+1,b+2),(b,b+2,b+3)]]),process=False)); C=V[T].mean(1); see=np.zeros((2,len(T)))
    for i in range(36):
        w=r.dirichlet((2,2,2),len(T)); p=(V[T]*w[:,:,None]).sum(1); d=r.normal(size=(len(T),3)); d/=np.linalg.norm(d,axis=1,keepdims=True)
        for j,sg in enumerate((1,-1)): e=d+N*sg*1.05; e/=np.linalg.norm(e,axis=1,keepdims=True); see[j]+=~ray.intersects_any(p+N*sg*.0015,e)
    see/=36; under=(C[:,2]<g+.004)|(a<1e-10); flip={};dbl={}
    for t in np.where(~under&(see[1]>.02))[0]: (flip if see[0][t]<=.03 and see[1][t]>.14 else dbl).setdefault(tuple(W[t]),0)
    n=[0,0]
    for ki,k in enumerate(ks):
        if k.startswith(TWO): continue
        G=s.g[k]; P=[tuple(round(x*2000) for x in v) for v in G['V']]; seen={}
        way=lambda f:(lambda q:(lambda k:tuple(q[k:]+q[:k]))(q.index(min(q))))([P[i] for i in f])
        for f in G['F']: seen.setdefault(tuple(sorted(P[i] for i in f)),set()).add(way(f))
        F=[];U=[];at=0; own=bool(G['N']); nv=len(G['V'])
        for j,f in enumerate(G['F']):
            u=G['U'][at:at+len(f)]; at+=len(f); once=len(seen[tuple(sorted(P[i] for i in f))])==1
            if (ki,j) in flip and (ki,j) not in dbl and once: F.append(f[::-1]); U+=u[::-1]; n[0]+=1; [G['N'].__setitem__(i,tuple(-x for x in G['N'][i])) for i in f] if own and len(G['N'])==nv else 0; continue
            F.append(f); U+=u
            if (ki,j) in dbl and once:
                o=len(G['V']); L=len(G['N'])==len(G['V']) and own; [G[z].append(G[z][i]) for i in f for z in 'VRMDA']; [G['N'].append(tuple(-x for x in G['N'][i])) for i in f] if L else 0; F.append((o,)+tuple(o+i for i in range(1,len(f)))[::-1]); U+=u[:1]+u[1:][::-1]; n[1]+=1      # starts at the same corner, so it splits into the same triangles
        G['F'],G['U']=F,U
    if n[0]+n[1]: print('  turned the right way out',n[0],' given a back',n[1],flush=True)
def head_limit(size):
    """the most triangles a headset version may have, by how long the thing is. A Quest 2 draws about half a million in all"""
    L=json.load(open(ROOT+'forge/budget.json'))['headset']; return next(n for m,n in L if max(abs(v) for v in size)<=m)
def grime(O):
    """where dirt gathers out of doors, 0 to 1 for each point: splashed up from the ground, and run down below sills, eaves and anything else that sticks out. Matt, 25 December 2026: the barn was a little too clean"""
    V=[];F=[];Z=[]
    for m,o in O.items():
        if m.startswith(('glass','leaf','straw')): continue
        b=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    if not V or max(v.z for v in V)<1.5: return {}
    T=BVHTree.FromPolygons(V,F,epsilon=0); up=V3((0,0,1)); G={}
    for m,o in O.items():
        me=o.data; A=np.zeros(len(me.vertices),np.float32)
        if m.startswith(('stone','plaster','timber','brick')):
            for i,v in enumerate(me.vertices):
                n=v.normal; z=max(0,v.co.z); a=.95*math.exp(-z/.42)
                if abs(n.z)<.55:
                    f=V3((n.x,n.y,0)).normalized(); d=T.ray_cast(v.co+f*.055+up*.01,up,1.15)[3]
                    if d is not None: a=max(a,.66*(1-d/1.15))
                A[i]=a
        G[m]=A
    return G
def objects(s,tag=''):
    O={}
    for m,G in s.g.items():
        me=bpy.data.meshes.new(tag+m); me.from_pydata(G['V'],[],G['F']); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(G['U'],np.float32).ravel()); c=me.color_attributes.new('wear','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.stack([G['A'],G['R'],G['M'],G['D']],1).astype(np.float32).ravel())
        o=bpy.data.objects.new(tag+m,me); bpy.context.collection.objects.link(o); O[m]=o
        if len(G['N'])==len(G['V']): [setattr(p,'use_smooth',True) for p in me.polygons]; me.normals_split_custom_set_from_vertices(G['N'])
    return O
def smooth(O,ang=40):
    for m,o in O.items():
        if m.startswith('leaf'): continue
        me=o.data; b=bmesh.new(); b.from_mesh(me); L=b.verts.layers.float_color['wear']; b.to_mesh(me); b.free()
        soft=m.startswith(('clay','wax','food','straw','bark','ground','plaster','mud','cloth')); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
        if not soft and not me.has_custom_normals: me.set_sharp_from_angle(angle=math.radians(55 if m.startswith('stone') else 42))
def soften(O,ang=44):
    """rounds the light without adding a point: every corner takes the average of the faces that meet there within ang degrees. Works on loose faces, thin sheets and pieces that touch"""
    lim=math.cos(math.radians(ang))
    for m,o in O.items():
        if m.startswith(('glass','leaf','paint')): continue
        me=o.data; me.calc_loop_triangles(); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); fn=np.empty(len(me.polygons)*3,np.float32); me.polygons.foreach_get('normal',fn); fn=fn.reshape(-1,3); ar=np.empty(len(me.polygons),np.float32); me.polygons.foreach_get('area',ar); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); lp=np.empty(len(me.loops),np.int32)
        for p in me.polygons: lp[p.loop_start:p.loop_start+p.loop_total]=p.index
        _,key=np.unique(np.round(P[lv]*2500).astype(np.int64),axis=0,return_inverse=True); key=key.ravel(); od=np.argsort(key,kind='stable'); cu=np.flatnonzero(np.r_[True,np.diff(key[od])>0,True]); N=fn[lp].copy()
        for a,b in zip(cu,cu[1:]):
            if b-a<2: continue
            L=od[a:b]; F=lp[L]; n=fn[F]; w=(n@n.T>lim)*np.sqrt(ar[F])[None,:]; q=w@n; l=np.linalg.norm(q,axis=1,keepdims=True); N[L]=np.where(l>1e-9,q/np.maximum(l,1e-9),n)
        for p in me.polygons: p.use_smooth=True
        me.normals_split_custom_set([tuple(x) for x in N.tolist()])
def shade(O,rays=40,far=2.6,seed=3,ground=True):
    """how much sky each point can see: it darkens the corners. Worked out by looking out in many directions"""
    V=[];F=[]
    for m,o in O.items():
        if m.startswith(('glass','leaf')): continue      # leaves let light by: a recipe says how much with sky
        b=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    if ground: b=len(V); V+=[V3((-90,-90,-.02)),V3((90,-90,-.02)),V3((90,90,-.02)),V3((-90,90,-.02))]; F.append((b,b+1,b+2,b+3))
    T=BVHTree.FromPolygons(V,F,epsilon=0); r=np.random.default_rng(seed); D=r.normal(size=(rays,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); D=[V3(d) for d in D]
    for m,o in O.items():
        if m.startswith('leaf'): continue
        me=o.data; N=[v.normal.copy() for v in me.vertices]; A=np.empty(len(me.vertices)); cache={}
        for i,v in enumerate(me.vertices):
            n=N[i]; key=(round(v.co.x,2),round(v.co.y,2),round(v.co.z,2),round(n.x,1),round(n.y,1),round(n.z,1)); a=cache.get(key)
            if a is None:
                p=v.co+n*.012; t=h=0.
                for d in D:
                    c=d.dot(n)
                    if c<.08: continue
                    t+=c; q=T.ray_cast(p,d,far)[3]
                    if q is not None: h+=c*(1-(q/far)**.6)
                a=cache[key]=1-h/max(t,1e-6)
            A[i]=a
        c=me.color_attributes['wear']; w=np.empty(len(A)*4,np.float32); c.data.foreach_get('color',w); w=w.reshape(-1,4); w[:,0]=np.clip(A*w[:,0],.06,1); c.data.foreach_set('color',w.ravel())
def tris(O): return {m:sum(len(p.vertices)-2 for p in o.data.polygons) for m,o in O.items()}
def export(O,path):
    """our own plain writer: points, normals, picture coordinates in metres and the four wear values, one mesh per material"""
    from recipes_glb import glb; M={}
    for m,o in O.items():
        me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); L=np.empty(n*3,np.int32); me.loop_triangles.foreach_get('loops',L); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); U=np.empty(len(me.loops)*2,np.float32); me.uv_layers['UVMap'].data.foreach_get('uv',U); U=U.reshape(-1,2); W=np.empty(len(me.vertices)*4,np.float32); me.color_attributes['wear'].data.foreach_get('color',W); W=W.reshape(-1,4)
        K=np.concatenate([P[vi],np.round(N,2),np.round(U,4),np.round(W[vi],2)],1); K=np.round(K,4); q,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); v=vi[ix]; p=P[v][:,[0,2,1]]*[1,1,-1]; nr=N[ix][:,[0,2,1]]*[1,1,-1]; M[m]=dict(p=p.astype(np.float32),n=np.clip(np.round(nr*127),-127,127).astype(np.int8),u=U[ix].astype(np.float32),w=np.clip(W[v]*255+.5,0,255).astype(np.uint8),i=inv.ravel()[L])
    return glb(path,M)
def stray(A,B,n=6000,seed=1):
    """how far the hit shape strays from the real surface, both ways, in millimetres"""
    def soup(O,skip=('glass','bark/twig','leaf','straw/loose','pc:glass','pc:bark/twig','pc:leaf','pc:straw/loose')):   # twigs bend out of the way: nothing under about 25 mm is solid
        V=[];F=[]
        for m,o in O.items():
            if m.startswith(skip): continue
            b=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
        return V,F
    def pts(V,F,k,tree):
        r=np.random.default_rng(seed); T=[(f[0],f[i],f[i+1]) for f in F for i in range(1,len(f)-1)]; P=np.array(V); T=np.array(T); X=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); a=np.linalg.norm(X,axis=1); q=r.choice(len(T),k*2,p=a/a.sum()); u=r.random((k*2,2)); f=u.sum(1)>1; u[f]=1-u[f]; A_,B_,C_=P[T[q,0]],P[T[q,1]],P[T[q,2]]; O=A_+(B_-A_)*u[:,:1]+(C_-A_)*u[:,1:]; N=X[q]/np.maximum(a[q],1e-12)[:,None]; D=r.normal(size=(k*2,8,3)); D/=np.linalg.norm(D,axis=2,keepdims=True); D=D+N[:,None]*1.05; D/=np.linalg.norm(D,axis=2,keepdims=True); got=[]
        for o,n,ds in zip(O,N,D):      # only what somebody could reach: the backs of stones inside a wall, and what is under the ground, touch nobody
            if o[2]<-.01: continue
            if sum(o[2]+d[2]*.9>-.02 and tree.ray_cast(V3(o+n*.004),V3(d),.9)[0] is None for d in ds)>1: got.append(o)
            if len(got)>=k: break
        return np.array(got) if len(got)>50 else O[:k]
    a,b=soup(A),soup(B); Ta,Tb=BVHTree.FromPolygons(*a),BVHTree.FromPolygons(*b); PA=pts(*a,n,Ta); d=np.array([Tb.find_nearest(V3(p))[3] for p in PA])*1000; e=np.array([Ta.find_nearest(V3(p))[3] for p in pts(*b,n,Tb)])*1000
    if os.environ.get('WHY'): P=PA; [print('   off by',int(d[i]),'mm at',np.round(P[i],2)) for i in np.argsort(-d)[:12]]
    return dict(typical=round(float(np.median(d)),1),most=round(float(np.percentile(d,95)),1),worst=round(float(d.max()),1),false_most=round(float(np.percentile(e,95)),1))
JUDGED=('stone','timber','roof','iron','plaster','clay','rope','cloth')      # surfaces somebody makes. What grows, lies or is eaten is let off
def layers(s):
    """what the pyramid has to say about a built piece: which forms, parts and finishes it used, and how much of what was made (by area) came from them"""
    a=b=0.
    for (m,sh),x in s.area.items():
        if m.startswith(JUDGED): a+=x; b+=x*sh
    fin=[f for f,k in(('finish/moss','M'),('finish/damp','D')) if any(max(G[k],default=0)>.05 for G in s.g.values())]
    return dict(uses=sorted(set(s.used))+fin,shared=round(100*b/a) if a>.0005 else None)
def nearest(s):
    """a part may wear a surface only a game has. On the shelf it takes the nearest one we do have. Anything else the kit does not know is a fault"""
    from forge.bench import shelve; K=json.load(open(ROOT+'kit.json'))['matter']; has=lambda m:m.startswith(('glass/','bark/twig')) or m.split('/',1)[1] in K.get(m.split('/')[0],{}).get('looks',{}); shelve(s,[m for m in s.g if not has(m)]); return [m for m in s.g if not has(m)]
def run(recipe,id_,seed=1,**kw):
    R=import_module('forge.assets.'+recipe.replace('-','_')); D=ROOT+f'things/{id_}/'; os.makedirs(D,exist_ok=True); out={}; T0=time.time(); keep={}
    soft=getattr(R,'SOFT',False); hs=None      # a soft thing bends out of the way, so it has no hit shape
    for t in('pc','headset','far') if soft else('pc','headset','far','hit'):
        fresh(); s=S(t,seed); R.build(s,**kw); odd=nearest(s); right_way(s); O=objects(s); smooth(O); getattr(R,'ROUND',0) and t!='hit' and soften(O,R.ROUND)
        if t=='pc': lay_=layers(s); keep=dict(g=s.g,lit=s.lit,smoke=s.smoke,hooks=s.hooks,x={k:v for k,v in(('tops',s.tops),('flames',s.flames),('room',s.room),('home',getattr(s,'home',None)),('doors',s.doors)) if v})
        if t!='hit':
            shade(O,rays=40 if t=='pc' else 32)
            if getattr(R,'GRIME',1):
                Gr=grime(O); t=='pc' and Gr and lay_['uses'].append('finish/grime')
                for m_,g_ in Gr.items(): c_=O[m_].data.color_attributes['wear']; w_=np.empty(len(g_)*4,np.float32); c_.data.foreach_get('color',w_); w_=w_.reshape(-1,4); w_[:,3]=np.maximum(w_[:,3],g_*.8); c_.data.foreach_set('color',w_.ravel())
        if t=='hit': s2=S('pc',seed); s2.g=keep['g']; A=objects(s2,'pc:'); hs=stray({k:v for k,v in A.items()},O)
        n=tris(O); mb=export(O,D+t+'.glb'); out[t]=dict(triangles=sum(n.values()),pieces=len(n),mb=mb); print(id_,t,sum(n.values()),n,round(time.time()-T0),'s',flush=True)
        if t=='pc': P=np.array([v for g in s.g.values() for v in g['V']]); size=[round(float(x),2) for x in np.ptp(P,axis=0)[[0,2,1]]]
    faults=[m for m,b in(('hit shape strays',hs and(hs['most']>70 or hs['worst']>900)),('hit shape has extra bulk',hs and hs['false_most']>80),('too heavy for a PC',out['pc']['triangles']>210000),('too heavy for a headset',out['headset']['triangles']>head_limit(size)),('wears a surface the kit does not have: '+', '.join(odd),odd),('nothing there',out['pc']['triangles']<50),('stands in the wrong place',abs(size[0])>40 or size[1]>45)) if b]
    if faults: print(id_,'NEEDS A LOOK:',faults,flush=True)
    json.dump(dict(id=id_,kind='structure',state='needs a look' if faults else 'new',faults=faults,recipe=recipe,seed=seed,options=kw,size=size,tiers=out,**(dict(soft=True) if soft else dict(hit_strays_mm=hs)),matter=sorted(keep['g']),**lay_,**keep['x'],lit=keep['lit'],smoke=keep['smoke'],**(dict(hooks=keep['hooks']) if keep['hooks'] else {})),open(D+'asset.json','w'),indent=1); print(id_,'hit strays (mm)',hs,flush=True); return out
if __name__=='__main__':
    a=sys.argv[1:]; run(a[0],a[1],int(a[2]) if len(a)>2 and '=' not in a[2] else 1,**{k:(float(v) if v.replace('.','',1).replace('-','',1).isdigit() else v) for k,v in(x.split('=') for x in a if '=' in x)})
