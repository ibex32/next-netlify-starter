"""A house for the Cluster. No two alike: life() decides what kind of house it is and what has happened to it since.
style=forest: stone foot. style=fen: up on piles, boarded against the wet. Every option has a sensible default, so build(s) alone still works."""
from forge.bench import *; from forge.bench.stone import chimney; from forge.bench.roof import roof; from forge.bench.wall import *
WALLS=dict(daub='plaster/rough',limewash='plaster/limewash',ochre='plaster/ochre',soot='plaster/soot'); STONE=dict(stone='stone/slates',mossstone='stone/mossy')
FRAMES=dict(few=(1.55,0,.30,0),square=(1.05,1,.25,0),close=(.56,0,.10,0),cross=(1.30,1,.78,.45),tall=(.95,0,.45,0))     # post spacing, middle rail, how often braced, how often crossed
pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q)
def life(r,style='forest'):
    """one life. r is a dice. Kinds come first, then numbers inside what that kind could be, then mishaps"""
    fen=style=='fen'; K=pick(r,['cottage','hut','longhouse','workshop','loft','cottage'] if fen else ['cottage','cottage','hut','longhouse','townhouse','townhouse','tallhouse','cornerhouse','cornerhouse','workshop','hall']); age=u(r,.1,1)
    B=dict(cottage=((4.3,5.6),(5.6,8.4),1,(2.0,2.5),(1.15,1.55)),hut=((3.3,4.0),(3.9,5.2),1,(1.8,2.05),(1.2,1.6)),longhouse=((5.0,6.2),(10.5,14.5),1,(1.9,2.3),(1.1,1.45)),townhouse=((4.4,5.8),(6.8,9.6),2,(2.2,2.6),(1.25,1.75)),tallhouse=((3.7,4.5),(4.6,6.6),3,(2.2,2.5),(1.4,1.9)),cornerhouse=((4.6,5.6),(7.0,9.4),2,(2.2,2.5),(1.2,1.6)),workshop=((5.0,6.4),(6.0,8.6),1,(2.4,2.9),(.85,1.2)),hall=((6.4,7.4),(11.0,14.0),1,(2.8,3.3),(1.3,1.6)),loft=((4.2,5.2),(5.6,7.6),2,(2.1,2.4),(1.1,1.5)))[K]
    W,D,H1=u(r,*B[0]),u(r,*B[1]),u(r,*B[3]); poor=K in('hut','cottage','longhouse'); wall=pick(r,['daub','daub','limewash','ochre','soot'])
    L=dict(style=style,kind=K,W=W,D=D,storeys=B[2],H1=H1,H2=u(r,1.85,2.2),jet=0. if K=='loft' else u(r,.0,.55),rise=round(W/2*u(r,*B[4]),2),cover=pick(r,['thatch','thatch','shingle'] if poor else ['shingle','slate','shingle','slate','thatch']),wood=pick(r,['timber/weathered','timber/silver','timber/weathered']),frame=pick(r,list(FRAMES)),
      wall1='boards' if fen or (K=='workshop' and r.random()<.7) else pick(r,['stone','stone','mossstone',wall,wall]) if B[2]>1 or K=='hall' else pick(r,[wall,wall,wall,'stone','boards']),wall2='boards' if K=='loft' else pick(r,[wall,wall,wall,'boards']),gab=pick(r,['boards','daub','boards']),
      wing=int(K=='cornerhouse' or (K=='hall' and r.random()<.5)),shed=int(r.random()<(.55 if poor or K=='workshop' else .3)),dormer=int(r.random()*3) if K in('townhouse','hall','cornerhouse','longhouse') and r.random()<.75 else 0,porch=int(r.random()<.3 and not fen),
      chim=pick(r,['none','ridge','end'] if poor else ['side','ridge','end','side']),moss=u(r,.05,.35+.6*age),bald=round(max(0,age-.45)*r.random()*.9,2),patch=u(r,0,.9) if r.random()<.45 else 0,shut=u(r,.05,.4),lit=u(r,.3,.85),tone=u(r,-.22,.2),
      lean=round((r.random()-.5)*.11*age,3),leany=round((r.random()-.5)*.05*age,3),twist=round((r.random()-.5)*1.6*age,2),sink=u(r,.02,.05+.22*age),bulge=u(r,.02,.04+.09*age),sag=u(r,.05,.10+.28*age),shore=int(age>.7 and r.random()<.6)); return L
