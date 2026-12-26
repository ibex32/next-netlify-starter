"""A kitchen bed in winter: earth heaped along rows, what is still standing in it, and whatever stops the hens. No two rows are full. edge=hurdle | boards | stones | open"""
from forge.bench import *; from forge.bench.growth import greens,hurdle,straws; from forge.bench.bent import pipe; from forge.bench import stone as ST
ROUND=60; SOIL='mud/peat'; CROPS=['cabbage','kale','leek','stump','bare']
def life(r,**k): return dict(W=u(r,1.5,3.4),D=u(r,1.1,2.1),edge=pick(r,['hurdle','boards','stones','open']),first=pick(r,CROPS[:3]),mix=u(r,0,1),gone=u(r,.1,.55),straw=u(r,0,.8),poles=int(r.random()<.35),skew=u(r,-.16,.16),worn=u(r,.1,1))
def build(s,W=2.4,D=1.6,edge='hurdle',first='cabbage',mix=.5,gone=.3,straw=.4,poles=0,skew=0,worn=.5):
    s.wood='timber/weathered'; s.board='timber/brown'; s.mo=.4*worn; n=max(2,round(D/.46)); hw,hd=W/2,D/2; off=s.off
    side=lambda x,y:(x+skew*y,y+.05*math.sin(x*1.3+off))      # nobody marked it out with a line
    def soil(a,b):
        x,y=(a-.5)*W,(b-.5)*D; m=min(1,(hw-abs(x))/.16)*min(1,(hd-abs(y))/.14); m=max(0,m); m=m*m*(3-2*m); row=.5+.5*math.cos((b*n-.5)*6.283); return (.075+.075*row*(1-.35*worn*abs(nz(x*1.1+off,y*.5,2)))+.020*nz(x*3+off,y*3,5)+(.022*nz(x*11+off,y*11,3)+.010*nz(x*27,y*27,off) if s.pc else 0))*m-.05*(1-m)
    def g(x,y): return max(-.02,soil((x-skew*y)/W+.5,y/D+.5))
    k=(int(W/.045),int(D/.045)) if s.pc else (int(W/.16),int(D/.11)) if s.t!='far' else (6,n*2)
    s.sheet(SOIL,lambda a,b:(lambda x,y,z:V3((*side(x,y),z)))((a-.5)*W*1.04,(b-.5)*D*1.04,soil(.5+(a-.5)*1.04,.5+(b-.5)*1.04)),*k,1.1,None,lambda a,b:.35+.3*math.sin(b*n*6.283),rnd=.35)
    P=[side(*p) for p in((-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd),(-hw,-hd))]
    if edge=='hurdle': gap=.5 if W>1.9 else .0; hurdle(s,[P[0],P[1],P[2],P[3],P[0]] if not gap else [(P[0][0]+gap,P[0][1]),P[1],P[2],P[3],P[0]],.24+.12*mix,fall=.3+.7*worn)
    elif edge=='boards':
        q=s.p.random((4,4))
        for i in range(4):
            a,b=V3((*P[i],.06)),V3((*P[i+1],.06)); d=(b-a).normalized(); o=V3((d.y,-d.x,0)); s.beam(a-d*.05*q[i,0]+V3((0,0,.03*q[i,1])),b+d*.06*q[i,2]-V3((0,0,.02)),.030,.19+.05*q[i,3],s.board,up=o.cross(d) if 0 else (0,0,1),segs=3,damp=.8,moss=.5*worn)
            for t in(.12,.5,.88)[:3 if (b-a).length>1.4 else 2]: p=a.lerp(b,t)+o*.045; s.beam(p-V3((0,0,.3)),p+V3((o.x*.02,o.y*.02,.13+.05*q[i,0])),.045,.045,s.wood,up=(0,1,0),ch=.01,segs=1,damp=.7)
    elif edge=='stones':
        for i in range(4):
            a,b=V3((*P[i],0)),V3((*P[i+1],0)); L=(b-a).length; d=(b-a)/L; o=V3((-d.y,d.x,0)); t=0
            while t<L-.08:
                q=s.p.random(6); l=.14+.17*q[0]; h=.11+.10*q[1]
                if q[2]>.06+.10*worn: ST.stone(s,a+d*(t+l/2)+o*(.05*(q[3]-.5))+V3((0,0,h*.32)),(d+o*.35*(q[4]-.5)).normalized(),(o-d*.35*(q[4]-.5)).normalized(),V3((.12*(q[5]-.5),.1*(q[4]-.5),1)).normalized(),l*.97,.13+.06*q[3],h,pick(s.r,['stone/field','stone/hewn','stone/mossy']) if s.t!='far' else 'stone/field',moss=.6*worn,damp=.6)
                t+=l
    q=s.p.random((n,24,5)); rq=s.p.random((n,2))
    for j in range(n):
        crop=first if rq[j,0]>mix*.8 else CROPS[int(rq[j,1]*5)%5]; y=-hd+D*(j+.5)/n; step=dict(cabbage=.44,kale=.40,leek=.19,stump=.42,bare=9)[crop]; m=int((W-.3)/step)
        for i in range(min(24,m)):
            a=q[j,i]; x=-hw+.2+step*(i+.5)+(a[0]-.5)*step*.35; yy=y+(a[1]-.5)*.09; c=crop
            if a[2]<gone: 
                if crop=='leek' or a[2]<gone*.55: continue
                c='stump'
            if s.t in('far','hit') and c in('leek','stump'): s.own(); continue
            xx,Y=side(x,yy); greens(s,(xx,Y,g(xx,Y)-.012),c,.72+.5*a[3]**1.3,.15+.5*a[4])
    if straw>.12 and s.full: straws(s,lambda x,y:g(x,y)-.035,W*.88,D*.88,int((330 if s.pc else 70)*W*D*straw))
    if poles:
        t=s.p.random((8,4)); m=4+int(t[7,0]*3); cx=(hw-.55)*(1 if t[7,1]<.5 else -1); top=V3((cx+.08,.03,1.75+.3*t[7,2]))
        for i in range(m): a=6.283*(i+.6*t[i,0])/m; f=V3((cx+math.cos(a)*.40,math.sin(a)*min(.40,hd-.2),-.15)); d=(top+V3(((t[i,1]-.5)*.07,(t[i,2]-.5)*.07,0))-f); s.beam(f,f+d*(1.05+.16*t[i,3]),.032,.030,'bark/willow',up=(0,1,0),ch=.008,segs=4,warp=.03,taper=.6)
        if s.full: [pipe(s,[top+V3((math.cos(b*.9)*(.046+.004*(b%3)),math.sin(b*.9)*(.046+.004*(b%2)),-.045+.0035*b)) for b in range(22)],.007,'rope/hemp',k=5 if s.pc else 3,n=1 if not s.pc else 2)]
