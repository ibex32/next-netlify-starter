"""The inside of a house, seen from inside: floor, walls, beams, a window or two, a door and a hearth. Empty on purpose: dress.js fills it.
It writes room into asset.json: where the door, windows and fire are, how high the beams hang, so the set designer knows the space."""
from forge.structure import *; from forge.assets.house import wall,window,reveal,door,cut,WALLS,STONE
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q)
def life(r,size=None):
    K=pick(r,['hut','cottage','cottage','hall','chamber','workshop']); W,D,H={'hut':((3.2,3.9),(3.6,4.4),(1.95,2.1)),'cottage':((3.8,4.8),(4.4,5.6),(2.05,2.3)),'hall':((5.0,6.0),(6.0,7.4),(2.6,3.0)),'chamber':((3.4,4.2),(3.6,4.6),(2.1,2.35)),'workshop':((4.2,5.2),(4.8,6.0),(2.3,2.6))}[K]
    return dict(kind=K,W=u(r,*W),D=u(r,*D),H=u(r,*H),floor=pick(r,['boards','boards','flags','earth'] if K!='hall' else ['flags','boards']),wall1=pick(r,['daub','limewash','ochre','soot','limewash']),low=pick(r,['none','none','boards','stone']),wood=pick(r,['timber/weathered','timber/brown','timber/worn']),frame=pick(r,['few','square','tall','cross']),joist=u(r,.52,.85),hearth=pick(r,['back','left','right']),hw=u(r,1.25,2.1),hh=u(r,1.0,1.35),hood=pick(r,['breast','breast','hood']),win=1+int(r.random()*2),sag=u(r,.01,.06),lit=1)