def foot(s,W,D,z,deep=.95):
    x,y=W/2+.06,D/2+.06; P,L,T=s.path([(-x,-y),(x,-y),(x,y),(-x,y)],True); hh=z+deep+.02
    s.masonry(lambda l,h,d=0:P(l,h-deep,d+.05*(1-h/hh)),L,hh,'stone/mossy' if s.mo>.5 else 'stone/slates',turns=T,closed=True,course=(.17,.34),long_=(.24,.72),proud=.040,moss=lambda l,h:s.mo*(.8*(1-h/hh)+.2),damp=lambda l,h:1-h/hh*.6)
    s.sheet('stone/mortar',lambda q,v:V3((-x+2*x*q,-y+2*y*v,z+.018)),1,1,1.4)
def piles(s,W,D,z,door):
    x0,y0=-W/2,-D/2; X=split(W,1.7); Y=split(D,1.8); w0=s.wood
    for x in X:
        for y in Y: s.beam((x0+x,y0+y,-1.1),(x0+x+s.j(.03),y0+y,z+.05),.24,.24,w0,segs=2,damp=1,up=(0,1,0))
    for y in Y: s.beam((x0-.15,y0+y,z-.05),(-x0+.15,y0+y,z-.05),.20,.24,w0,segs=3,damp=.8)
    if s.full: [s.beam((x0+a,y0+D*q,.1),(x0+b,y0+D*q,z-.15),.10,.12,w0,segs=1,damp=.9) for q in(0,1) for a,b in((0,1.6),(W,W-1.6))]
    n=int((W+.1)/.24) if s.full else 1
    for i in range(n): w=(W+.4)/n; s.beam((x0-.2+w*(i+.5),y0-1.35-(s.r.random()*.12 if s.full else .06),z+.10),(x0-.2+w*(i+.5),y0+.06,z+.10),w-.012,.045,s.board,up=(0,0,1),segs=1,ch=.004,damp=.6,moss=.2*s.mo)
    for x in(x0-.1,-x0+.1): s.beam((x,y0-1.28,-1.0),(x,y0-1.28,z+1.0),.16,.16,w0,damp=.7,up=(0,1,0))
    s.beam((x0-.1,y0-1.28,z+.02),(-x0+.1,y0-1.28,z+.02),.16,.18,w0,segs=3,damp=.6); a=x0+.15 if door<0 else -x0-1.45; s.full and s.beam((a+1.5 if door<0 else x0-.1,y0-1.28,z+.95),(-x0+.1 if door<0 else a-.1,y0-1.28,z+.95),.09,.10,w0,segs=3)
    for i in range(5+int((z-1)/.2)): s.beam((a,y0-1.42-.24*i,z-.12-.20*i),(a+1.3,y0-1.42-.24*i,z-.12-.20*i),.27,.055,s.board,up=(0,0,1),segs=1,damp=.7,moss=.2*s.mo)
