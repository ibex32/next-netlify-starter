"""The heavy trade wagon: two pairs of dished wheels, a flared body on bolsters, ash hoops and a cloth over them.
kind = tilt (cloth on), bare (cloth off and stowed, load showing), lashed (no hoops, a sheet roped down over a heaped load), boarded (a plank box with a barred hatch, for the bad roads) or wreck (a wheel gone, the cloth torn, the load on the ground).
axles=1 makes a cart with high wheels, tipped forward onto its shafts. pole = down, prop, off or shafts.
Wheels stand 1.40 m apart, to fit the ruts in land.track. It faces +z, pole forward."""
from forge.bench import *; from forge.bench.wright import *
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q)
G=.70                                     # half the distance between the wheels
def life(r,kind=None):
    k=kind or pick(r,['tilt','tilt','bare','boarded','lashed','wreck']); one=k!='wreck' and r.random()<.3
    return dict(kind=k,axles=1 if one else 2,L=u(r,2.1,2.7) if one else u(r,2.7,4.3),deep=pick(r,[.42,.56,.90]),pole='shafts' if one else pick(r,['down','prop','off','shafts']),roof=pick(r,['round','pitched']),size=u(r,.92,1.08),height=u(r,.92,1.22),bows=4+int(r.random()*3),wood=pick(r,['timber/weathered','timber/silver']),cloth=pick(r,['cloth/tilt','cloth/waxed']),front=pick(r,['open','drawn']),back=pick(r,['open','drawn','drawn']),rolled=pick(r,[0,0,1,-1]),patches=int(r.random()*5),steer=u(r,-16,16,0),load=u(r,.3,1.),slack=u(r,.4,1.2),barrel=pick(r,[0,1,-1]),spare=int(r.random()<.4),mud=u(r,.3,1.))
def build(s,kind='tilt',L=3.2,size=1.,height=1.05,bows=5,wood='timber/weathered',cloth='cloth/tilt',front='open',back='drawn',rolled=0,patches=2,steer=0,load=.7,slack=.8,barrel=1,spare=0,mud=.6,axles=2,deep=.56,pole='down',roof='round'):
    s.wood=wood; Rb,Rf=.73*size,.55*size; one=axles==1; Rb=.86*size if one else Rb; yf,yb=(0,.04) if one else (-L*.31,L*.30); zf=Rb+.33; hw,H=.49,float(deep); bows=int(bows); wreck=kind=='wreck'; z_=lambda f:zf+H*f; w_=lambda f:hw+.25*H*f+.01      # half width of the body at a height
    height=height-(H-.56)*.7; B=dict(L=L,one=one,pole=pole,roof=roof,zf=zf,hw=hw,H=H,z=z_,w=w_,h=height,n=bows)
    under(s,B,Rf,Rb,yf,yb,steer,mud,wreck); body(s,B,kind,spare); cargo(s,B,load*(.45 if wreck else 1.),kind)
    if kind=='boarded': cabin(s,B)
    elif kind=='lashed': lashed(s,B,cloth)
    else:
        S=hoops(s,B,slack,kind)
        if kind in('tilt','wreck'): cover(s,B,S,cloth,front,back,0 if wreck else rolled,patches,wreck)
        else: stowed(s,B,cloth)
    extras(s,B,kind,barrel,yf)
    if one: a=math.atan2(zf-.16,L/2+2.0-.05); M=Matrix.Rotation(a,4,'X'); o=V3((0,yb,Rb)); s.warp(lambda p:o+M@(p-o))
    if wreck: fall(s,Rf,Rb,yf,yb,mud,L,cloth)
