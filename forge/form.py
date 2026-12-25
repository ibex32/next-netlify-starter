"""Form: the layer between a material and a part. Nothing real is a picture on a box, so nothing is built from bare sheets any more.
  beam      a timber somebody squared by hand: waney corners, tool marks, a slight bow, ends that have weathered back
  masonry   stones laid one at a time in courses, each its own lump, mortar set back between them, wrapping round corners
  flags     floor slabs, each a little tipped and worn hollow
  slab      one thick stone with its edges gone
  daub      a wall pushed on by hand: swells between its timbers, thins against them
Close versions get the shape. The far and touch versions stay plain. Dice for these come from their own box, so every version lays the same stones."""
import math,numpy as np
from mathutils import Vector as V3,Matrix,noise
OAK={'timber/weathered':'timber/oak','timber/brown':'timber/oak-brown','timber/worn':'timber/oak-worn','timber/walnut':'timber/oak-dark','timber/silver':'timber/oak-silver'}
FACES={'stone/slates':('stone/face','stone/face','stone/face-warm','stone/face-dark'),'stone/hewn':('stone/face','stone/face-dark','stone/face'),'stone/mossy':('stone/face','stone/face-warm','stone/face-dark'),'stone/field':('stone/face-warm','stone/face','stone/face-warm'),'stone/sooted':('stone/face-dark',)}
N=noise.noise
class Form:
    fine=False; _k=0
    def own(s): s._k+=1; return np.random.default_rng(s.seed*1009+s._k*7)
    def beam(s,a,b,w,h,m='timber/weathered',up=(0,0,1),ch=.014,warp=.006,segs=2,moss=0,damp=0,ends=True,taper=1):
        big=min(w,h)>=.080 and max(w,h)<.5
        if m in OAK and (big or m in('timber/worn','timber/walnut') or (s.fine and max(w,h)>.11)): m=OAK[m]
        if not s.pc or min(w,h)<.018 or m.startswith(('rope','cloth','straw')): return s.stick(a,b,w,h,m,up,ch,warp,segs,moss,damp,ends,taper)
        a,b=V3(a),V3(b); d=b-a; L=d.length
        if L<.03: return s.stick(a,b,w,h,m,up,ch,warp,segs,moss,damp,ends,taper)
        d.normalize(); x=V3(up).cross(d); x=x if x.length>1e-4 else V3((1,0,0)).cross(d); x.normalize(); y=d.cross(x); r=s.r; o=r.random()*60; oak=m.startswith('timber/oak'); lo=min(w,h)
        base=(.085 if big else .10)*lo if s.fine or big else .07*lo; base=min(base,.026); n=max(2,min(18,round(L/((.17 if s.fine else .42) if big else (.45 if s.fine else 1.2))))); mids=big and (s.fine or lo>.14); warp=min(warp,L*.006)
        ts=[0,min(.12,base*.9/L)]+[i/n for i in range(1,n)]+[1-min(.12,base*.9/L),1] if ends and big else [i/n for i in range(n+1)]; V=[]; K=0; tone=r.random()*6.28; bow=(r.normal()*.0035*L if big else r.normal()*warp*.5,r.normal()*.0035*L if big else r.normal()*warp*.5)
        for i,t in enumerate(ts):
            k=1+(taper-1)*t; X,Y=w/2*k,h/2*k; end=ends and big and i in(0,len(ts)-1); q=a.lerp(b,t)+(x*bow[0]+y*bow[1])*math.sin(math.pi*t); ring=[]
            for c,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
                e=base*(1+(.9 if big else .5)*N(V3((o+c*9,t*L*1.9,c*3.))))*(2.3 if big and N(V3((o+c*5,t*L*.7,7.)))>.34 else 1); e=max(.0015,min(e,min(X,Y)*.62)); P=[(sx*(X-e),sy*Y),(sx*(X-e*.29),sy*(Y-e*.29)),(sx*X,sy*(Y-e))]; P=P[::-1] if sx*sy>0 else P; ring+=P if (s.fine or big) else [P[0],P[2]]
                nx,ny=((1,-1),(1,1),(-1,1),(-1,-1))[c]
                if mids: ring.append([(0,-Y),(X,0),(0,Y),(-X,0)][c])
            for j,(p,z) in enumerate(ring):
                f=.90 if end else 1; g=0
                if big: v=V3((p*9+o,z*9,t*L*4.2)); g=N(v)*.0045+N(v*2.7)*.0018 if s.fine else N(v)*.0035
                rr=math.hypot(p,z) or 1; V.append(q+x*(p*f+p/rr*g)+y*(z*f+z/rr*g))
            K=len(ring)
        per=[0]
        for j in range(K): per.append(per[-1]+(V[K+(j+1)%K]-V[K+j]).length)
        F=[];U=[]; v0,v1,sz,uo=s.strip(m) if not oak else (r.random(),0,1.6,r.random()); side=(lambda p:v0+p/sz) if oak else (lambda p:v0+(v1-v0)*abs((p/max(w,h))%2-1)); st=int(r.integers(K)) if oak else 0
        for i in range(len(ts)-1):
            A,B=uo+L*ts[i]/sz,uo+L*ts[i+1]/sz
            for j in range(K): e=(j+1)%K; F.append((i*K+j,i*K+e,(i+1)*K+e,(i+1)*K+j)); U+=[(A,side(per[j])),(A,side(per[j+1])),(B,side(per[j+1])),(B,side(per[j]))]
        if ends:
            for I,fl in((0,1),(len(ts)-1,0)): f=tuple(I*K+j for j in range(K)); F.append(f[::-1] if fl else f); g=[(uo+.03*(V[q]-V[I*K]).dot(x)/w,v0+(V[q]-V[I*K]).dot(y)/sz*.6+(V[q]-V[I*K]).dot(x)/sz*.6) for q in F[-1]]; U+=g
        # the sides must face outwards whichever way the section was walked
        c=sum(V[:K],V3())/K; nrm=(V[F[0][1]]-V[F[0][0]]).cross(V[F[0][3]]-V[F[0][0]])
        if nrm.dot(V[F[0][0]]-c)<0: F=[f[::-1] for f in F]; k=0; W=[]; 
        else: W=None
        if W is not None:
            for f in F: W+=U[k:k+len(f)][::-1]; k+=len(f)
            U=W
        s.add(m,V,F,U,moss=moss,damp=damp)
    def path(s,pts,closed=False,r=.03):
        """walks round a plan, corners eased. Returns (P(l,z,d), length, corners): l along it, z up, d out. Walk it anticlockwise seen from above and out is out"""
        Q=[V3((p[0],p[1],0)) for p in pts]; S=[]; n=len(Q); R=range(n) if closed else range(1,n-1); cut={}
        for i in R: a,b,c=Q[i-1],Q[i],Q[(i+1)%n]; e=min(r,(b-a).length*.4,(c-b).length*.4); cut[i]=[b+(a-b).normalized()*e,b+(a-b).normalized()*e*.29+(c-b).normalized()*e*.29,b+(c-b).normalized()*e]
        for i in range(n): S+=cut.get(i,[Q[i]])
        if closed: S.append(S[0])
        l=[0]
        for a,b in zip(S,S[1:]): l.append(l[-1]+(b-a).length)
        def P(t,z,d=0):
            t=t%l[-1] if closed else min(max(t,0),l[-1]); i=next((k for k in range(len(l)-1) if t<=l[k+1]+1e-9),len(l)-2); f=(t-l[i])/max(1e-9,l[i+1]-l[i]); g=S[i+1]-S[i]; nn=lambda k:(lambda q:V3((q.y,-q.x,0)).normalized())(S[k+1]-S[k]); m=nn(i); A=(nn(i-1)+m).normalized() if i>0 else (nn(len(S)-2)+m).normalized() if closed else m; B=(nn(i+1)+m).normalized() if i<len(S)-2 else (nn(0)+m).normalized() if closed else m; o=A.lerp(B,f).normalized(); return S[i]+g*f+o*d+V3((0,0,z))
        c,TT=[],[]
        for i in range(n): k=len(cut[i]) if i in cut else 1; j=len(c)+k//2; c+=[0]*k; TT+=[l[j]] if i in cut else []
        return P,l[-1],TT
    def masonry(s,P,W,H,m='stone/slates',turns=(),course=(.10,.21),long_=(.16,.46),proud=.024,holes=(),z0=0,closed=False,dark=None,moss=None,damp=None,far=None,top=None):
        """P(l,z,d) is the wall face. Lays stones W long and H high, course by course, leaving the holes. dark(l,z) 0..1 is soot"""
        R=s.own(); full=s.pc or (s.full and s.fine); faces=FACES.get(m,('stone/face',)); Z=[0]
        while Z[-1]<H-.001: c=course[0]+(course[1]-course[0])*R.random()**1.3; Z.append(H if H-Z[-1]-c<course[0]*.7 else Z[-1]+c)
        C=[]
        for a,b in zip(Z,Z[1:]):
            gaps=[(0,W)]
            for h in holes:
                if h[3]>a+.02 and h[2]<b-.02: gaps=[q for g in gaps for q in((g[0],min(g[1],h[0])),(max(g[0],h[1]),g[1])) if q[1]-q[0]>.03]
            for x0,x1 in gaps:
                x=x0
                while x<x1-1e-6:
                    q=R.random(9); l=(long_[0]+(long_[1]-long_[0])*q[0])*(1 if b-a>.13 else .85); l=next((t-x+.09+.05*q[1] for t in turns if abs(x+l-t)<.07),l); l=x1-x if x1-x-l<long_[0]*.75 else l; 
                    if b-a>.135 and q[8]>.62 and l<.34: m_=a+(b-a)*(.38+.24*q[7]); C+=[(x,x+l,a,m_,q),(x,x+l,m_,b,R.random(9))]      # two thin ones where one thick one would not fit
                    else: C.append((x,x+l,a,b,q))
                    x+=l
        k=max(1,int(W/.28)),max(1,int(H/.28)); dm=damp or (lambda l,z:0); mo=moss or (lambda l,z:0)
        if not full:
            cells=[(0,W,0,H)]
            for h in holes: cells=[c for g in cells for c in cutr(g,h)]
            cells=[(p,q,c,d) for a,b,c,d in cells for p,q in zip([a]+[t for t in turns if a<t<b],[t for t in turns if a<t<b]+[b])]
            for a,b,c,d in cells: nu=max(1,int((b-a)/(.6 if s.t=='hit' else 1.2))); s.sheet(far or 'stone/laid',lambda i,j:P(a+(b-a)*i,z0+c+(d-c)*j,.004),nu,max(1,int((d-c)/1.2)),2.5,lambda i,j:mo(a+(b-a)*i,c+(d-c)*j),lambda i,j:dm(a+(b-a)*i,c+(d-c)*j),uvs=(a/2.5+s.off,c/2.5))
            return
        cells=[(0,W,0,H)]
        for h in holes: cells=[c for g in cells for c in cutr(g,h)]
        cells=[(p,q,c,d) for a,b,c,d in cells for p,q in zip([a]+[t for t in turns if a<t<b],[t for t in turns if a<t<b]+[b])]      # the mortar turns the corner where the stones do
        for a,b,c,d in cells: s.sheet('stone/sooted' if dark and dark((a+b)/2,(c+d)/2)>.7 else 'stone/mortar',lambda i,j:P(a+(b-a)*i,z0+c+(d-c)*j,-.007+.007*N(V3(((a+(b-a)*i)*8+s.off,(c+(d-c)*j)*8,1)))),max(1,int((b-a)/.11)) if s.pc else max(1,int((b-a)/.3)),max(1,int((d-c)/.11)) if s.pc else max(1,int((d-c)/.4)),1.4,None,lambda i,j:.35+.6*(dark(a+(b-a)*i,c+(d-c)*j) if dark else 0),uvs=(a/1.4+s.off,c/1.4),rnd=.4)
        gap=.004
        for x0,x1,a,b,q in C:
            l,h=x1-x0,b-a; sd=q[1]*90; tone=q[2]; fm=faces[int(q[3]*len(faces))%len(faces)]; sut=dark((x0+x1)/2,(a+b)/2) if dark else 0; fm='stone/face-dark' if sut>.5+.4*(q[4]-.5) else fm; pr=proud*(.45+.75*q[4]); nu,nv=(max(4,min(7,round(l/.080))),max(3,min(5,round(h/.055)))) if s.pc and s.fine else (4,3) if s.pc else (2,2); tip=(q[5]-.5)*.30; hol=[t for t in holes if abs(t[0]-x1)<.02 or abs(t[1]-x0)<.02]
            J=lambda x,z:.020*N(V3((x*2.7+s.off,z*2.7,4.))) if 0.03<x<W-.03 or closed else 0
            lean=lambda X,z:.030*N(V3((X*7+s.off,z*4.5,9.))) if (.03<X<W-.03 or closed) and not hol else 0
            G=[]; t=next((t for t in turns if x0+.03<t<x1-.03),None); it=min(range(1,nu),key=lambda i:abs(x0+l*i/nu-t)) if t is not None and nu>1 else -1
            for j in range(nv+1):
                for i in range(nu+1):
                    u=i/nu*2-1; v=j/nv*2-1; u=math.copysign(abs(u)**.6,u); v=math.copysign(abs(v)**.6,v); rx=1-.035*abs(v)**5*(1+q[6]); rz=1-.05*abs(u)**5*(1+q[7]); x=(x0+x1)/2+u*(l/2-gap)*rx; z=(a+b)/2+v*(h/2-gap)*rz; z+=J(x,z) if 0<a or v>0 else 0; x+=lean(x0,z)*(1-(u*.5+.5))+lean(x1,z)*(u*.5+.5); z=min(max(z,0),H); x=t if i==it else x; e=max(0,1-abs(u)**9)**.5*max(0,1-abs(v)**9)**.5; d=-.010+(pr+.010)*e+tip*.045*u*e*(l/.3)+(.009*N(V3((x*9+sd,z*9,sd)))+.004*N(V3((x*22,z*22+sd,1))))*e; G.append(P(x,z0+z,d))
            V=G; F=[];U=[]; o=(q[8]*3,q[1]*5); Wd=nu+1; sw=q[6]>.5
            for j in range(nv):
                for i in range(nu):
                    f=(j*Wd+i,j*Wd+i+1,(j+1)*Wd+i+1,(j+1)*Wd+i); F.append(f)
                    for g in f: uu,vv=o[0]+(g%Wd)/nu*l/1.5,o[1]+(g//Wd)/nv*h/1.5; U.append((uu,vv) if sw else (uu,-vv+3))
            s.add(fm,V,F,U,.18+.64*tone,[mo(x0+l*(g%Wd)/nu,a+h*(g//Wd)/nv)*(.4+.6*(g//Wd)/nv) for g in range(len(V))],[dm(x0+l*(g%Wd)/nu,a+h*(g//Wd)/nv)*.8+.5*sut for g in range(len(V))])
    def slab(s,c,dx,dy,dz,m='stone/face',rot=0,tip=0,worn=.006,moss=0,damp=0,rnd=None,size=1.5):
        """one thick stone, edges gone, top a little hollow"""
        R=s.own(); sd=R.random()*90; c=V3(c); M=Matrix.Rotation(rot,3,'Z')@Matrix.Rotation((R.random()-.5)*tip,3,'X')@Matrix.Rotation((R.random()-.5)*tip,3,'Y'); r=min(dx,dy,dz)*.32; sh=R.random((4,2))*.06
        if not s.full: return s.block(c,dx,dy,dz,m='stone/laid',size=2.5,rot=rot,k=1,rough=0,moss=moss,damp=damp)
        def ease(n,L): return [-1,-1+r/L*1.2]+[-1+2*(i+1)/(n) for i in range(n-1) if r/L*1.2<2*(i+1)/n<2-r/L*1.2]+[1-r/L*1.2,1]
        kx,ky,kz=(max(2,min(7,int(dx/(.09 if s.fine else .16)))),max(2,min(7,int(dy/(.09 if s.fine else .16)))),2) if s.pc else (2,2,1); X,Y,Z_=ease(kx,dx),ease(ky,dy),ease(kz,dz) if s.pc else [-1,0,1]; idx={};V=[];F=[];U=[]
        def pt(p):
            q=V3((p[0]*dx/2,p[1]*dy/2,p[2]*dz/2)); core=V3((max(-dx/2+r,min(dx/2-r,q.x)),max(-dy/2+r,min(dy/2-r,q.y)),max(-dz/2+r,min(dz/2-r,q.z)))); e=q-core; q=core+e.normalized()*r; q.x*=1-.05*p[1]*(sh[0][0]*8-.24)*1.2; q.y*=1-.05*p[0]*(sh[1][0]*8-.24)*1.2; g=N(q*6+V3((sd,0,0)))*.010+N(q*17+V3((0,sd,0)))*.004; q+=q.normalized()*g
            if p[2]>.9: q.z-=worn*max(0,1-p[0]**2)*max(0,1-p[1]**2)
            return c+M@q
        def vid(p):
            k=tuple(round(a,4) for a in p)
            if k not in idx: idx[k]=len(V); V.append(pt(p))
            return idx[k]
        o=R.random(2)*4
        for ax,(A,B) in enumerate(((Y,Z_),(Z_,X),(X,Y))):
            la,lb=((dy,dz),(dz,dx),(dx,dy))[ax]
            for sg in((1,) if ax==2 else (-1,1)):      # nobody sees the underside
                for i in range(len(A)-1):
                    for j in range(len(B)-1):
                        f=[]
                        for a,b in((A[i],B[j]),(A[i+1],B[j]),(A[i+1],B[j+1]),(A[i],B[j+1])): p=[0,0,0]; p[ax]=sg; p[(ax+1)%3]=a; p[(ax+2)%3]=b; f.append((vid(p),(o[0]+a*la/2/size+ax*.7,o[1]+b*lb/2/size)))
                        f=f if sg>0 else f[::-1]; F.append(tuple(g[0] for g in f)); U+=[g[1] for g in f]
        s.add(m,V,F,U,R.random()*.6+.2 if rnd is None else rnd,moss,damp)
    def flags(s,x0,x1,y0,y1,z=0,faces=('stone/face','stone/face-warm','stone/face-dark','stone/face'),size=(.34,.72),damp=0,bed='mud/peat'):
        """a floor of slabs laid by eye"""
        R=s.own(); W,D=x1-x0,y1-y0
        if not s.full: s.sheet('stone/flags' if s.t!='hit' else 'stone/laid',lambda a,b:(x0+W*a,y0+D*b,z-.004),max(2,int(W/1.2)),max(2,int(D/1.2)),2.6); return
        s.sheet(bed,lambda a,b:(x0+W*a,y0+D*b,z-.020+.007*N(V3((a*W*5+s.off,b*D*5,1)))),max(2,int(W/.25)) if s.pc else 5,max(2,int(D/.25)) if s.pc else 5,1.2,None,lambda a,b:.5); y=y0
        while y<y1-.01:
            d=size[0]+(size[1]-size[0])*.75*R.random(); d=y1-y if y1-y-d<size[0]*.7 else d; x=x0
            while x<x1-.01:
                q=R.random(8); w=size[0]+(size[1]-size[0])*q[0]; w=x1-x if x1-x-w<size[0]*.7 else w; parts=[(x,x+w,y,y+d)] if q[1]>.22 or d<.42 else [(x,x+w,y,y+d*(.4+.2*q[2])),(x,x+w,y+d*(.4+.2*q[2]),y+d)]
                for a,b,c,e in parts: s.slab(((a+b)/2+s.j(.0),(c+e)/2,z-.030+.008*(R.random()-.5)),b-a-.014,e-c-.014,.055,m=faces[int(q[3]*len(faces))],rot=(q[4]-.5)*.03,tip=.022,worn=.007,damp=damp+.2*q[5])
                x+=w
            y+=d
def cutr(c,h):
    a,b,z0,z1=c; x0,x1,y0,y1=max(a,h[0]),min(b,h[1]),max(z0,h[2]),min(z1,h[3])
    if x1-x0<.01 or y1-y0<.01: return [c]
    return [q for q in((a,x0,z0,z1),(x1,b,z0,z1),(x0,x1,z0,y0),(x0,x1,y1,z1)) if q[1]-q[0]>.01 and q[3]-q[2]>.01]