def body(s,W,D,z,H1,H2,storeys,jet,rise,sag,o,front=True,back=True,rback=0,spike=True):
    """one box of a house with its roof, standing where s.at put it. Front faces -y"""
    x0,y0=-W/2,-D/2; q=s.p.random(4); xd=(.55+q[0]*(W*.42-.55)); xd=xd if q[1]<.5 else W-xd-1.05; dr=(xd,xd+1.0+.12*q[2],.0,1.88+.1*q[2],'open' if q[3]<.16*(o['lit']>.3) else 'door'); lit,shut=o['lit'],o['shut']; F1,F2=o['wall1'],o['wall2']; fr=o['frame']
    sidesq=(((x0,y0,z),(1,0,0),(0,-1,0),W,front),((-x0,-y0,z),(-1,0,0),(0,1,0),W,back),((x0,-y0,z),(0,-1,0),(-1,0,0),D,True),((-x0,y0,z),(0,1,0),(1,0,0),D,True))
    for i,(a,b,c,L,on) in enumerate(sidesq):
        h=openings(s,L,H1,.85 if i==0 else .5,min(1,lit*(1.5 if i==0 else .8)),shut,dr if i==0 and o['door'] else None); h=([dr] if i==0 and o['door'] else [])+h
        if o.get('own'): h=o['own'][i]
        if on: wall(s,a,b,c,L,H1,h,F1,fr)
        else: s.p.random((40,5)); [s.p.random(6 if k[4] not in('door','open') else 2) for k in h]
    z2=z+H1; hw,hd=W/2,D/2
    for st in range(int(storeys)-1):
        hd+=jet; hw+=jet*.6; k=split(2*hw,.72 if s.full else 5)
        if jet>.12:
            for y,e in((-hd,-1),(hd,1)):
                for x in k: s.t!='far' and s.beam((-hw+x,y-e*.75,z2+.09),(-hw+x,y+e*.10,z2+.09),.15,.18,s.wood,segs=1,up=(0,0,1))
                if s.full:
                    for x in(-hw+.12,0,hw-.12): s.beam((x,y-e*(jet+.03),z2-.62),(x,y-e*.05,z2+.02),.12,.14,s.wood,segs=2,up=(1,0,0))
        s.sheet(s.board,lambda q,v:V3((-hw+2*hw*q,-hd+2*hd*v,z2+.03)),1,1,2.,flip=True); jet>.12 and s.sheet(s.board,lambda q,v:V3((-hw+2*hw*q,-hd-.04+(2*hd+.08)*v,z2+.190)),1,1,2.,uvs=(.31,.67)); z2+=.18; w2,d2=2*hw,2*hd      # and the floor on top of the joists, or you see in between their ends
        for i,(a,b,c,L,on) in enumerate((((-hw,-hd,z2),(1,0,0),(0,-1,0),w2,front),((hw,hd,z2),(-1,0,0),(0,1,0),w2,back),((-hw,hd,z2),(0,-1,0),(-1,0,0),d2,True),((hw,-hd,z2),(0,1,0),(1,0,0),d2,True))):
            h=openings(s,L,H2,.9 if i==0 else .55,lit*(1.2 if i==0 else .7),shut,lo=.70)
            if on: wall(s,a,b,c,L,H2,h,F2,fr)
            else: s.p.random((40,5)); [s.p.random(6) for k in h]
        z2+=H2
    ov=.30+.35*q[2]; e=.30+.3*q[0]; surf=roof(s,0,-hd-e,hd+(e if back else rback),hw,z2,rise,sag,over=ov,spike=spike); gf=o['gab'] if o['gab']=='boards' else F2 if F2 in WALLS else F1 if F1 in WALLS else 'daub'
    for y,k,on in((-hd,-1,True),(hd,1,back)): on and gable(s,0,y,k,hw,z2,rise,'lit' if q[3]>.8 else 'dark',gf)
    if o.get('own'): dr=o['own'][0][0]
    return dict(hw=hw,hd=hd,z2=z2,surf=surf,door=x0+(dr[0]+dr[1])/2,top=z2+rise)