def under(s,B,Rf,Rb,yf,yb,steer,mud,wreck):
    w=s.wood; q=s.p.random(8); c=.055; out=lambda e:V3((e*math.cos(c),0,-math.sin(c)))
    def gear(y,R,front):
        s.beam((-G+.10,y,R+.03),(G-.10,y,R+.03),.15,.17,w,up=(0,0,1),segs=2,damp=.4*mud); s.beam((-B['hw']-.06,y,B['zf']-.17),(B['hw']+.06,y,B['zf']-.17),.13,.12,w)      # axle bed, and the bolster over it
        t=B['zf']-.23; [s.beam((e*.28,y,R+.10),(e*.28,y,t),.11,.16,w,up=(0,1,0),segs=1) for e in(-1,1)] if t-R>.13 else None
        if s.full: [turned(s,'iron/forged',(e*(G-.21),y,R),out(e),[(0,.05),(.06,.045)],8) for e in(-1,1)]
        if s.pc: [tube(s,'iron/forged',[(x,y-.09,R-.07),(x,y-.09,R+.13)],box(.03,.012),up=(0,1,0)) for x in(-.40,-.15,.15,.40)]
    gear(yb,Rb,0)
    for e in(-1,1): wheel(s,(e*G,yb,Rb),Rb,out(e),12,w,start=q[0]*6+e,damp=mud)
    if B['one']:
        for e in(-1,1): z=B['zf']-.14; y0=-B['L']/2; tube(s,w,[(e*.40,yb+.5,z),(e*.42,y0,z),(e*.40,y0-1.,z+.03),(e*.33,y0-2.05,z-.02)],box(.075,.095,.014) if s.pc else box(.075,.095),scale=lambda t:1-.25*t); s.full and [tube(s,'iron/forged',[(e*.40,y0-d,z+.04),(e*.40,y0-d,z+.10),(e*.40,y0-d-.05,z+.10),(e*.40,y0-d-.05,z+.04)],circle(.009,4),up=(1,0,0)) for d in(.7,1.5)]
        s.beam((-.45,-B['L']/2-.10,B['zf']-.13),(.45,-B['L']/2-.10,B['zf']-.13),.08,.07,w); return
    s.beam((0,yb+.05,Rb+.02),(0,yf-.0,Rf+.13),.10,.12,w,segs=3)                                     # the perch, back axle to front
    with s.at((0,yf,0),0 if wreck else steer):
        gear(0,Rf,1); [wheel(s,(e*G,0,Rf),Rf,out(e),10,w,start=q[1]*6+e,damp=mud) for e in((-1,) if wreck else (-1,1))]
        for e in(-1,1): s.beam((e*.17,.42,Rf+.10),(e*.055,-.62,Rf),.075,.085,w)                         # the hounds that grip the pole
        s.beam((-.24,.40,Rf+.12),(.24,.40,Rf+.12),.07,.08,w)
        if wreck: s.beam((0,-.25,Rf),(.04,-1.15,Rf-.05),.09,.10,w,taper=.9); s.full and [s.beam((.04+x,-1.1,Rf-.05+z),(.045+x*1.6,-1.32-l,Rf-.06+z*1.5),.03,.03,w,taper=.25,segs=1) for x,z,l in((-.02,.02,.06),(.02,-.015,.0),(.01,.028,.10))]; return
        P_=B['pole']
        if P_=='off': s.beam((0,.10,Rf-.01),(0,-.72,Rf-.02),.10,.11,w); return
        if P_=='shafts':
            s.beam((-.44,-.62,Rf),(.44,-.62,Rf),.09,.09,w)
            for e in(-1,1): tube(s,w,[(e*.40,-.58,Rf),(e*.43,-1.3,Rf*.66),(e*.40,-2.,Rf*.33),(e*.33,-2.75,.05)],box(.07,.085,.012) if s.pc else box(.07,.085),scale=lambda t:1-.25*t)
            return
        end=-2.95; tip=.07 if P_=='down' else .92
        if P_=='prop': s.beam((.10,-2.55,-.05),(.0,-2.42,.84),.055,.055,w,segs=2); s.beam((-.16,-2.38,-.05),(.0,-2.42,.84),.05,.05,w,segs=2)
        tube(s,w,[(0,-.25,Rf),(0,-1.0,Rf+(tip-Rf)*.27-.0),(.02,-2.,Rf+(tip-Rf)*.66),(0,end,tip)] if s.pc else [(0,-.25,Rf),(0,end,tip)],box(.095,.10,.016) if s.pc else box(.095,.10),scale=lambda t:1-.32*t)
        yy=-.80; zz=Rf+(tip-Rf)*.20+.10; s.beam((-.55,yy,zz),(.55,yy,zz),.07,.07,w,segs=2); 
        for e in(-1,1):                                                                                # swingletrees, one a horse
            a=e*.36; d=.10*(q[3 if e>0 else 4]-.5); s.beam((a-.27,yy-.15+d,zz-.03),(a+.27,yy-.15-d,zz-.05),.05,.055,w,segs=1,taper=.8)
            if s.full: tube(s,'iron/forged',[(a,yy-.02,zz+.02),(a,yy-.08,zz-.02),(a,yy-.14,zz-.02)],circle(.010,5)); [tube(s,'iron/forged',[(a+f*.25,yy-.15-f*d,zz-.05),(a+f*.25,yy-.20-f*d,zz-.05),(a+f*.25,yy-.22-f*d,zz-.10)],circle(.008,4)) for f in(-1,1)]
        if s.full: turned(s,'iron/forged',(0,end-.02,tip),(0,-1,.12),[(0,.048),(.05,.046)],8); tube(s,'iron/forged',[(0,end-.02,tip+.03),(0,end-.10,tip+.10),(0,end-.05,tip+.16),(0,end+.03,tip+.12)],circle(.011,5),up=(1,0,0))
