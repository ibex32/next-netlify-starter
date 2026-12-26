"""Four metres of settlement wall: trunks set in the ground and hewn to a point, with a walk behind. Stands along x, outside faces -y. Lengths join end to end: the rails and the walk always meet at the same height, whatever has happened between. what=sound | sagging | patched | broken"""
from forge.bench import *; from forge.bench.wright import trunk; from forge.bench.bent import pipe
def life(r,**k): return dict(what=pick(r,['sound','sound','sagging','patched','broken']),H=u(r,4.9,5.5),thick=u(r,.27,.42),rag=u(r,.3,1),bark=u(r,0,.6),moss=u(r,.05,.9),wonk=u(r,.2,1),wood=pick(r,['timber/oak-dark','timber/oak-dark','timber/oak-brown','timber/oak-silver']),mend=int(r.random()*3))
def build(s,L=4.0,H=5.2,what='sound',thick=.34,rag=.6,bark=.2,moss=.3,wonk=.5,wood='timber/oak-dark',mend=1):
    q=s.p.random((26,10)); w=[]; s.wood='timber/weathered'; s.board='timber/brown'; s.mo=.3*moss
    for a in q:
        w.append(thick*(.72+.62*a[0]))
        if sum(w)>L-.12: break
    n=len(w); f=L/sum(w); w=[v*f for v in w]; x=-L/2; dip=lambda x:(.55*wonk*max(0,math.cos(x/L*3.1416))**1.5 if what=='sagging' else 0.); lost=2+int(q[0,9]*(n-5)); new={int(q[1+i,9]*n) for i in range(int(mend))}      # which one snapped or was taken out, and which were put in since
    for i,d in enumerate(w):
        a=q[i]; c=x+d/2; x+=d; edge=min(1,min(c+L/2,L/2-c)/.7); h=H*(1+(.03+.16*rag)*(a[1]-.62))-dip(c); R=d*.550; lean=(a[2]-.5)*.16*wonk*edge; out=(a[3]-.5)*.12*wonk-(.30*wonk*max(0,math.cos(c/L*3.1416)) if what=='sagging' else 0)*edge; own=wood if a[8]<.5 else 'timber/oak-dark' if a[8]<.74 else 'timber/oak-silver' if a[8]<.9 else 'timber/oak-brown'; m='bark/fir' if a[4]<bark*.7 else 'bark/oak' if a[4]<bark else own; fresh_=i in new and what!='sound' or(i in new and i%2==0)
        if what=='patched' and i in(lost,lost+1): h*=.42+.2*a[5]
        snap=what=='broken' and i==lost; h=h*(.45+.2*a[5]) if snap else h; trunk(s,(c,0,-.55),(c+lean,out,h),R,'timber/oak-brown' if fresh_ else m,0 if snap else .22+.55*a[6]**1.5,cut='timber/oak-worn' if fresh_ or snap else own,bow=.05*wonk*(a[7]-.3)*edge,moss=0 if fresh_ else moss*(.25+.6*a[5]),damp=.6,snap=snap)
    X=lambda i:-L/2+sum(w[:i])
    if what in('patched','broken'):      # boards across the hole, spiked on by lantern light
        x0,x1=X(lost)-.35,X(lost+(2 if what=='patched' else 1))+.35; z=1.7 if what=='broken' else 2.0; j=0
        while z<H-.75 and j<12: b=s.p.random(4); hh=.17+.10*b[0]; s.beam((x0-.25*b[1],-thick*.56-.03,z+.05*(b[2]-.5)),(x1+.25*b[3],-thick*.56-.03,z+.12*(b[2]-.5)),.045,hh,'timber/weathered' if j%3 else 'timber/silver',up=(0,0,1),segs=2,damp=.2,moss=.2*moss*(b[1]<.3)); z+=hh+.02+.05*(b[3]>.7); j+=1
        [s.p.random(4) for _ in range(12-j)]
    for j,z in enumerate((1.3,3.1)): t=.26+(thick-.34)*.5; g=dip(0)*.35; s.beam((-L/2,t,z),(0,t,z-g),.18,.17,s.wood,segs=3,damp=.2); s.beam((0,t,z-g),(L/2,t,z),.18,.17,s.wood,segs=3,damp=.2)
    s.beam((-L/2,1.35,3.55),(L/2,1.35,3.55),.18,.20,s.wood,segs=2)
    k=16 if s.full else 1; b=s.p.random((16,5))
    if k==1: s.beam((-L/2,.92,3.70),(L/2,.92,3.70),1.16,.05,s.board,up=(0,0,1),segs=1)
    else:
        for i in range(k):
            a=b[i]; xx=-L/2+L/k*(i+.5)
            if a[0]<.05*wonk and 1<i<14: continue
            s.beam((xx+(a[1]-.5)*.03,.30,3.70+.008*a[2]),(xx+(a[1]-.5)*.05,1.46+.20*a[3],3.70+.012*a[4]),L/k-.012,.05,s.board if a[2]<.8 else 'timber/silver',up=(0,0,1),segs=1,ch=.004,moss=.1)
    g=s.p.random((2,6))
    for i,e in enumerate((-1,1)):      # the legs go deep, because the ground behind a wall is seldom level
        a=g[i]; xx=e*(L/2-.6)+(a[0]-.5)*.35; s.beam((xx,1.35,-1.5),(xx+(a[1]-.5)*.06,1.35,4.70+.18*a[2]),.17+.03*a[3],.17,s.wood,up=(0,1,0),damp=.4); s.beam((xx,1.35,2.6),(xx,.4,3.5),.12,.12,s.wood,up=(1,0,0))
        if s.t!='far': s.beam((xx+.19*(a[4]-.5),2.78+.3*a[5],-1.3),(xx,1.42,2.8+.4*a[4]),.17,.16,s.wood,up=(1,0,0),damp=.5)
    s.beam((-L/2,1.35,4.55),(L/2,1.35,4.55),.09,.11,s.wood,segs=2)