def build(s,W=5.0,D=7.2,style='forest',kind='townhouse',H1=2.35,H2=2.05,jet=.30,rise=4.1,sag=.16,lit=.3,storeys=2,cover='shingle',wood='timber/weathered',frame='square',wall1='daub',wall2='daub',gab='boards',wing=0,shed=0,dormer=0,porch=0,chim='side',moss=.45,bald=0,patch=0,shut=.15,tone=0,lean=0,leany=0,twist=0,sink=.05,bulge=.03,shore=0,room=''):
    """room: the id of a room (room.py). The house is then built round it: same width and depth, same door and windows, the chimney over the same hearth, so you can walk in"""
    G=None
    if room: G=json.load(open(ROOT+f'things/{room}/asset.json'))['room']; W,D,H1=G['W']+.24,G['D']+.24,max(H1 if storeys<2 else 0,G['H']+.30); style='forest'; wing=shed=shore=0; lean=leany=twist=sink=0; bulge=.008
    s.cover,s.wood,s.mo,s.bald,s.patch,s.tone=cover,wood,moss,bald,patch,tone; s.board='timber/brown' if wood!='timber/silver' else 'timber/silver'; fen=style=='fen'; q=s.p.random(12); z=.30 if G else (.95+.5*q[0]) if fen else .30+.4*q[0]; o=dict(lit=lit,shut=shut,wall1=wall1,wall2=wall2,frame=frame,gab=gab,door=True); sd=1 if q[1]<.5 else -1
    if G:
        d=G['door']; e=.03; own=[[(W/2+d['p'][0]-d['w']/2,W/2+d['p'][0]+d['w']/2,.0,d['h']+e,'way')],[],[],[]]      # e: the room's floor lies this far above the footing
        for v in G['windows']: x,_,zz=v['p']; i,l={'back':(1,W/2-x),'left':(2,D/2+zz),'right':(3,D/2-zz)}[v['wall']]; own[i].append((l-v['w']/2,l+v['w']/2,v['p'][1]+e,v['p'][1]+v['h']+e,'gap'))
        o['own']=own; s.home=dict(room=room,floor=round(z+e,3))
    if fen: piles(s,W,D,z,-1 if q[2]<.5 else 1)
    else: foot(s,W,D,z)
    b=body(s,W,D,z,H1,H2,storeys,jet,rise,sag,o); xd=b['door']; s.step((xd,-D/2-.80,0) if not fen else ((-W/2+.80 if q[2]<.5 else W/2-.80),-D/2-1.62-.24*(5+int((z-1)/.2)),0))
    if not fen: s.block((xd,-D/2-.36,.02+z*.18),1.35,.60,.30+z*.3,rough=.02,moss=.3*moss,damp=.7); s.block((xd,-D/2-.16,z*.55),1.2,.36,z*.5+.1,rough=.02,moss=.2*moss,damp=.6)
    if wing:
        Ww=W*(.72+.2*q[3]); Lw=2.6+2.2*q[4]; yw=(q[5]-.5)*(D-Ww)*.9; r2=min(rise*.93,rise*Ww/W*1.05); D2=Lw+.8
        with s.at((sd*(W/2+Lw/2-.4),yw,0),90*sd): foot(s,Ww,D2,z) if not fen else [s.beam((x,y,-1.),(x,y,z+.05),.22,.22,s.wood,damp=1) for x in(-Ww/2,Ww/2) for y in(-D2/2,0)]; body(s,Ww,D2,z,H1,H2,storeys,jet*.5,r2,sag*.6,dict(o,door=False),back=False,rback=W*.5,spike=False)
    if shed:      # a lean-to that somebody added
        e=-sd; ws=1.5+.9*q[6]; Ls=min(D-.6,2.6+q[7]*4); yc=(q[8]-.5)*(D-Ls)*.9; z0=z-.05 if fen else .12; hs=1.45+.3*q[9]; r3=max(.35,min(z+H1-.12-(z0+hs),ws*.75)); xs=e*(W/2+ws); wl='boards' if q[10]<.7 or fen else wall1 if wall1 in WALLS or wall1 in STONE else 'boards'; m=STONE.get(wl) or WALLS.get(wl) or s.board
        ey=dict(a=yc-Ls/2,b=yc+Ls/2); hd2=openings(s,Ls,hs,.35,.1,.3,lo=.55); wall(s,(xs,ey['b'] if e<0 else ey['a'],z0),(0,-e*-1 if e>0 else -1,0),(e,0,0),Ls,hs,hd2,wl,'few')
        for y,k in((ey['a'],-1),(ey['b'],1)):
            n=int(ws/.2) if s.full else 1
            for i in range(n):
                a,c=ws*i/n,ws*(i+1)/n; ha,hc=[z0+hs+r3*(1-t/ws)-.05 for t in(a,c)]; xa,xc=e*(W/2+a),e*(W/2+c); V=[V3((xa,y,z0-.05)),V3((xc,y,z0-.05)),V3((xc,y,hc)),V3((xa,y,ha))]; fwd=(k<0)==(e>0); U=[(z0/2,a/2),(z0/2,c/2),(hc/2,c/2),(ha/2,a/2)]; s.add(m,V,[(0,1,2,3) if fwd else (3,2,1,0)],U if fwd else U[::-1],damp=.4)
            s.beam((xs,y,-.9),(xs,y,z0+hs),.16,.16,s.wood,up=(0,1,0),damp=.6)
        fen or s.block((e*(W/2+ws/2),yc,-.32),ws+.1,Ls+.1,.92,rough=.02,moss=.4*moss,damp=.8); roof(s,e*W/2,ey['a']-.2,ey['b']+.2,ws,z0+hs,r3,.05+sag*.4,over=.28,sides=(e,),spike=False,ridge=False,cover='shingle' if cover=='thatch' and q[11]<.6 else None)
    if dormer:
        for i in range(int(dormer)):
            dd=s.p.random(4); side=sd if (i%2==0)!=bool(wing) else -sd; yd=(dd[0]-.5)*D*.55 if dormer<2 else ((i-.5)*D*.42); A=b['surf'](side,.20+.12*dd[1],yd); w=1.0+.35*dd[2]; h=.95+.2*dd[3]; bk=min(2.6,b['hw']*.62)
            with s.at((A.x,A.y,A.z-.05),90*side):
                wall(s,(-w/2,0,0),(1,0,0),(0,-1,0),w,h,[(w/2-.32,w/2+.32,.28,.28+.55,'lit' if dd[0]>.45 else 'dark')],'boards','few'); [s.sheet(s.board,lambda q_,v,e=e:V3((e*w/2,bk*q_,h*v)),2,1,1.8,flip=e<0) for e in(-1,1)]; roof(s,0,-.28,bk,w/2,h,.55+.25*dd[2],.02,over=.2,spike=False); gable(s,0,-.01,-1,w/2,h,.55+.25*dd[2],'dark','boards')
    if porch and not fen:
        with s.at((xd,-D/2-jet*(storeys>1),0),-90):
            for y in(-.85,.85): s.beam((1.15,y,-.6),(1.15,y,z+1.92),.15,.15,s.wood,damp=.5,up=(0,1,0)); s.full and s.beam((1.15,y,z+1.2),(.05,y,z+1.95),.09,.10,s.wood)
            roof(s,0,-1.1,1.1,1.15,z+1.92,min(.75,z+H1-.05-(z+1.92)+.35),.03,over=.25,sides=(1,),spike=False,ridge=False,cover='shingle' if cover=='thatch' else None)
    cq=s.p.random(3); hw,hd,z2=b['hw'],b['hd'],b['z2']; cm='stone/slates' if cq[2]<.6 else 'stone/mossy'; bs=-1.0
    if G:      # over the hearth that is really there
        h=G['hearth']; X,_,Z=h['p']; t=z2+rise; (chimney(s,X,hd+.28,bs,t+.35+.4*cq[2],1.15,.75,m=cm) if h['wall']=='back' else chimney(s,(1 if X>0 else -1)*(hw+.30),-Z,bs,z2+rise*(.95+.12*cq[2]),m=cm))
    elif chim=='side': e=-sd if wing else (1 if cq[0]<.5 else -1); chimney(s,e*(hw+.30),(cq[1]-.5)*D*.44,bs,z2+rise*(.95+.12*cq[2]),m=cm)
    elif chim=='ridge': chimney(s,(cq[0]-.5)*.5,(cq[1]-.5)*D*.5,z2+rise*.45,z2+rise+.75+.5*cq[2],.72,.72,m=cm)
    elif chim=='end': chimney(s,(cq[0]-.5)*hw*.5,hd+.28,bs,z2+rise+.35+.5*cq[2],1.25,.75,m=cm)
    else: s.p.random(1); s.smokes((0,(cq[1]-.5)*D*.4,z2+rise+.1))
    if shore:      # and props, where it has started to go
        e=1 if lean>0 else -1
        for i in range(2): y=(i-.5)*D*.5+(cq[0]-.5); s.beam((e*(W/2+1.5+(ws if shed and e==-sd else 0)),y,-.3),(e*(hw+.12),y,z+H1*(.95 if storeys<2 else 1.3)),.19,.17,s.wood,up=(0,1,0),damp=.4)
    off=s.off; tw=math.radians(twist); sx,sy=(q[3]-.5)*2,(q[4]-.5)*2; ax,ay=W/2,D/2; sm=lambda t:0 if t<0 else 1 if t>1 else t*t*(3-2*t); N=noise.noise
    def settle(p):
        h=max(0,p.z); k=sm(h/1.6); a=tw*h*.35; x,y=p.x*math.cos(a)-p.y*math.sin(a),p.x*math.sin(a)+p.y*math.cos(a)
        return V3((x+lean*h*(.6+.06*h)+bulge*N(V3((p.y*.28+off,h*.3,1)))*k,y+leany*h+bulge*N(V3((p.x*.3+off,h*.3,7)))*k,p.z-k*sink*(.5+.5*max(-1,min(1,(p.x/ax*sx+p.y/ay*sy)*.6)))+bulge*.7*k*N(V3((p.x*.25,p.y*.22,off)))))
    s.warp(settle)