def body(s,B,kind,spare):
    w=s.wood; b='timber/brown'; L,zf,hw,H=B['L'],B['zf'],B['hw'],B['H']; y0,y1=-L/2,L/2; q=s.p.random((12,4)); z_,w_=B['z'],B['w']
    for e in(-1,0,1): s.beam((e*(hw-.05),y0-.02,zf-.065),(e*(hw-.05),y1+.02,zf-.065),.09,.10,w,segs=3)
    n=5 if s.full else 1
    for i in range(n): x=-hw+2*hw*(i+.5)/n; s.beam((x,y0-.03*s.r.random(),zf),(x,y1+.03*s.r.random(),zf),2*hw/n-.008,.032,b,ch=.003,segs=2)
    for e in(-1,1):                                                                                    # three boards a side, laid out like a tray
        nj=round(H/.187)
        for j in range(nj): 
            f0=(j+.5)/nj; o=e*(w_(f0)+.004); d=(q[j][0]-.5)*.02; s.beam((o,y0,z_(f0)+d),(o,y1,z_(f0)-d),H/nj-.010,.028,b,up=(e,0,-.27),ch=.003,segs=3,warp=.004)
        s.beam((e*(w_(1)+.02),y0-.05,z_(1)+.02),(e*(w_(1)+.02),y1+.05,z_(1)+.02),.075,.055,w,segs=4,warp=.007)
        k=5
        for i in range(k):
            y=y0+.10+(L-.20)*i/(k-1); s.beam((e*(hw+.025),y,zf-.14),(e*(w_(1)+.045),y,z_(1)+.05),.055,.045,w,up=(0,1,0),segs=1)
            if s.pc: [tube(s,'iron/forged',[(e*(w_(f)+.045),y-.02,z_(f)),(e*(w_(f)+.057),y-.02,z_(f)+.001)],circle(.011,6)) for f in(.18,.5,.83)]
        if s.full: [tube(s,'iron/forged',[(e*(w_(-.05)+.022),y,z_(-.12)),(e*(w_(1)+.022),y,z_(.97))],box(.034,.008),up=(e,0,0)) for y in(y0+.02,y1-.02)]
    for y,e in((y0,-1),(y1,1)):                                                                        # headboard and tailboard
        t=.10 if e<0 else -.02
        for j in range(nj): f=(j+.5)/nj; s.beam((-w_(f)+.02,y+t*0,z_(f)),(w_(f)-.02,y,z_(f)),H/nj-.010,.03,b,up=(0,e,0),ch=.003,segs=2)
        for x in(-.27,.27):
            s.beam((x,y+e*.028,zf-.08),(x,y+e*.028,z_(1)-.02),.07,.03,w,up=(0,e,0),segs=1)
            if s.pc: tube(s,'iron/forged',[(x,y+e*.047,zf-.06),(x,y+e*.047,z_(.55))],box(.036,.007),up=(0,e,0)); turned(s,'iron/forged',(x-.03,y+e*.045,zf-.07),(1,0,0),[(0,.014),(.06,.014)],8)
        if s.full: [tube(s,'iron/forged',[(x,y+e*.03,z_(.80)),(x*1.03,y+e*.07,z_(.79)),(x*1.03,y+e*.07,z_(.90))],circle(.008,5)) for x in(-w_(.8)+.03,w_(.8)-.03)]
    if kind!='boarded':                                                                                # the driver's bench and the board under his boots
        g=lambda f:zf+.56*f; s.beam((-.56,y0-.22,g(.62)),(.56,y0-.22,g(.62)),.30,.04,b,segs=1); [s.beam((e*.46,y0-.35,g(.58)),(e*.46,y0+.02,g(.28)),.05,.06,w,segs=1) for e in(-1,1)]
        s.beam((-.42,y0-.50,zf-.10),(.42,y0-.50,zf-.10),.20,.03,b,up=(0,-.5,1),segs=1); [s.beam((e*.33,y0+.05,zf-.075),(e*.33,y0-.58,zf-.13),.06,.06,w,segs=1) for e in(-1,1)]
    else: g=lambda f:zf+.56*f; s.beam((-.50,y0-.26,g(.30)),(.50,y0-.26,g(.30)),.30,.04,b,segs=1); [s.beam((e*.40,y0-.38,g(.26)),(e*.40,y0+.02,g(-.05)),.05,.06,w,segs=1) for e in(-1,1)]
    if spare: wheel(s,(0,y1+.17,zf+.18),.50,(0,1,.12),10,w,start=q[5][0]*6,damp=.2); s.full and tube(s,'rope/hemp',[(-.30,y1+.05,zf+H),(-.06,y1+.24,zf+.40),(.06,y1+.24,zf+.40),(.30,y1+.05,zf+H)],circle(.012,5))
def arch(B,t,lean,rise,push):
    """the hoop: t runs 0 to 1 from the right-hand rail over to the left"""
    a=math.pi*t; p=lambda v,e:math.copysign(abs(v)**e,v); f=1+.05*math.sin(a); return V3((B['w'](1)*f*p(math.cos(a),.80)+push*math.sin(a),lean*math.sin(a),B['z'](1)+B['h']*rise*math.sin(a)**.78 if 0<t<1 else B['z'](1)))
def hoops(s,B,slack,kind):
    n=B['n']; L=B['L']; q=s.p.random((n,5)); S=[]
    for i in range(n):
        y=-L/2+.05+(L-.10)*i/(n-1); lean=(-.16 if i==0 else .14 if i==n-1 else (q[i,0]-.5)*.10); S.append((y,lean,1+(q[i,1]-.5)*.07-.035*math.sin(math.pi*i/(n-1))*slack,(q[i,2]-.5)*.07))
    k=14 if s.pc else 9 if s.full else 6; m='timber/brown'
    for i,(y,l,r,p) in enumerate(S):
        if kind=='bare' and i not in(0,n-1) and q[i,3]<.22: continue
        P=[arch(B,j/k,l,r-(0 if kind=='bare' else .045),p)+V3((0,y,0)) for j in range(k+1)]
        if kind!='bare': P=[V3((a.x*.965,a.y,a.z)) for a in P]
        P=[V3((P[0].x,P[0].y,B['z'](.45)))]+P+[V3((P[-1].x,P[-1].y,B['z'](.45)))]; P[0].x=B['w'](.45)-.025; P[-1].x=-P[0].x;  tube(s,m,P,box(.05,.024,.006) if s.pc else box(.05,.024),up=V3((0,1,0)))
        # tube's "up" is along the wagon, so the flat of the hoop lies under the cloth
    for t in(.5,.25,.75) if kind=='bare' else (): tube(s,m,[arch(B,t,l,r,p)*1+V3((0,y,-.020)) for y,l,r,p in S],box(.035,.022),ends=True) if s.t!='far' else None
    return S