def build(s,kind='cottage',W=4.4,D=5.,H=2.2,floor='boards',wall1='daub',low='none',wood='timber/weathered',frame='square',joist=.65,hearth='back',hw=1.7,hh=1.2,hood='breast',win=1,sag=.03,lit=1):
    s.fine=True; s.wood=wood; s.board='timber/brown'; s.wide_oak=1; s.mo=0; s.bald=0; s.patch=0; q=s.p.random(16); x0,y0=-W/2,-D/2; N=lambda x,y,f=1.:noise.noise(V3((x*f+s.off,y*f,s.off)))
    # floor
    if floor=='boards':
        n=int(W/.22) if s.pc else int(W/.3) if s.full else 1; w=W/n
        for i in range(n):
            y=y0; cuts=[y0,y0+D*(.25+.5*s.r.random()),-y0] if s.full else [y0,-y0]
            for a,b in zip(cuts,cuts[1:]): s.beam((x0+w*(i+.5),a+.002,-.02+s.j(.0025)*s.full),(x0+w*(i+.5),b-.002,-.02+s.j(.0025)*s.full),w-.006*s.full,.04,'timber/worn',up=(0,0,1),segs=1,ch=.004,ends=False)
    elif floor=='flags': s.flags(x0,-x0,y0,-y0)
    else:      # trodden earth: hollow where people walk, never swept level into the corners
        k=(int(W/.11),int(D/.11)) if s.pc else (10,12) if s.full else (6,6); s.sheet('mud/trench',lambda a,b:(x0+W*a,y0+D*b,.022*N(x0+W*a,y0+D*b,.9)+((.012*N(x0+W*a,y0+D*b,3.1)+.005*N(x0+W*a,y0+D*b,8.)+.030*max(0,1-min(a*W,(1-a)*W,b*D,(1-b)*D)/.35)**2) if s.full else 0)),*k,1.8)
    # openings: door in the front wall, windows where there is wall left
    xd=(.5+q[0]*.6) if q[1]<.5 else W-1.45-q[0]*.6; dr=(xd,xd+.95,.0,min(H-.18,1.86),'way'); F=[dr]; wz=(.92,1.52+.12*q[2]); wins=[]
    side={'back':['left','right'],'left':['right','back'],'right':['left','back']}[hearth]; hs=dict(back=[],left=[],right=[])
    for i,sd in enumerate(side[:int(win)]): L=W if sd=='back' else D; c=L*(.38+.24*q[3+i]); ww=.62+.35*q[5+i]; hs[sd].append((c-ww/2,c+ww/2,*wz,'dark')); wins.append((sd,c,ww))
    Wl=dict(front=((-x0,y0,0),(-1,0,0),(0,1,0),W,F),back=((x0,-y0,0),(1,0,0),(0,-1,0),W,hs['back']),left=((x0,y0,0),(0,1,0),(1,0,0),D,hs['left']),right=((-x0,-y0,0),(0,-1,0),(-1,0,0),D,hs['right']))
    for k,(o,dx,out,L,h) in Wl.items():
        wall(s,o,dx,out,L,H+.09,h,wall1,frame); o,dx,out=V3(o),V3(dx),V3(out)
        if low!='none':      # a lower part of boards or stone, against splashes and backs of benches
            hz=.78; holes=[x for x in h if x[2]<hz]; P=lambda x,z,d=0:o+dx*x+V3((0,0,z))+out*d
            for a,b,c,d in (cut([(0,L,0,hz)],holes[0]) if holes else [(0,L,0,hz)]):
                if low=='boards': n=max(1,int((b-a)/.17)) if s.full else 1; [s.beam(P(a+(b-a)*(i+.5)/n,c,.138),P(a+(b-a)*(i+.5)/n,d,.138),(b-a)/n-.005,.022,s.board,up=out,segs=1,ch=.003) for i in range(n)]
                else: s.masonry(lambda l,z,e=0,a=a,c=c:P(a+l,c+z,.118+e),b-a,d-c,course=(.10,.19),long_=(.15,.40),proud=.022)
                s.beam(P(a,d+.02,.125),P(b,d+.02,.125),.05,.085,up=out,segs=1)
    for sd,c,ww in wins:      # the sill is deep enough to put things on
        o,dx,out=[V3(v) for v in Wl[sd][:3]]; a,b=o+dx*(c-ww/2+.05)-out*.05,o+dx*(c+ww/2-.05)+out*.17; s.top(min(a.x,b.x),max(a.x,b.x),min(a.y,b.y),max(a.y,b.y),wz[0]+.05,'sill')
    # beams, and the boards of the floor above
    n=max(2,int(D/joist)); z=H; big=W>4.3; Z=lambda y:z-sag*math.sin(math.pi*(y-y0)/D); by=[]
    for i in range(n): y=y0+D*(i+.5)/n; by.append(round(-y,2)); s.beam((x0,y,Z(y)-.02+s.j(.006)*s.full),(-x0,y,Z(y)-.02+s.j(.006)*s.full),.13+.03*s.r.random(),.17,wood,up=(0,0,1),segs=3,ch=.012)
    if big: s.beam((0,y0,z-.20),(0,-y0,z-.20),.26,.26,wood,up=(0,0,1),segs=4,ch=.022)
    m=int(W/.24) if s.full else 1
    for i in range(m): s.beam((x0+W*(i+.5)/m,y0,z+.075),(x0+W*(i+.5)/m,-y0,z+.075),W/m-.006,.025,s.board,up=(0,0,1),segs=1,ch=.003,ends=False)
    # hearth
    L=W if hearth=='back' else D; cx=(L-hw)*(.30+.4*q[8])+hw/2; o,dx,out=[V3(v) for v in Wl[hearth][:3]]; dep=.52; jam=.24; st='stone/slates' if q[9]<.6 else 'stone/hewn'; P=lambda x,z,d=0:o+dx*(cx+x)+V3((0,0,z))+out*d
    def face(m,f,nu,nv,sz=2.2,**k): s.sheet(m,f,nu if s.pc else max(1,nu//3),nv if s.pc else max(1,nv//3),sz,**k)
    R=lambda a,b:.022*N(a,b,3.5) if s.pc else 0; ho=hw/2+jam; top=H-.03
    V2=lambda x,d:tuple(P(x,0,d))[:2]
    def laid(pts,z0,h,dark=None,**k): Q,L_,T=s.path([V2(*p) for p in pts]); s.masonry(Q,L_,h,st,turns=T,z0=z0,dark=dark,**k)
    b_=.10; soot=lambda inner:(lambda l,z:(.95 if inner(l) else .12*(z>hh*.8)))      # black where the fire can reach
    laid([(hw/2,b_),(hw/2,dep),(ho,dep),(ho,0)],0,hh+.02,soot(lambda l:l<dep-b_-.05)); laid([(-ho,0),(-ho,dep),(-hw/2,dep),(-hw/2,b_)],0,hh+.02,soot(lambda l:l>dep+jam+.05))
    laid([(-hw/2-.02,.185),(hw/2+.02,.185)],0,hh+.3,lambda l,z:1.,proud=.022); s.sheet('timber/charred',lambda i,j:P(-hw/2+hw*i,hh+.3,dep*(1-j)),1,1,1.)
    s.beam(P(-ho-.06,hh+.11,dep-.02),P(ho+.06,hh+.11,dep-.02),.24,.22,wood,up=out,segs=3,ch=.02)
    if hood=='breast': br=.16; laid([(-ho,0),(-ho,dep-br),(ho,dep-br),(ho,0)],hh+.22,top-hh-.22,lambda l,z:.75*max(0,1-abs(l-(dep-br+ho))/(hw*.33))*max(0,1-z/.5)); mant=hh+.22
    else: face(WALLS[wall1],lambda i,j:P((-ho+2*ho*i)*(1-.45*j),hh+.22+(top-hh-.22)*j,(dep+.05)*(1-.55*j)+(.016*N(i*4,j*3,1.2)+.006*N(i*9,j*7,1.5))*(s.full)),18,10,1.8); [face(WALLS[wall1],lambda i,j,e=e:P(e*ho*(1-.45*j),hh+.22+(top-hh-.22)*j,(dep+.05)*(1-.55*j)*(i if e<0 else 1-i)),2,4,1.8) for e in(-1,1)]; mant=hh+.22
    s.beam(P(-ho-.10,mant+.02,dep-.03),P(ho+.10,mant+.02,dep-.03),.20,.045,wood,up=(0,0,1),segs=2)      # the mantel
    q5=s.own().random(6); n5=3+int(q5[0]*2) if s.full else 1; cs=np.cumsum([0]+[.7+.6*v for v in q5[1:1+n5]]); cs=cs/cs[-1]*(2*ho+.2)-ho-.1      # hearth stones, worn by a few hundred years of kneeling
    for a,b in zip(cs,cs[1:]): w=b-a-.010; g=P((a+b)/2,.004,(dep+.38)/2); X=abs(dx.x)>.5; s.slab(g,w if X else dep+.38,dep+.38 if X else w,.07,m='stone/face-dark' if s.full else 'stone/laid',tip=.012,worn=.010)
    # ash, embers and logs
    lx=lambda x,z,d:P(x,z,d); face('ground/ash',lambda i,j:P((i-.5)*hw*.72,.045+.05*math.sin(math.pi*i)*math.sin(math.pi*j)+.01*N(i*4,j*4),.19+(dep-.22)*j),16,9,.8)
    from forge.assets.yard import log
    for i in range(4 if s.t!='far' else 2): a=s.p.random(5); y=.10+.05*(i>1); log(s,lx(-.30+.12*a[0],y,.28+.10*(i%2)+.03*a[1]),lx(.30-.1*a[2],y+.05*(a[3]-.4),.27+.11*((i+1)%2)+.03*a[4]),.042+.018*a[1],s.r.random()*3,9 if s.pc else 5,bark='timber/charred')
    c=P(0,.16,.35); s.flame(c,.34); s.hook(P(0,hh+.16,.37)); s.top(*[v for v in (min(P(-ho,0,dep-.10).x,P(ho,0,dep+.04).x),max(P(-ho,0,dep-.10).x,P(ho,0,dep+.04).x),min(P(-ho,0,dep-.10).y,P(ho,0,dep+.04).y),max(P(-ho,0,dep-.10).y,P(ho,0,dep+.04).y))],mant+.042,'mantel')
    v=lambda p:[round(p.x,3),round(p.z,3),round(-p.y,3)]; Wx=dict(front=(0,-1),back=(0,1),left=(1,0),right=(-1,0))      # three.js way: which way each wall faces, (x,z)
    s.room=dict(skin=.165 if low!='none' else .14,W=W,D=D,H=H,kind=kind,floor=floor,beams=by,beamY=round(H-.13,2),big=big,door=dict(p=v(V3((-x0-(dr[0]+dr[1])/2,y0,0))),w=.95,h=round(dr[3],3),wall='front'),windows=[dict(wall=a,p=v(V3(Wl[a][0])+V3(Wl[a][1])*c+V3((0,0,wz[0]))),w=ww,h=round(wz[1]-wz[0],3)) for a,c,ww in wins],hearth=dict(wall=hearth,p=v(P(0,0,0)),w=round(2*ho,2),deep=round(dep+.38,2),fire=v(c),mantel=round(mant+.042,3),inside=round(hh,2)))
