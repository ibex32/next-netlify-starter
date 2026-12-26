"""An open shed on posts over a slip, for keeping boats out of the weather and mending them. Its open end faces the water (the page's +z), and the slip runs out of it and down. The ground is 0 under the roof; the slip drops 1 m over the four metres in front, so stand it at the top of a bank. The back and the weather side may be shut in.
what=great (takes the Coldfen boat, 3.4 m wide and 10.8 long) | small (punts and skiffs) | lean (one slope, high side open) | robbed (half its cover has gone and nobody has put it back)"""
from forge.bench import *; from forge.bench.wright import trunk,windlass,barrel; from forge.bench.roof import roof; from forge.bench.wall import gable,planks; from forge.bench.growth import hurdle; from forge.bench.bent import pipe,lash
def life(r,what='',**k):
    what=what or pick(r,['great','great','small','lean','robbed']); big=what=='great' or(what=='robbed' and r.random()<.5)
    L=dict(what=what,W=u(r,4.3,4.8) if big else u(r,2.6,3.4),L=u(r,8.2,11.) if big else u(r,4.6,6.8),H=u(r,3.15,3.5) if big else u(r,2.05,2.5),cover=pick(r,['thatch','thatch','shingle']),wood=pick(r,['timber/weathered','timber/silver','timber/tarred']),mo=u(r,.1,.9),bald=u(r,0,.7),patch=u(r,0,.8),wonk=u(r,.15,1),left=pick(r,['open','boards','half','hurdle']),right=pick(r,['open','open','half','boards']),back=pick(r,['boards','boards','open']),winch=int(r.random()<.65),loft=u(r,.2,1))
    if what=='lean': L.update(cover='shingle',right='boards' if r.random()<.6 else 'hurdle',left='open')
    return L