def cloth_(s,m,P,both=True,hole=None,dirt=None,rnd=None):
    """a grid of points as cloth with two faces. hole(a,b) is below nothing inside a tear, and the torn edge is pulled to where it crosses"""
    nv,nu=len(P)-1,len(P[0])-1; W=nu+1; inn=set()
    if hole:
        E=[[hole(i/nu,j/nv) for i in range(nu+1)] for j in range(nv+1)]; P0=P; P=[list(r) for r in P]
        for j in range(nv+1):
            for i in range(nu+1):
                if E[j][i]>=0: continue
                N_=[(E[b][a],P0[b][a]) for a,b in((i+1,j),(i-1,j),(i,j+1),(i,j-1),(i+1,j+1),(i-1,j-1),(i+1,j-1),(i-1,j+1)) if 0<=a<=nu and 0<=b<=nv and E[b][a]>0]
                if N_: q=[P0[j][i].lerp(p,E[j][i]/(E[j][i]-e)) for e,p in N_]; P[j][i]=sum(q,V3())/len(q)
        inn={(i,j) for j in range(nv) for i in range(nu) if max(E[j][i],E[j][i+1],E[j+1][i],E[j+1][i+1])<=0}
    z=SIZE[m]; V=[p for r in P for p in r]; du=[0.]; [du.append(du[-1]+(P[nv//2][i+1]-P[nv//2][i]).length) for i in range(nu)]; dv=[0.]; [dv.append(dv[-1]+(P[j+1][nu//2]-P[j][nu//2]).length) for j in range(nv)]; o=s.r.random(2); rnd=s.r.random() if rnd is None else rnd
    D=[dirt(i/nu,j/nv,P[j][i]) if dirt else 0 for j in range(nv+1) for i in range(nu+1)]
    F=[(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i) for j in range(nv) for i in range(nu) if (i,j) not in inn]; uv=lambda q:(o[0]+du[q%W]/z,o[1]+dv[q//W]/z); s.add(m,V,F,[uv(q) for f in F for q in f],rnd,damp=D)
    if both:
        N=[V3() for _ in V]
        for f in F:
            n=(V[f[1]]-V[f[0]]).cross(V[f[3]]-V[f[0]])
            for q in f: N[q]+=n
        F=[f[::-1] for f in F]; s.add(m,[v-(n.normalized()*.006 if n.length else n) for v,n in zip(V,N)],F,[uv(q) for f in F for q in f],rnd,damp=D)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def cover(s,B,S,m,front,back,rolled,patches,torn):
    n=len(S); skirt=.10; q=s.p.random((14,5)); off=V3((s.off,s.off*.3,0)); C=V3((0,0,B['z'](1)+B['h']*.45)); end=.9     # the ends count as .9 of a bay each
    q0,q1=(.27 if rolled>0 else 0),(.73 if rolled<0 else 1)
    def ring(i,k):      # one hoop's worth of cloth, skirts and all
        y,l,r,p=S[i]
        if k<skirt or k>1-skirt: e=1 if k<skirt else -1; d=(skirt-k if k<skirt else k-1+skirt)/skirt; return V3((e*(B['w'](1)+.075-.03*d),y,B['z'](1)+.03-.30*d))
        a=arch(B,(k-skirt)/(1-2*skirt),l,r,p); o=ss(0,.12,(k-skirt))*ss(0,.12,1-skirt-k); return V3((a.x*1.02+(1-o)*(.065 if k<.5 else -.065),y+a.y,a.z+.03))
    def surf(u_,k):     # u_ runs along the wagon in bays: -end to n-1+end
        k=q0+(q1-q0)*k; i=int(min(max(math.floor(u_),0),n-2)); f=min(max(u_-i,0),1); A,Z=ring(i,k),ring(i+1,k); P=A.lerp(Z,f); a=math.pi*min(1,max(0,(k-skirt)/(1-2*skirt))); sk=max(0,abs(k-.5)-.5+skirt)/skirt
        g=4*f*(1-f)*(1 if 0<=u_<=n-1 else 0); wr=noise.noise(V3((u_*1.7,k*5,0))+off); P.z-=g*(.055+.05*wr)*math.sin(a)**.7*(1 if abs(k-.5)<.4 else 0); P.x-=math.copysign(g*(.035+.03*wr)*math.sin(a)**.5,P.x)*(1-sk)
        P+=noise.noise_vector(V3((u_*2.6+k*4,k*9-u_,1))+off)*.022*(1-.4*sk); P.z+=sk*(.05*math.cos(u_*2*math.pi)*-1+.03*wr)*.8      # tied at the hoops, lifting between
        for e,how,o_ in((-1,front,-u_),(1,back,u_-(n-1))):
            if o_<=0: continue
            t=min(1,o_/end); base=P.copy()
            if how=='open': P.y+=e*(.30*t+.05*math.sin(a)*t); P=C+(P-C)*(1-.05*t*t); P.y=base.y+e*(.30*t+.08*math.sin(a)*t); P.z-=.05*t*t*math.sin(a)*(1+wr*2)
            else:         # drawn up on a cord like the neck of a bag
                fi=math.radians(-86+352*k); m_=ss(0,.55,t); r=1-.80*t**1.15; T=V3((math.cos(fi)*B['w'](1)*1.04*r,0,math.sin(fi)*(B['h']*.62)*r)); D_=(base-C)*r; P=C+D_.lerp(T,m_); fold=.045*ss(.1,.8,t)*(math.sin(k*61+4*wr)*.6+math.sin(k*97+2)*.4); P=C+(P-C)*(1+fold/max(r,.2)*.45); P.y=base.y+e*(.05+.20*math.sin(t*math.pi*.62)+fold*.8)
        return P
    nb={'master':10,'pc':8,'headset':4,'hit':4}.get(s.t,2); ne={'master':14,'pc':10,'headset':4,'hit':4}.get(s.t,1); nv={'master':90,'pc':64,'headset':24,'hit':26}.get(s.t,10)
    U=[-end*(1-i/ne) for i in range(ne)]+[i/nb for i in range((n-1)*nb+1)]+[n-1+end*(i+1)/ne for i in range(ne)]; NV=nv if not rolled else int(nv*.75)
    P=[[surf(x,j/NV) for x in U] for j in range(NV+1)]; tc=[(q[i,0]*(n-1),.22+.56*q[i,1],.35+.5*q[i,2],.05+.07*q[i,3]) for i in range(3)]
    def hole(a,b): x=U[int(round(a*(len(U)-1)))]; w=noise.noise(V3((x*3.1,b*13,5))+off)*.45+noise.noise(V3((x*9,b*40,1))+off)*.18; return min(((x-c)/ (w1*(1+w)))**2+((b-d)/(h1*(1+w)))**2-1 for c,d,w1,h1 in tc)
    def dirt(a,b,p): x=a*(len(U)-1); e=min(b,1-b); drip=noise.noise(V3((p.y*7,2,2))+off); return min(1,max(0,.75*ss(.20,.02,e+.05*drip)*(0 if rolled else 1)+.35*max(0,noise.noise(V3((p.y*1.3,p.x*1.3,p.z*1.3))+off))+.12))
    P=[r for r in P]; cloth_(s,m,P,hole=hole if torn else None,dirt=dirt,rnd=.62)
    if torn and s.pc:                                                                                  # rags left hanging in the holes
        for i,(c,d,w1,h1) in enumerate(tc):
            for j in range(4): a0=c+w1*(j-1.5)*.42; top=surf(a0,d-h1*.85 if d<.5 else d+h1*.85); l=.14+.22*s.r.random(); W=.05+.05*s.r.random(); sg=1 if d<.5 else -1; cloth_(s,m,[[top+V3((-.02*sg*0+.03*math.sin(v*3+j)*sg,(uu-.5)*W*(1-.6*v),-l*v)) for uu in(0,.5,1)] for v in(0,.25,.5,.75,1)],rnd=.5)
    N=lambda x,k:(surf(x+.02,k)-surf(x-.02,k)).cross(surf(x,k+.004)-surf(x,k-.004)).normalized()
    if s.full:
        for i in range(int(patches)):
            x,k=.3+q[3+i,0]*(n-1.6),.16+.68*q[3+i,1]; du,dk=.10+.14*q[3+i,2],.035+.04*q[3+i,3]; g=8 if s.pc else 3; pm=[y for y in('cloth/tilt','cloth/waxed','cloth/hessian') if y!=m][int(q[3+i,4]*2)%2]; tw=.25*(q[3+i,2]-.5)
            cloth_(s,pm,[[surf(x+du*(a/g*2-1),k+dk*(b/g*2-1)+tw*dk*(a/g*2-1))+N(x+du*(a/g*2-1),k+dk*(b/g*2-1))*.009 for a in range(g+1)] for b in range(g+1)],both=False,rnd=.45)
        if rolled:
            y0,y1=U[0] if front=='open' else -.05,U[-1] if back=='open' else n-1.05; k=0. if rolled>0 else 1.; K=24 if s.pc else 8; pts=[surf(y0+(y1-y0)*i/K,k) for i in range(K+1)]; tube(s,m,[p+V3((.045*rolled,0,.03-.02*math.sin(i*1.9))) for i,p in enumerate(pts)],circle(.075,10 if s.pc else 6),rnd=.6)
            if s.pc: [tube(s,'rope/hemp',[p+V3((.045*rolled+math.cos(a)*.088,0,.03+math.sin(a)*.088)) for a in [math.pi*2*i/12 for i in range(13)]],circle(.009,5),up=(0,1,0),loop=True) for p in pts[2:-1:max(1,K//n)]]
        if s.pc:
            for i in range(n):
                for e,k in((1,0.),(-1,1.)):
                    if rolled==e: continue
                    p=surf(i,k); a=V3((e*(B['w'](.35)+.075),p.y+.03,B['z'](.35))); tube(s,'rope/hemp',[p+V3((e*.012,0,.03)),p.lerp(a,.5)+V3((e*.012,.012,0)),a],circle(.008,5)); tube(s,'iron/forged',[a+V3((-e*.05,0,.0)),a+V3((e*.012,0,-.01)),a+V3((e*.012,0,.035))],circle(.007,4))
            for x,how in((-end,front),(n-1+end,back)):
                if how=='drawn': tube(s,'rope/hemp',[surf(x*.985 if x<0 else x-.015,j/30)*1 for j in range(31)],circle(.011,5),up=(0,1,0))
        # a beam of hem along the open ends, so the cloth has a thickness you can see
        for x,how in((-end,front),(n-1+end,back)):
            if how=='open': tube(s,m,[surf(x,j/40) for j in range(41)] if s.pc else [surf(x,j/12) for j in range(13)],circle(.013,5),up=(0,1,0),rnd=.5)
def stowed(s,B,m):
    """the cloth folded up and lashed along the top of the load"""
    q=s.p.random(4); L=B['L']; x=.18*(q[0]-.5); K=16 if s.pc else 5; z=B['z'](1)+.10+.03*q[1]; tube(s,m,[(x+.03*math.sin(i*.9+q[2]*5),-L*.40+L*.80*i/K,z+.02*math.sin(i*1.7)) for i in range(K+1)],[(a*1.5,b*.9) for a,b in circle(.13,12 if s.pc else 7)],scale=lambda t:1+.10*math.sin(t*19)-.25*abs(2*t-1)**6)
    if s.pc: [tube(s,'rope/hemp',[(x+math.cos(a)*.215,y,z+math.sin(a)*.135) for a in [2*math.pi*i/16 for i in range(17)]],circle(.010,5),up=(0,1,0),loop=True) for y in(-L*.30,-L*.08,L*.12,L*.31)]
def lashed(s,B,m):
    """no hoops: the load heaped above the rails under a sheet, roped down to pegs along the sides"""
    q=s.p.random((12,4)); L=B['L']; zt=B['z'](1); X=B['w'](1)+.105; off=V3((s.off,4,0)); bumps=[(-L/2+L*(i+.5)/5,(q[i,0]-.5)*.5,.16+.34*q[i,1],.26+.16*q[i,2]) for i in range(5)]; R_=[-L*.36,-L*.12,L*.12,L*.36]
    def fn(a,c):
        y=-(L/2+.12)+(L+.24)*a; k=c*2-1; e=1 if k>0 else -1; f=abs(k); sk=max(0,(f-.78)/.22)      # f past .78 hangs down outside the boards
        x=e*X*min(1,f/.78); top=.095+.13*(1-(x/X)**4)*(1-abs(2*a-1)**6); top+=max(h*math.exp(-((y-by)/r)**4-((x-bx)/(r*1.15))**4) for by,bx,h,r in bumps)*(1-(abs(x)/X)**6); rope=min(abs(y-r) for r in R_); top-=.05*math.exp(-(rope/.05)**2)*(1-sk); n=noise.noise_vector(V3((x*3,y*3,1))+off)*.03+noise.noise_vector(V3((x*8,y*8,1))+off)*.012
        return V3((x+e*.02*sk+n.x*(1-sk*.5),y+n.y,zt+top-(.32+.05*math.cos(y*9))*sk+n.z))
    nu,nv={'pc':(64,40),'headset':(24,14),'hit':(28,18)}.get(s.t,(8,8)); cloth_(s,m,[[fn(i/nu,1-j/nv) for i in range(nu,-1,-1)][::-1] for j in range(nv,-1,-1)],both=s.full,dirt=lambda a,b,p:min(1,max(0,.10+.9*noise.noise(p*1.2+off)+.5*ss(.10,0,min(b,1-b)))),rnd=.55)
    if s.pc:
        for y in R_:
            a=(y+L/2+.12)/(L+.24); tube(s,'rope/hemp',[(X*-1.02,y,zt-.42)]+[fn(a,j/24)+V3((0,0,.012)) for j in range(1,24)]+[(X*1.02,y,zt-.42)],circle(.011,5),up=(0,1,0)); [tube(s,'iron/forged',[(e*(X-.10),y,zt-.42),(e*(X+.01),y,zt-.43),(e*(X+.01),y,zt-.38)],circle(.009,4)) for e in(-1,1)]
        for i in range(3): tube(s,'rope/hemp',[fn(((R_[i]+(R_[i+1]-R_[i])*j/16)+L/2+.12)/(L+.24),.12+.76*(j/16 if i%2 else 1-j/16))+V3((0,0,.014)) for j in range(17)],circle(.010,5))
def cabin(s,B):
    """a plank box instead of the cloth: no gap wider than a hand, and iron on the hatch"""
    w=s.wood; b='timber/brown'; L=B['L']; y0,y1=-L/2,L/2; z0=B['z'](1)+.05; h=B['h']*(.72 if B['roof']=='round' else .60); X=B['w'](1)+.03; q=s.p.random((40,3)); z1=z0+h
    for e in(-1,1):
        n=int(L/.19) if s.full else 1
        for i in range(n):
            y=y0+L*(i+.5)/n; hatch=s.full and abs(y-L*.12)<.21
            for a,c in(((z0-.10,z0+h*.38),(z0+h*.78,z1)) if hatch else ((z0-.10,z1),)): s.beam((e*(X-.0),y,a-.03*q[i%40][0]),(e*(X+.02),y,c),L/n-.007,.026,b,up=(e,0,0),ch=.003,segs=1)
        if s.full:
            [tube(s,'iron/forged',[(e*(X-.01),L*.12+d,z0+h*.34),(e*(X+.0),L*.12+d,z0+h*.82)],circle(.011,6)) for d in(-.15,-.05,.05,.15)]; s.beam((e*(X-.18),L*.12,z0+h*.58),(e*(X-.185),L*.12,z0+h*.585),.6,.6,'glass/dark',ch=0,segs=1) if 0 else None
            s.beam((e*(X+.24),L*.12-.24,z0+h*.86+.02),(e*(X+.24),L*.12+.24,z0+h*.86+.02),.42,.022,b,up=(e*.10,0,1),segs=1); [s.beam((e*(X+.02),L*.12+d,z0+h*.42),(e*(X+.36),L*.12+d,z0+h*.84),.03,.03,w,segs=1) for d in(-.20,.20)]      # the shutter, propped open
        for z in(z0+h*.12,z0+h*.92): s.beam((e*(X+.028),y0-.03,z),(e*(X+.034),y1+.03,z),.075,.034,w,up=(e,0,0),segs=3)
        if s.full: [tube(s,'iron/forged',[(e*(X+.018),y,z0-.10),(e*(X+.040),y,z0+h*.5),(e*(X+.040),y,z1)],box(.045,.010),up=(e,0,0)) for y in(y0+.05,0-.32,y1-.05)]
    pit=B['roof']!='round'; rise=.46 if pit else .30; top=lambda x:z1+rise*(1-(abs(x)/(X+.10) if pit else (x/(X+.10))**2))
    for y,e in((y0,-1),(y1,1)):
        n=8 if s.full else 1
        for i in range(n): x=-X+2*X*(i+.5)/n; s.beam((x,y+e*.004*q[i][1],z0-.10),(x,y,top(x)-.02 if s.full else z1+rise*.5),2*X/n-.007,.026,b,up=(0,e,0),ch=.003,segs=1)
        for z in(z0+h*.12,z0+h*.86): s.beam((-X*.98,y+e*.030,z),(X*.98,y+e*.030,z),.08,.034,w,up=(0,e,0),segs=2)
    y=y1+.045
    if s.full:                                                                                         # the door at the back: strap hinges and a bar in brackets
        [tube(s,'iron/forged',[(-.36,y+.005,z),(.30,y+.005,z)],box(.05,.010),up=(0,1,0)) for z in(z0+h*.30,z0+h*.70)]; s.beam((-.52,y+.03,z0+h*.5),(.52,y+.03,z0+h*.5),.09,.06,w,up=(0,1,0)); [tube(s,'iron/forged',[(x,y-.02,z0+h*.5-.07),(x,y+.075,z0+h*.5-.07),(x,y+.075,z0+h*.5+.05)],box(.04,.010),up=(1,0,0)) for x in(-.40,.40)]
    XX=X+.09; n=26 if s.pc else 10; ny=30 if s.pc else 8; pit and s.beam((0,y0-.16,top(0)+.012),(0,y1+.16,top(0)+.012),.09,.05,w,segs=4); off=V3((s.off,2,0)); m='cloth/waxed'                    # the roof: waxed cloth nailed down over planks, their edges showing through, battens to hold it
    def fn(a,c,lift=.0): x=XX*(1-2*a)*1.004; y=y0-.14+(L+.28)*c; pl=abs(math.sin(a*13*math.pi))**.35 if s.pc else 1; return V3((x,y,top(x)-.012+lift+.010*pl+.012*noise.noise(V3((x*3,y*3,0))+off)))
    P=[[fn(a/n,c/ny) for a in range(n+1)] for c in range(ny+1)]; cloth_(s,m,P[::-1],both=False,dirt=lambda a,b,p:min(1,max(0,.25+.8*noise.noise(p*1.1+off)+.5*ss(.12,0,min(a,1-a)))),rnd=.5); cloth_(s,b,[[p-V3((0,0,.03)) for p in r] for r in P],both=False,rnd=.4) if s.t!='far' else None
    for e in(-1,1): s.beam((e*(XX+.004),y0-.15,top(XX)-.03),(e*(XX+.004),y1+.15,top(XX)-.03),.028,.085,w,segs=4)
    for y_ in(y0-.145,y1+.145): tube(s,w,[(XX*(1-2*i/12),y_,top(XX*(1-2*i/12))-.028) for i in range(13)] if s.full else [(XX*(1-2*i/4),y_,top(XX*(1-2*i/4))-.028) for i in range(5)],box(.028,.08))
    if s.full: [s.beam((x,y0-.12,top(x)+.016),(x,y1+.12,top(x)+.016),.05,.022,w,up=((x*.6 if not pit else math.copysign(.6,x)),0,1),segs=4) for x in(-XX*.62,-XX*.2,XX*.2,XX*.62)]
    if s.pc: [tube(s,'iron/forged',[(-(X+.10)*math.cos(math.pi*i/12),y,top(-(X+.10)*math.cos(math.pi*i/12))+.034) for i in range(13)],box(.045,.008)) for y in(y0+.10,0.,y1-.10)]
def cargo(s,B,load,kind):
    q=s.p.random((40,6)); L=B['L']; zf=B['zf']+.018; y=L/2-.32; i=0; used=0
    if s.t=='far' and kind!='bare': return
    if kind in('boarded','lashed'): return
    while y>-L/2+.45 and i<9:
        a=q[i]; k=int(a[0]*4)
        if used/ L>load: break
        if k==0:
            n=1+int(a[1]*2.99)
            for j in range(n):
                for e in(-1,1): sack(s,(e*.235+.03*(a[2]-.5),y,zf+.205*j),.62,.42,.25,turn=90+12*(q[i+10+j][1 if e>0 else 2]-.5),seed=i+j*.3+e*.1,m='cloth/hessian')
            d=.62
        elif k==1: [barrel(s,(e*.23,y+.05*e*(a[2]-.5),zf),.58+.10*a[3],.205) for e in(-1,1)]; d=.48
        elif k==2: crate(s,(.05*(a[1]-.5),y,zf),.80,.46,.38+.1*a[2],turn=(a[3]-.5)*10); a[4]<.6 and sack(s,(.05,y,zf+.40+.1*a[2]),.6,.40,.24,turn=a[5]*40,seed=i,m='cloth/hessian'); d=.56
        else: [bale(s,(.02,y,zf+.33*j),.84,.44,.34,turn=(q[i+10+j][3]-.5)*14,seed=i+j,m=['cloth/wool','cloth/tilt','cloth/waxed'][int(q[i+10+j][4]*3)%3]) for j in range(1+int(a[1]*2))]; d=.54
        y-=d; used+=d; i+=1
def extras(s,B,kind,side,yf):
    L=B['L']; x,y,z=.52,-L/2-.02,B['z'](1)+(B['h']*(.62 if kind!='boarded' else .55) if kind!='lashed' else .12)
    if s.full: tube(s,'iron/forged',[(x,y+.10,z-.10),(x,y-.02,z-.02),(x,y-.26,z+.10),(x,y-.44,z+.10),(x,y-.50,z+.03),(x,y-.47,z-.04),(x,y-.42,z-.02)] if s.pc else [(x,y+.10,z-.10),(x,y-.26,z+.10),(x,y-.48,z)],circle(.013,6 if s.pc else 4),up=(1,0,0))
    if kind in('boarded','lashed') and s.pc: tube(s,'iron/forged',[(x,y-.045,z-.16),(x,y-.045,z+.05)],box(.05,.012),up=(0,1,0))
    s.hook((x,y-.45,z-.04))
    if side and not B['one']:                                                                                           # a water cask slung on the side, between the wheels
        b=.0; X=B['w'](.4)+.05; s.beam((side*(X+.17),b-.24,B['zf']-.02),(side*(X+.17),b+.24,B['zf']-.02),.30,.035,s.wood,segs=1); [s.beam((side*(B['hw']-.05),b+d,B['zf']-.15),(side*(X+.30),b+d,B['zf']-.05),.05,.06,s.wood,segs=1) for d in(-.2,.2)]; barrel(s,(side*(X+.17),b,B['zf']),.46,.165)
        if s.pc: [tube(s,'rope/hemp',[(side*(X-.04),b-.176,B['zf']+z_)]+[(side*(X+.17+.177*math.sin(a)),b-.177*math.cos(a),B['zf']+z_) for a in [math.pi*i/12 for i in range(13)]]+[(side*(X-.04),b+.176,B['zf']+z_)],circle(.010,5)) for z_ in(.17,.31)]
def fall(s,Rf,Rb,yf,yb,mud,L,cloth):
    """the front wheel on one side has gone: tip everything about the line between the wheel in front and the wheel behind on the other side, until the axle end finds the ground"""
    a,b=V3((-G,yf,0)),V3((G,yb,0)); ax=(b-a).normalized(); arm=V3((G+.14,yf,Rf-.05)); best=0.
    for i in range(1,60):
        M=Matrix.Rotation(math.radians(i*.6)*(-1),4,ax)
        if (a+M@(arm-a)).z<=-.03: best=-math.radians(i*.6); break
    M=Matrix.Rotation(best,4,ax) if best else Matrix.Rotation(math.radians(20),4,ax); s.warp(lambda p:a+M@(p-a)); q=s.p.random((12,4)); w=s.wood
    wheel(s,(G+.95,yf-.35,.16),Rf,(.34,-.16,1),10,w,start=q[0][0]*6,damp=mud,gone=(2,3) if q[0][1]<.7 else (6,))
    s.beam((.55,yf-1.6,.05),(-.25,yf-3.1,.045),.085,.09,w,taper=.8,segs=3,damp=.5)                                    # the rest of the pole
    for i in range(4): 
        if q[1+i][0]<.8: sack(s,(G+.35+.9*q[1+i][1],-.35+.55*i*.9,-.02),.60,.42,.24,turn=180*q[1+i][2],seed=30+i,slump=.9)
    barrel(s,(G+1.25,.55+.5*q[6][0],.19),.60,.20,A=(math.cos(q[6][1]*2),math.sin(q[6][1]*2),.02),damp=.6); q[7][0]<.6 and crate(s,(G+.75,L*.42,-.02),.62,.42,.36,turn=q[7][1]*90)
