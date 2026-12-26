"""Poles for drying fish in the wind. what=rail (crossed poles at each end and a long rail) | frame (four posts, several rails) | small (two crossed poles and a prop, by a door) | fallen (one end has gone down). Long side along x"""
from forge.bench import *; from forge.bench.wright import trunk; from forge.bench.bent import lash,pipe; from forge.bench.growth import fish
GRIME=0
def life(r,what='',**k):
    what=what or pick(r,['rail','rail','frame','small','fallen']); L=dict(what=what,W=u(r,2.6,4.6),H=u(r,1.75,2.25),wonk=u(r,.2,1),full=u(r,.25,1),catch=pick(r,['round','round','split','eel','mixed']),rails=1+int(r.random()*3),bark=u(r,0,1))
    if what=='small': L.update(W=u(r,1.2,1.8),H=u(r,1.35,1.7),rails=1+int(r.random()*2))
    if what=='frame': L.update(W=u(r,2.2,3.6),D=u(r,1.0,1.7),rails=3+int(r.random()*3))
    return L
def build(s,what='rail',W=3.6,H=2.,wonk=.5,full=.7,catch='round',rails=1,bark=.5,D=1.3):
    q=s.p.random((40,8)); at=iter(q); m=lambda a:'bark/fir' if a<bark else 'timber/oak-silver' if a<.6+.4*bark else 'timber/oak-dark'; R0=.040; hang=[]
    def pole(a,b,R=R0,g=None): g=next(at) if g is None else g; trunk(s,a,b,R*(.85+.35*g[0]),m(g[1]),0,cut='timber/oak',bow=(.015+.05*wonk)*(g[2]-.4)*(V3(b)-V3(a)).length/2.5,taper=.62+.2*g[3],knots=.8,damp=.25,k=9); return R*(.85+.35*g[0])
    def rail(a,b,R=.032): r_=pole(a,b,R); hang.append((V3(a),V3(b),r_))
    if what=='frame':
        P={}
        for i in(-1,1):
            for j in(-1,1): g=next(at); f=V3((i*W/2,j*D/2,-.5)); h=V3((i*W/2+(g[4]-.5)*.22*wonk,j*D/2+(g[5]-.5)*.22*wonk,H+.10+.22*g[6])); pole(f,h,.052,g); P[i,j]=lambda z,f=f,h=h:f.lerp(h,(z-f.z)/(h.z-f.z))
        for i in(-1,1):
            z=H-.05*q[39,3+(i>0)]; a,b=P[i,-1](z),P[i,1](z); o=V3((-i*.075,0,0)); d=(b-a).normalized(); pole(a+o-d*.22,b+o+d*.25,.040); [lash(s,p+o*.5,(0,0,1),d,.082) for p in(a,b)]; e=P[i,-1](.35)+V3((i*.07,0,0)); f=P[i,1](H*.86)+V3((i*.07,0,0)); pole(e-(f-e)*.06,f+(f-e)*.05,.030)
        for k in range(int(rails)): g=q[30+k]; y=-D/2+D*(k+.5)/rails+(g[0]-.5)*.08; z=H+.072; rail((-W/2-.25-.25*g[1],y+(g[2]-.5)*.12,z+(g[4]-.5)*.03),(W/2+.25+.25*g[3],y+(g[5]-.5)*.12,z+(g[6]-.5)*.03))
    else:
        T=[]; sp=.55 if what!='small' else .42
        for i in(-1,1):      # two poles crossed near the top at each end
            g,h=next(at),next(at); x=i*W/2; drop=.0; zc=H*(1+(g[4]-.5)*.05); wide=sp*(.85+.4*g[5]); up=1+(.20+.18*h[4])/H; f0,f1=V3((x-.04,-wide,-.30)),V3((x+.045,wide,-.30)); c0,c1=V3((x-.04+(g[6]-.5)*.1*wonk,0,zc)),V3((x+.045+(g[6]-.5)*.1*wonk,0,zc))
            if what=='fallen' and i==1: f0,c0=V3((x-.5,-wide*1.5,.05)),V3((x+.55,-.12,.16)); f1,c1=V3((x-.2,wide*1.1,.06)),V3((x+.75,.35,.10)); T.append(None); [pole(a,b+(b-a)*(up-1),.046,k_) for a,b,k_ in((f0,c0,g),(f1,c1,h))]; continue
            for a,b,k_ in((f0,c0,g),(f1,c1,h)): pole(a,b+(b-a)*(up-1),.046,k_)
            lash(s,(c0+c1)/2,c0-f0,c1-f1,.088); T.append((c0+c1)/2)
        g=next(at); A=T[0]+V3((-.30-.2*g[4],0,.090)); B=T[1]+V3((.30+.2*g[5],0,.090)) if T[1] else V3((W/2+.35,-.10,.075)); rail(A,B,.036); n=rails if what!='small' else rails-1
        if what=='fallen': n=0
        for k in range(int(n)-(what=='rail')):      # lower rails, tied along the sloping legs
            t=.24+.23*k; e=1 if k%2 else -1; z=H*(1-t); g=next(at); y=e*sp*(.95)*t*H/(H+.30)+e*.085; rail((-W/2-.18-.15*g[4],y,z+(g[5]-.5)*.05),(W/2+.18+.15*g[6],y,z+(g[7]-.5)*.05),.030); [lash(s,(i*W/2,y-e*.03,z),(1,0,0),(0,e*.3,-1),.072) for i in(-1,1)]
        if what!='fallen':      # a brace up to the rail, or it walks over in the wind
            g=next(at); i=1 if g[4]<.5 else -1; e=1 if g[5]<.5 else -1; top=A.lerp(B,.5-i*.12*g[6]); d=V3((0,e*.078,.0)); foot=V3((i*(W/2-.14),e*.16,-.12)); up=top+d; pole(foot,up+(up-foot).normalized()*.14,.030,g); lash(s,(top+up)/2,B-A,up-foot,.072)
    F=s.p.random((90,7)); n=0; soft_=s.t=='hit'
    for k,(a,b,R) in enumerate(hang):
        d=b-a; L=d.length; d=d/L; x=.42+.1*F[k,0]; side=V3((0,0,1)).cross(d).normalized(); bare=F[89-k,1]*.6
        while x<L-.42 and n<88:
            f=F[n]; n+=1; kind=catch if catch!='mixed' else ('round','split','eel')[int(f[0]*3)]; gap=dict(round=.13,split=.27,eel=.075)[kind]*(.85+.5*f[1]); p=a+d*x; x+=gap; room=p.z-.20
            if nz(x*1.1+k*7+bare*9,s.off,4)*.9+.5>full+.08 or f[2]>.55+.45*full: x+=gap*.6; continue      # some have been taken down already
            l=min(room,dict(round=.40+.26*f[3],split=.34+.16*f[3],eel=.48+.30*f[3])[kind]*(1 if what!='small' else .85))
            if l<.22: continue
            sw=((f[4]-.5)*.16,(f[5]-.5)*.10,0)
            if kind=='round':      # tied in pairs by the tail and thrown over the rail
                for e in(-1,1): fish(s,p+side*e*(R+.022)+V3((0,0,R*.55)),l*(1+.12*(f[6]-.5)*e),'round',face=side*e+d*.5*(f[4]-.5),lean=V3(sw)+side*e*.05)
                if s.full: s.tube('rope/hemp',[p+side*(R+.02)+V3((0,0,-.02)),p+side*(R*.8)+V3((0,0,R*.8)),p+V3((0,0,R+.008)),p-side*(R*.8)+V3((0,0,R*.8)),p-side*(R+.02)+V3((0,0,-.02))],.016,.010,side=tuple(d),seg=5)
            else:
                g=.05+.05*f[6]; fish(s,p-V3((0,0,R+g)),l,kind,face=side*(1 if f[5]<.5 else -1)+d*.6*(f[4]-.5),lean=sw)
                if s.pc or(s.full and kind=='split'): pipe(s,[p-V3((0,0,R+g+.02)),p+side*R-V3((0,0,.01)),p+V3((0,0,R+.004)),p-side*R-V3((0,0,.01)),p-V3((0,0,R+g+.02))],.0035,'rope/hemp',k=4 if s.pc else 3,n=1)