def build(s,what='great',W=4.5,L=9.4,H=3.3,cover='thatch',wood='timber/weathered',mo=.4,bald=.2,patch=.3,wonk=.5,left='boards',right='open',back='boards',winch=1,loft=.6,front='open'):
    s.wood=wood if wood!='timber/tarred' else 'timber/weathered'; s.board=wood; s.cover=cover; s.mo,s.bald,s.patch=mo,bald,patch; s.tone=0.; hw,y0,y1=W/2,-L/2,L/2; lean=what=='lean'; n=max(3,round(L/2.4)+1); q=s.p.random((40,8)); post='timber/oak-silver' if wood=='timber/silver' else 'timber/oak-dark'
    ys=[y0+.25+(L-.5)*i/(n-1)+(q[i,7]-.5)*.22*(0<i<n-1) for i in range(n)]; z=H+.30; rise=min(2.18,hw*(1.0 if cover=='thatch' else .88)) if not lean else W*.42; T={}
    # ---- the frame: whole trunks for posts, squared plates and ties
    for i,y in enumerate(ys):
        for e in(-1,1):
            a=q[i*2+(e>0)]; top=H+(rise if lean and e<0 else 0)-.06; f=V3((e*(hw+(a[0]-.5)*.10*wonk),y+(a[1]-.5)*.14*wonk,-1.3)); h=V3((e*hw+(a[2]-.5)*.05,y,top)); trunk(s,f,h,.115+.035*a[3],post if a[6]<.55 else 'bark/oak' if a[6]<.75 else 'timber/oak-silver' if a[6]<.9 else 'timber/tarred',0,cut='timber/oak',bow=.05*wonk*(a[4]-.4),taper=.86,knots=.8,damp=.85,moss=.5*mo*(a[5]<.6),eat=.05 if i==0 else None,k=12); T[i,e]=h
    for e in(-1,1):      # plates, scarfed over the middle post
        zz=H+(rise if lean and e<0 else 0); m=n//2; g=[V3((e*hw,ys[0]-.42-.2*q[30,0],zz)),V3((e*hw,ys[m]+.12,zz+(q[30,1]-.5)*.05*wonk)),V3((e*hw,ys[-1]+.30+.1*q[30,2],zz))]; s.beam(g[0],g[1],.17,.19,s.wood,segs=3,damp=.1); s.beam(g[1]-V3((0,.26,.02)),g[2],.165,.185,s.wood,segs=3,damp=.1)
        for i,y in enumerate(ys):
            for d in(-1,1):
                if (i==0 and d<0) or(i==n-1 and d>0) or q[20+i,(d>0)+2*(e>0)]<.22: continue
                r_=.62; s.beam(V3((e*hw,y+d*.08,zz-.09-r_)),V3((e*hw,y+d*(r_+.05),zz-.09)),.075,.105,s.wood,up=(1,0,0),segs=2,damp=.1)
    ties=[]
    for i,y in enumerate(ys):
        if lean: a,b=V3((-hw-.2,y+.02,H+.06)),V3((hw+.22,y+.02,H+.10))
        else: a,b=V3((-hw-.24,y+(q[i,6]-.5)*.05,H+.17)),V3((hw+.24,y+(q[i+8,6]-.5)*.05,H+.17))
        s.beam(a,b,.15,.19,s.wood,segs=3,damp=.05); ties.append(a.lerp(b,.5))
        if not lean: s.beam(a.lerp(b,.5)+V3((0,0,.09)),V3((0,y,z+rise-.30)),.12,.12,s.wood,up=(0,1,0),segs=2); [s.beam(V3((e*.05,y,z+rise*.16)),V3((e*hw*.50,y,z+rise*.44)),.07,.10,s.wood,up=(0,1,0),segs=2) for e in(-1,1) if q[24+i,4+(e>0)]>.2]
    # ---- the roof. A robbed one keeps its cover at the back and shows its bones in front
    cut=y0+L*(.42+.2*q[31,0]) if what=='robbed' else y0-.15; K=dict(sag=.10+.16*wonk,over=.48,flare=.2)
    if lean: surf=roof(s,-hw-.12,cut,y1+.18,W+.12,z,rise,sides=(1,),spike=False,ridge=False,**K); sd=(1,)
    else: surf=roof(s,0,cut,y1+.18,hw,z,rise,spike=q[31,1]<.4 and cover!='thatch',**K); sd=(-1,1)
    bare=(lambda e,t,y,l=0:surf(e,t,max(cut,y),l)+V3((0,min(0,y-cut),0))); m=max(4,round(L/.62)); under=-.155 if cover!='thatch' else -.095
    for i in range(m+1):      # rafters: light poles, not one of them straight
        y=y0-.02+(L+.05)*i/m+(q[i%20,5]-.5)*.10; gone=y<cut and q[(i*3)%40,3]<.16
        for e in sd:
            if gone and q[(i*7)%40,2]<.6: continue
            if s.t=='far' and i%2: continue
            a,b=bare(e,.015,y,under),bare(e,.992,y+(q[(i*5)%40,1]-.5)*.05,under)
            if gone: b=a.lerp(b,.45); 
            s.beam(a,b,.075,.095,s.wood,up=(0,0,1),segs=3 if s.pc else 1,ch=.018,taper=.85,warp=.012)
    if what=='robbed':
        for e in sd:      # the laths that carried the cover, some hanging by one end
            for j in range(7):
                t=.07+.135*j; g=q[(j*5+(e>0)*3)%40]; a0=y0-.15+(1.3*g[0] if g[1]<.4 else 0); a,b=bare(e,t,a0,under+.075),bare(e,t+.01,cut+.05,under+.075); a.y=a0
                if g[2]<.22: a=b+(a-b)*.45+V3((0,0,-.5-.3*g[3]))
                s.beam(a,b,.045,.030,'timber/brown',up=(0,0,1),segs=2,ch=.006)
    if not lean:
        for e in(-1,1): s.beam(bare(e,.52,y0-.05,under-.115),bare(e,.52,y1+.05,under-.115),.10,.12,s.wood,up=(0,0,1),segs=3)
    # ---- what is shut in
    if back=='boards':
        planks(s,(-hw+.10,ys[-1]+.16,.05),(hw-.10,ys[-1]+.16,.05),H-.02,(0,1,0),wood,.21,gone=.10*wonk,bat=3)
        if not lean: gable(s,0,ys[-1]+.18,1,hw+.06,z-.02,rise+.05,fill='boards')
        else: [s.beam((x,ys[-1]+.18,H+.02),(x,ys[-1]+.18,z+rise*(.5-x/W)-.22),.225,.032,wood,up=(0,1,0),segs=1,ch=.004) for x in np.arange(-hw+.12,hw-.05,.235)]
    for e,k in((-1,left),(1,right)):
        out=V3((e,0,0)); x=e*(hw+.155)
        if k in('boards','half'):
            for i in range(n-1): planks(s,(x,ys[i]+.02,.06+.05*q[i,4]),(x,ys[i+1]-.02,.06),(H-.10+(rise if lean and e<0 else 0)) if k=='boards' else 1.15+.25*q[i,3],tuple(out),wood,.20,gone=.07+.16*wonk*q[i+3,2],bat=3 if k=='boards' else 2)
        if k=='hurdle': hurdle(s,[(x,ys[0]),(x+.03*e,(ys[0]+ys[-1])/2),(x,ys[-1])],H=1.35,gap=.40,fall=.3+.5*wonk)
    # ---- the slip: two runners with greased sleepers across them, level inside and falling away to the water
    fall=lambda y:.035 if y>y0+.4 else .035-(y0+.4-y)*.235; end=y0-4.; gw=min(.72,W*.2)
    for e in(-1,1):
        P=[V3((e*gw,y1-1.5,.0)),V3((e*gw,y0+.4,.0)),V3((e*(gw+.02),(y0+.4+end)/2,fall((y0+.4+end)/2)-.035)),V3((e*gw,end,fall(end)-.035))]
        for a,b in zip(P,P[1:]): s.beam(a-(b-a).normalized()*.06,b,.15,.13,'timber/tarred',segs=2,damp=.8,moss=.3*mo)
    y=y1-1.7; i=0
    while y>end+.1:
        g=q[(i*3+5)%40]; w=gw+.28+.22*g[0]; tilt=(g[1]-.5)*.10
        if not(g[2]<.10 and i>2): trunk(s,(-w,y+tilt,fall(y)+.085),(w,y-tilt,fall(y)+.085+.02*(g[3]-.5)),.055+.018*g[4],('timber/oak-dark' if g[6]<.5 else 'timber/oak-silver' if g[6]<.8 else 'timber/tarred') if y>y0-1.6 else 'timber/tarred',0,cut='timber/oak',taper=.92,bow=.012,damp=.5 if y>y0 else 1.,moss=0 if y>y0-1.6 else .5*mo,k=9)
        y-=.60+.16*g[5]; i+=1
    for y in(y0-1.9,end+.25):      # short piles that stop the runners sliding away
        for e in(-1,1): g=q[33,(e>0)+2*(y<y0-2)]; trunk(s,(e*(gw+.17),y,-1.9),(e*(gw+.17+.03*g),y,fall(y)+.16+.12*g),.075,'timber/tarred',0,cut='timber/tarred',damp=1,moss=.4*mo,k=9)
    # ---- what a boat shed is for
    if winch: windlass(s,((q[34,0]-.5)*.2,y1-.85,0),W=min(1.7,W*.42),rope=.3+.7*q[34,1])
    m=int(1+loft*5)
    for i in range(m):      # poles, oars and spare planks laid up over the ties
        g=q[(i*2+11)%40]; x=-hw*.72+1.44*hw*(i+.3+.5*g[0])/m; ln=min(L*.8,2.6+2.6*g[1]); a=ties[0].y+.05+(L-.6-ln)*g[2]; zt=(H+.17 if not lean else H+.08)+.10
        if abs(x)<.12: x+=.2
        if g[3]<.4: trunk(s,(x,a,zt+.035),(x+.12*(g[4]-.5),a+ln,zt+.035),.030,'bark/fir',0,cut='timber/oak',bow=.03,k=7,damp=0)
        elif g[3]<.7: b=V3((x+.10*(g[4]-.5),a+ln,zt+.03)); s.beam((x,a,zt+.03),b,.044,.044,'timber/brown',segs=2,ch=.014); s.beam(b-V3((0,.55,0)),b+V3((0,.15,0)),.15,.018,'timber/brown',segs=1,ch=.004,taper=1.1)
        else: [s.beam((x+.02*j,a+.2*j*g[5],zt+.017+.034*j),(x+.03,a+ln-.1*j,zt+.017+.034*j),.20,.030,'timber/brown',segs=2,ch=.004) for j in range(1+int(2*g[6]))]
    e=1 if q[35,0]<.5 else -1; c=T[1,e]; k=V3((c.x-e*.16,c.y,1.55))
    if s.full:      # a coil hung on a peg
        s.beam(k+V3((e*.06,0,.02)),k+V3((-e*.10,0,.06)),.03,.03,'timber/brown',up=(0,0,1),segs=1,ch=.008); pipe(s,[k+V3((-e*(.02+.012*(t%5)),math.sin(t*.9)*(.17+.012*(t%3)),-.22+math.cos(t*.9)*(.25+.012*(t%4)))) for t in range(30 if s.pc else 9)],.012,'rope/hemp',k=5 if s.pc else 3,n=2 if s.pc else 1)
    if q[35,1]<.7: barrel(s,(-e*(hw-.52),ys[-1]-.55-.6*q[35,2],0))
