"""What grows, and what is cut from it: limbs, twigs, leaves, moss, turf, straw, logs."""
from forge.bench import *; from forge.bench.wright import SIZE
PT='mud/turf'; SR='straw/loose'; TL,TW,TH=.30,.135,.105      # a dried turf, long, wide and thick
SIZE.update({PT:1.,'roof/thatch':5.,'ground/forest':2.35})
@part('moss-curtain','hanging moss','Hanging moss','a curtain of hanging moss along any line',['beard'],['moss', 'forest'])
def curtain(s,P,r,full=1.,floor=0.,long=1.):
    """hangs moss under a limb. P: (point, thickness) along it"""
    if s.t=='hit': return      # it is soft: you walk through it
    step={'master':.16,'pc':.125,'headset':.24,'far':.62}[s.t]/max(.2,full); big={'master':1.,'pc':1.,'headset':1.15,'far':1.5}[s.t]; n_,fold=(4,.22) if s.t in('master','pc') else(2,0) if s.t=='headset' else(1,0); t=step*r.random(); run=0.; ph=r.random()*50
    for (a,ra),(b,rb) in zip(P,P[1:]):
        l=(b-a).length; d=(b-a).normalized()
        while t<run+l:
            q=(t-run)/l; p=a.lerp(b,q); th=ra+(rb-ra)*q; g=noise.noise(V3((ph,t*.9,3.3))); t+=step*(.6+.8*r.random())
            if g<-.17: continue      # it comes in clumps, with bare wood between
            L=long*(.35+1.0*r.random()**1.5)*(.85+1.3*max(0,g)); L=min(L,p.z-floor-.05)*1.
            if L<.18: continue
            x=(d+V3(r.normal(size=3))*V3((.30,.30,.05))).normalized(); x.z=max(-1.1,min(1.1,x.z)); W=min(.62,.42+.30*L)*big*(.8+.4*r.random())/2; W*=1-.45*abs(d.z)      # the top edge lies along the bough, whichever way it slopes
            top=p+V3((r.normal()*th*.15,r.normal()*th*.15,-th*.50+(r.random()-.6)*.05)); cell=int(r.integers(4)); u0,v0=(cell%2)*.5,.5-(cell//2)*.5; nrm=x.cross(V3((0,0,1))).normalized(); bow=r.normal()*.10*L; V=[];U=[];F=[]
            for i in range(n_+1):
                k=i/n_
                for j in range(3 if fold else 2): e=j/(2 if fold else 1)*2-1; V.append(top+V3((x.x*W*e,x.y*W*e,x.z*W*e*(1-.6*k)-L*k))+nrm*(bow*k*k+(W*fold*abs(e)*(1 if cell%2 else -1) if fold else 0))); U.append((u0+.25*(e+1),v0+.5*k))
            w_=3 if fold else 2
            for i in range(n_):
                for j in range(w_-1): b0=i*w_+j; F.append((b0,b0+1,b0+w_+1,b0+w_))
            s.add('leaf/beard',V,F,[U[i] for f in F for i in f],float(r.random()),sky=float(np.clip(.55+.3*r.random(),.1,1))*(.55 if s.t=='far' else 1),N=[(nrm*.22+V3((0,0,.6))).normalized()]*len(V))
        run+=l
def skin(P,sides,flute,seed,fl=1):   # rings round a limb, with cords running up it
    V=[];F=[]; pr=None
    for i,(q,r) in enumerate(P):
        d=(P[min(len(P)-1,i+1)][0]-P[max(0,i-1)][0]).normalized(); x=(pr-d*pr.dot(d)) if pr else d.orthogonal(); x.normalize(); pr=x; y=d.cross(x)
        for j in range(sides): a=6.2832*j/sides; c=1+flute*fl*(1.6*abs(noise.noise(V3((math.cos(a)*2.6,math.sin(a)*2.6,i*.13+seed))))-.35+.5*noise.noise(V3((math.cos(a)*6,math.sin(a)*6,i*.10+seed)))); V.append(q+(x*math.cos(a)+y*math.sin(a))*max(.004,r*c))
    n=len(P)
    for i in range(n-1):
        for j in range(sides): F.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    F+=[tuple(range(sides))[::-1],tuple((n-1)*sides+j for j in range(sides))]; return V,F
def dense(P,k): return [(P[i][0].lerp(P[i+1][0],t),P[i][1]+(P[i+1][1]-P[i][1])*t) for i in range(len(P)-1) for t in[q/k for q in range(k)]]+[P[-1]]
@part('limbs-fused','fused limbs','Fused limbs','trunk, roots and limbs melted into one skin of bark',['trunk', 'branch', 'root'],['tree', 'bark'])
def fuse(s,L,k,seed,vx,want,bark='bark/oak',bv=2.):
    """melts limbs into one skin and lays the bark along each. vx: how fine, in metres. want: triangles for each version. Other recipes use it too (root_arch.py)"""
    V=[];F=[]; big=max(P[0][1] for P in L); q=dict(master=1,pc=1,headset=.6,far=.4,hit=.7)[s.t]
    for i,P in enumerate(L): D=dense(P,3 if P[0][1]>big*.3 else 2); v,f=skin(D,max(6,int((40 if P[0][1]>big*.3 else 14)*q)),k['flute'],seed+i*3.1,min(1,P[0][1]/big*1.5)); b=len(V); V+=v; F+=[tuple(b+a for a in g) for g in f]
    me=bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in V],[],F); o=bpy.data.objects.new('t',me); bpy.context.collection.objects.link(o); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vx*dict(master=.8,pc=1,headset=1.5,far=2.2,hit=1.1)[s.t]; sm=o.modifiers.new('s','SMOOTH'); sm.factor=.45; sm.iterations=2
    dg=bpy.context.evaluated_depsgraph_get(); n0=sum(len(p.vertices)-2 for p in o.evaluated_get(dg).to_mesh().polygons); want_=want[s.t]
    d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,want_/n0); dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o,do_unlink=True)
    # lay the bark along each limb: find which limb each face belongs to
    A=[];B=[];R=[];S0=[];X=[]
    for P in L:
        run=0; pr=None
        for (a,ra),(b,rb) in zip(P,P[1:]): d_=(b-a).normalized(); x=(pr-d_*pr.dot(d_)) if pr else d_.orthogonal(); x.normalize(); pr=x; A.append(a);B.append(b);R.append((ra,rb));S0.append(run);X.append(x.copy()); run+=(b-a).length
    A,B,R,S0,X=[np.array([tuple(v) if hasattr(v,'x') else v for v in q_],np.float32) for q_ in(A,B,R,S0,X)]; AB=B-A; L2=(AB**2).sum(1); C=np.array([tuple(p.center) for p in m2.polygons],np.float32); best=np.empty(len(C),np.int32)
    for i in range(0,len(C),4000): c=C[i:i+4000,None]-A[None]; t=np.clip((c*AB[None]).sum(2)/L2,0,1); dd=np.linalg.norm(c-t[...,None]*AB[None],axis=2)-(R[:,0]+(R[:,1]-R[:,0])*t); best[i:i+4000]=dd.argmin(1)
    Vv=np.array([tuple(v.co) for v in m2.vertices],np.float32); Nn=np.array([tuple(v.normal) for v in m2.vertices],np.float32); ax=AB/np.sqrt(L2)[:,None]; Yy=np.cross(ax,X); FF=[tuple(p.vertices) for p in m2.polygons]; U=[]
    for f,b in zip(FF,best): p=Vv[list(f)]-A[b]; al=p@ax[b]; th=np.abs(np.arctan2(p@Yy[b],p@X[b])); rm=float(R[b].mean()); u=th*max(rm,.03); v=S0[b]+al; U+=[(float(a_)/1.0,float(b_)/bv) for a_,b_ in zip(u,v)]
    z=Vv[:,2]; nz=np.array([noise.noise(V3((*(p*1.3),))) + .5*noise.noise(V3((*(p*4.1),))) for p in Vv]); ms=np.clip((np.clip(Nn[:,2]*.75+.22,0,1)*1.25+.45*np.exp(-np.maximum(z,0)/1.6)+nz*.75-.42)*k['moss']*1.35,0,1); s.add(bark,[V3(p) for p in Vv.tolist()],FF,U,.5,list(ms),list(np.clip(np.exp(-np.maximum(z,0)/.7)*.8,0,1)))
@part('twigs','twigs','Twigs','fine twigs at the ends of limbs, with leaves if asked',['spray'],['tree'])
def twigs(s,L,T,k,kind,seed,leaf='',full=1.,low=1.6,per=7,fine=3):
    if s.t in('master','pc','headset'):    # twigs: too thin to fuse, too many to touch
        r=np.random.default_rng(seed+5); tw=list(T) if s.t!='headset' else T[::2]; ends=[P for P in L if P[-1][0].z>low]
        for P in ends+T if kind!='fir' else []:
            for i in range(dict(master=9,pc=per if kind=='oak' else 3,headset=2 if kind=='oak' else 1)[s.t]):
                j=int(r.integers(len(P)//2,len(P))); a,ra=P[j]; d_=(P[j][0]-P[j-1][0]).normalized(); w=V3(r.normal(size=3)); d_=(d_*.8+w*.42+V3((0,0,.12 if kind!='mast' else -.25))).normalized(); l=.35+.75*r.random(); Q=[(a.copy(),min(ra*.5,.010))]
                for h in range(4): d_=(d_+V3(r.normal(size=3))*.22).normalized(); Q.append((Q[-1][0]+d_*l/4,.010*(1-.2*h)*.62)); 
                tw.append(Q)
                if s.t!='headset' and not leaf:
                    for h in((1,2,3)[:fine] if kind=='oak' else (1,3)): e=(d_+V3(r.normal(size=3))*.65).normalized(); q0=Q[h][0]; tw.append([(q0,.0045),(q0+e*l*.22,.0032),(q0+(e+V3(r.normal(size=3))*.25).normalized()*l*.42,.0014)])
        for Q in tw:
            v,f=skin(Q,3 if s.t!='master' else 5,0,1); s.add('bark/twig',v,f,[(.2+.01*(i%4),i*.03) for g in f for i in g],r.random(),[max(0,min(1,.18*k['moss']+.2*(r.random()-.5)))]*len(v),sky=.42 if kind=='fir' else 1.)
        if leaf: leaves(s,tw[len(T) if s.t!='headset' else len(T[::2]):],seed,'leaf/'+leaf,full)
    if leaf and s.t=='far': leaves(s,[P for P in L+T if P[-1][0].z>low],seed,'leaf/'+leaf,full)
@part('leaves','leaves on twigs','Leaves on twigs','sprays of leaves hung along twigs',['foliage'],['tree', 'leaf'])
def leaves(s,tw,seed,m,full):
    """twigs of oak leaf on the ends of the branches, facing out and up as leaves do"""
    r=np.random.default_rng(seed+21); E=[P for P in tw if len(P)>3]; C=np.array([tuple(P[-1][0]) for P in E]); c=V3(C.mean(0)); c.z-=.12*np.ptp(C[:,2]); R=np.percentile(np.linalg.norm(C-np.array(c),axis=1),92); want_=dict(master=9000,pc=5000,headset=2000,far=640,hit=0)[s.t]*full; big=dict(master=1.,pc=1.,headset=1.45,far=2.35,hit=1)[s.t]; per=want_/len(E)
    for P in E:
        for i in range(int(per)+(r.random()<per%1)):
            t=.30+.70*r.random(); j=min(len(P)-2,int(t*(len(P)-1))); a=P[j][0].lerp(P[j+1][0],r.random()); d=(P[j+1][0]-P[j][0]).normalized(); o=(a-c)/R; rho=min(1,o.length); d=(d*.65+V3(r.normal(size=3))*.55+o*.45+V3((0,0,.05))).normalized(); up=V3(r.normal(size=3))*.42+V3((0,0,1))+o*.5; L=(.34+.20*r.random())*big; s.spray(m,a-d*.04,d,up,L,int(r.integers(4)),1.05,.35,.22 if s.t in('master','pc') else 0,1,o.normalized()*.9+V3((0,0,.35)),float(np.clip(.22+.66*rho**1.6+.16*o.z,.14,1))*(.5 if s.t=='far' else 1),float(r.random()))
@part('moss-on-limbs','moss under limbs','Moss under limbs','hanging moss under the limbs of a tree',['lichen'],['tree', 'moss'])
def bearded(s,L,k,seed,beard,floor=.9):
    if s.t!='hit':
        r=np.random.default_rng(seed+33)      # under the limbs that run out sideways, never up the trunk
        for P in L:
            run=[p for p in P if p[0].z>2.1]; out_=(P[-1][0]-P[0][0]).normalized()
            if len(run)>3 and abs(out_.z)<.93 and P[0][1]<k['r']*.95: curtain(s,run,r,beard,floor=floor)
@part('turf','cut turf','Cut turf','one spade-cut turf or peat, crumbled at the corners',['peat', 'sod'],['peat', 'ground'])
def turf(s,c,X,Y,Z,l=TL,w=TW,h=TH,rnd=None,damp=0,moss=0,seed=None,m=PT,rough=.013):
    """one turf: X runs along it, Y across, Z through. Spade-cut faces, crumbled corners, shrunk unevenly as it dried"""
    c=V3(c); sd=V3((s.r.random()*60 if seed is None else seed,0,0)); n=3 if s.pc else 1; g=[-1,-.72,.72,1] if s.pc else [-1,1]; rnd=s.r.random() if rnd is None else rnd; V=[];F=[];U=[]; o=s.r.random(2)
    def pt(p):
        e=sum(abs(a)>.99 for a in p); q=V3((p[0]*l/2,p[1]*w/2,p[2]*h/2))*(1-(.10 if e==3 else .045 if e==2 else 0)) if s.pc else V3((p[0]*l/2,p[1]*w/2,p[2]*h/2))*.97; q+=(noise.noise_vector(q*(9 if m==PT else 5)+sd)*rough if s.pc else V3()); q.z+=.012*math.cos(p[0]*1.6)*(1 if s.full else 0); return c+X*q.x+Y*q.y+Z*q.z
    for ax in range(3):
        for sg in(-1,1):
            b=len(V); D=(l,w,h); a1,a2=(ax+1)%3,(ax+2)%3
            for j in g:
                for i in g: p=[0,0,0]; p[ax]=sg; p[a1]=i*sg; p[a2]=j; V.append(pt(p))
            for j in range(n):
                for i in range(n): f=(b+j*(n+1)+i,b+j*(n+1)+i+1,b+(j+1)*(n+1)+i+1,b+(j+1)*(n+1)+i); F.append(f); U+=[(o[0]+g[(k-b)%(n+1)]*D[a1]/2+ax*.3,o[1]+g[(k-b)//(n+1)]*D[a2]/2) if a1==0 or a2!=0 else (o[0]+g[(k-b)//(n+1)]*D[a2]/2+ax*.3,o[1]+g[(k-b)%(n+1)]*D[a1]/2) for k in f]
    s.add(m,V,F,[(x/SIZE[m],y/SIZE[m]) for x,y in U],rnd,damp=damp,moss=moss)
@part('straw-loose','loose straw','Loose straw','loose stalks of straw, flattened and bent',['hay', 'litter'],['straw', 'ground'])
def straws(s,z,W,D,n,at=None):
    """loose stalks, flattened and bent once"""
    P=np.random.default_rng(s.seed*13+n)
    for i in range(n):
        q=P.random(8); x,y=((q[0]-.5)*W*1.05,(q[1]-.5)*D*1.05) if at is None else at(q); h=z(x,y); L=.10+.26*q[2]**1.5; a=q[3]*6.283; up=(q[4]-.15)*.55; d=V3((math.cos(a),math.sin(a),up)).normalized(); w=d.cross(V3((0,0,1))).normalized()*(.0035+.003*q[5])*(1 if s.pc else 1.7); c=V3((x,y,h+.05+.03*q[6])); m=c+d*L*.55; e=m+(d+V3((0,0,-.5*q[7]))).normalized()*L*.45
        V=[c-w,c+w,m+w,m-w,e+w*.6,e-w*.6]; F=[(0,1,2,3),(3,2,4,5)]; o=q[5]; U=[(o,o),(o+.01,o),(o+.01,o+L/2),(o,o+L/2),(o,o+L/2),(o+.01,o+L/2),(o+.01,o+L),(o,o+L)]; s.add(SR,V+V,F+[tuple(6+i for i in f[::-1]) for f in F],U+U[3::-1]+U[:3:-1],rnd=.1+.6*q[6],damp=.25+.6*(q[4]<.6))
@part('log','cut log','Cut log','a length of cut log with bark and clean ends',['firewood', 'pole'],['timber', 'bark'])
def log(s,a,b,R,sd,k,bark='bark/oak'):
    a,b=V3(a),V3(b); d=(b-a).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); L=(b-a).length; V=[];U=[]; q=s.p.random(k+2)
    P=[(x*math.cos(2*math.pi*(i+q[k])/k)+y*math.sin(2*math.pi*(i+q[k])/k))*R*(.82+.32*q[i]) for i in range(k)]; V=[a+p for p in P]+[b+p for p in P]; F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    for i in range(k): U+=[(i*R*.8+sd,sd),((i+1)*R*.8+sd,sd),((i+1)*R*.8+sd,sd+L),(i*R*.8+sd,sd+L)]
    s.add(bark,V,F,U,damp=.2,moss=.35*s.mo*max(0,s.r.random()-.3)); 
    for c,fl in((P,1),(P,0)): o=a if fl else b; f=tuple(range(k)); s.add('timber/brown',[o+p for p in c],[f[::-1] if fl else f],[((p.dot(x))/.9+sd,(p.dot(y))/.9+sd) for p in (c[::-1] if fl else c)])
@part('greens','kitchen plant','Garden greens','a plant from a winter kitchen garden: a cabbage, a stalk of kale, a leek, the stump of one that has been cut, or a wild dock',['cabbage','kale','leek','vegetable'],['garden','food','plant'])
def greens(s,c,kind='cabbage',size=1.,old=.3):
    """kind: cabbage | kale | leek | stump | dock. size 1 is a good one. old: how many of its outer leaves have gone yellow. Leaves bend, so there is nothing here for the touch shape but a cabbage's heart"""
    r=s.own(); c=V3(c); nu,nv=(4,6) if s.pc else (2,3) if s.full else (1,2); Z=V3((0,0,1)); a0=r.random()*6.283
    def leaf(p,az,L,wide,rise,drop,cup,cell,ruf=.02,sky=.8):
        """one leaf from p towards az: leaves the stalk at rise (radians up), turns down by drop along its length, its sides lifted by cup"""
        o=V3((math.cos(az),math.sin(az),0)); w=V3((-o.y,o.x,0)); u0,v0=(cell%2)*.5,.5-(cell//2)*.5; q=V3(p); A=rise; V=[];U=[];N=[]; sd=r.random()*50; tw=(r.random()-.5)*.5
        for j in range(nv+1):
            t=j/nv; d=o*math.cos(A)+Z*math.sin(A); n=Z*math.cos(A)-o*math.sin(A); W=wide/2
            for i in range(nu+1): e=i/nu*2-1; h=cup*W*e*e+ruf*nz(sd+e*2.2,t*3.1,1)*(.3+abs(e))*2+tw*W*e*t; V.append(q+w*(W*e*(1-.12*cup))+n*h); U.append((u0+.5*i/nu,v0+.5*t)); N.append((n*.6+Z*.5-w*e*cup*.5+o*.1).normalized())
            q=q+d*L/nv; A-=drop/nv
        F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; s.add('leaf/greens',V,F,[U[i] for f in F for i in f],float(r.random()),sky=sky,N=N)
    if kind=='cabbage':
        R=.095*size; k=(9,6) if s.pc else (6,4) if s.full else (5,3)
        if s.t=='hit': s.sheet('leaf/greens',lambda a,b:c+V3((0,0,R*.9))+V3((math.cos(a*6.283)*math.sin(b*3.1416),math.sin(a*6.283)*math.sin(b*3.1416),-math.cos(b*3.1416)))*R,6,4,.9); return
        n=5 if s.pc else 3
        for i in range(n):      # the heart: leaves folded round each other, each over the top of the last
            az=a0+i*2.4; o=V3((math.cos(az),math.sin(az),0)); w=V3((-o.y,o.x,0)); u0,v0=0.,.5; rr=R*(1-.035*i); V=[];U=[];N=[]; hi=2.5-.12*i
            for j in range(k[1]+1):
                for i2 in range(k[0]+1): t=j/k[1]; e=i2/k[0]*2-1; b=.25+hi*t; f=e*1.25*(1-.25*t); d=(o*math.cos(f)+w*math.sin(f))*math.sin(b)-Z*math.cos(b); V.append(c+Z*R*.95+d*rr*(1+.05*nz(az*3+e*2,t*3,1))); U.append((u0+.5*(.04+.92*i2/k[0]),v0+.5*(.12+.84*t))); N.append(d)
            m=k[0]+1; F=[(j*m+i2,j*m+i2+1,(j+1)*m+i2+1,(j+1)*m+i2) for j in range(k[1]) for i2 in range(k[0])]; s.add('leaf/greens',V,F,[U[i3] for f in F for i3 in f],.55+.4*float(r.random()),N=N)
        for i in range(9 if s.pc else 6 if s.full else 4): y=i<9*old*.5; L=(.20+.09*r.random())*size; leaf(c+Z*.03*size,a0+i*2.399+r.normal()*.2,L*(.9 if y else 1),L*1.05,(.12 if y else .55+.45*r.random()),(.5 if y else .9)+.5*r.random(),.0 if y else .55,3 if y else 0,.022*size,.45 if y else .75)
    elif kind=='kale':
        H=(.16+.22*r.random())*size; tip=c+V3((r.normal()*.03,r.normal()*.03,H)); s.stick(c-Z*.03,tip,.026*size,.026*size,'bark/willow',up=(0,1,0),ch=.006,segs=2,taper=.8)
        if s.t=='hit': return
        for i in range(13 if s.pc else 8 if s.full else 5): q=i/12; y=r.random()<old*(1-q)*.9; L=(.30-.13*q)*size*(.85+.3*r.random()); leaf(c.lerp(tip,.45+.55*q),a0+i*2.399,L,L*.78,-.1+1.35*q+r.normal()*.12,1.5-.5*q,.35,3 if y else 1,.045*size,.45+.5*q)
    elif kind=='dock':      # a wild one: a flat rosette, half of it rusted
        if s.t=='hit': return
        for i in range(8 if s.pc else 5 if s.full else 3): y=r.random()<old; L=(.13+.13*r.random())*size; leaf(c,a0+i*2.399+r.normal()*.3,L*1.25,L*.62,(.15 if y else .35+.8*r.random()),.7+.5*r.random(),.25,3 if y else 1,.03*size,.65)
    elif kind=='leek':
        if s.t=='hit': return
        for i in range(3 if s.pc else 2): az=a0+i*1.047*(1 if s.pc else 1.5); L=(.40+.12*r.random())*size; s.spray('leaf/greens',c-Z*.03,(r.normal()*.08,r.normal()*.08,1),(-math.sin(az),math.cos(az),0),L,2,.95,sag=.0,fold=.10,n=3 if s.pc else 2,out=V3((0,0,.7)),sky=.8)
    else:
        s.stick(c-Z*.03,c+V3((r.normal()*.02,r.normal()*.02,(.07+.07*r.random())*size)),.034*size,.032*size,'bark/willow',up=(0,1,0),ch=.008,segs=1)
        if s.t=='hit': return
        for i in range(3): L=.15*size; leaf(c+Z*.01,a0+i*2.2,L,L*.95,.05,.3,.0,3,.015,.5)
@part('hurdle','woven hurdle','Woven hurdle','withies woven between stakes along any line, low for a bed or high for a pen, with some sprung loose',['wattle','wicker fence'],['garden','pen','fence'])
def hurdle(s,P,H=.25,gap=.34,wood='timber/brown',stake='timber/weathered',fall=.3,z=lambda x,y:0.):
    """P: the line it follows. z: the ground under it. fall: how ragged it has got, 0 to 1"""
    r=s.own(); P=[V3((p[0],p[1],0)) for p in P]; L=[(b-a).length for a,b in zip(P,P[1:])]; T=sum(L); n=max(2,round(T/gap)); Q=[]
    for i in range(n+1):
        t=T*i/n; k=0
        while k<len(L)-1 and t>L[k]: t-=L[k]; k+=1
        a=P[k].lerp(P[k+1],min(1,t/L[k])); Q.append(V3((a.x,a.y,z(a.x,a.y))))
    q=r.random((n+1,5)); top=[H*(1+.25*fall*nz(i*.31,s.off,2)) for i in range(n+1)]
    for i,a in enumerate(Q): s.beam(a-V3((0,0,.22)),a+V3(((q[i,0]-.5)*.10*H,(q[i,1]-.5)*.10*H,top[i]+.03+.10*q[i,2])),.030,.030,stake,up=(0,1,0),ch=.008,segs=2,damp=.5,taper=.8)
    if s.t in('far','hit'): [s.sheet(wood,lambda a,b,i=i:Q[i].lerp(Q[i+1],a)+V3((0,0,-.03+(top[i]+(top[i+1]-top[i])*a+.03)*b)),1,1,1.) for i in range(n)]; return
    st=.024 if s.pc else .055; k=int(H*1.2/st)
    for j in range(k):
        for i in range(n):
            h=.01+st*j
            if h>min(top[i],top[i+1])-r.random()*H*.35*fall or r.random()<.05*fall: continue
            d=(Q[i+1]-Q[i]).normalized(); o=V3((-d.y,d.x,0))*(.020 if (i+j)%2 else -.020); w=.017+.010*r.random() if s.pc else .046; e=r.normal(size=2)*.004; f=.05 if r.random()<.12*fall+.03 else .012
            s.beam(Q[i]+o-d*.02+V3((0,0,h+e[0])),Q[i+1]-o+d*f+V3((0,0,h+e[1])),.014,w,wood,up=(0,0,1),ch=.004 if s.pc else 0,segs=1,ends=f>.03,damp=.55*(1-j/k))
@part('fish-dried','dried fish','Dried fish','a fish cut for drying and hung up: gutted and headless, split open flat on two twigs, or a whole eel',['stockfish','kipper','eel','split fish'],['food','fen','fishing'])
def fish(s,c,L=.5,kind='round',face=(0,-1,0),lean=(0,0,0),m='food/fish'):
    """hangs down from c, which is its tail (an eel's head). kind: round | split | eel. face: the way its open side looks. lean: how far its lower end has swung"""
    r=s.own(); c=V3(c); Y=V3(face).normalized(); D=(V3((0,0,-1))+V3(lean)).normalized(); X=Y.cross(D).normalized(); Y=D.cross(X); sd=float(r.random()*50); tw=(r.random()-.5)*.9; tone=.15+.7*r.random(); nu=14 if s.pc else 7 if s.full else 4; nv=16 if s.pc else 6 if s.full else 3; bend=(r.random()-.5)*.10*L
    def at(t,x,y): a=tw*t*(kind!='split'); y+=bend*math.sin(t*2.6); return c+D*(L*t)+X*(x*math.cos(a)-y*math.sin(a))+Y*(x*math.sin(a)+y*math.cos(a))
    if kind=='eel':
        R=L*.028+.004; w1,w2=r.random()*6,.02+.03*r.random(); W=lambda t:R*min(1,.55+t*6)*(1 if t<.6 else max(.08,1-((t-.6)/.4)**1.6)); s.sheet(m,lambda a,b:at(b,math.cos(a*6.2832)*W(b)+w2*math.sin(b*5+w1)*b,math.sin(a*6.2832)*W(b)*(1 if b<.6 else .75)+w2*math.cos(b*4+w1)*b),max(3,nu//2+1),nv,.5,rnd=.1+.4*r.random(),span=(.25,.5),uvs=(.5,0),damp=lambda a,b:.35); return
    wide=.135 if kind=='round' else .21; deep_=.42 if kind=='round' else .10
    def W(t):      # half width from the tail down: the fin, the narrow root of it, then the body out to where the head was
        if t<.12: return L*(.075-.052*(t/.12))
        k=(t-.12)/.88; return L*(.023+(wide-.023)*math.sin(min(1,k/.72)*1.5708)**1.25-(.25*wide*((k-.72)/.28)**2 if k>.72 else 0))
    def skin(a,b):
        f=a*6.2832; t=b+max(0,1-b/.12)*.05*(1-abs(math.cos(f))); w=W(t)*(1+.10*nz(t*7+sd,math.cos(f),2)); d=w*deep_ if t>.12 else .003+.004*t/.12; x=math.cos(f)*w; y=math.sin(f)*d; k=max(0,min(1,(t-.22)/.2))
        if kind=='round': y-=max(0,math.sin(f))**3*d*1.25*k      # the belly was slit from end to end, and dried open
        else: y+=k*(-.10*abs(x)+.004*math.cos(x/w*3.1)+.10*w*nz(t*13+sd,x*40,4))+(.35*x*x/max(w,.01))*k
        if b>=.999: x*=.25; y*=.25; t=.955
        return at(t,x+.012*L*nz(t*5,sd,a*3),y+.05*w*nz(t*9+sd,a*4,1))
    s.sheet(m,skin,nu,nv,.5,rnd=tone,span=(.5,.5),uvs=(0,0))      # food/fish is a whole fish laid out: flesh on the open side, skin on the back
    if kind=='split' and s.full:
        for t in(.45,.80): w=W(t)*1.18; s.stick(at(t,-w,.022),at(t+.03,w,.022),.007,.007,'bark/willow',up=tuple(Y),ch=0,segs=1,ends=False)
import forge.bench as _b; __all__=[n for n,v in list(globals().items()) if n[0]!='_' and vars(_b).get(n) is not v]      # hand out only what is made here, so the order of imports cannot swap one tool for another
