"""Fen plants in clumps, to stand along a water's edge. Soft, so you push through them. They start a little below the ground, so a clump can stand in up to 0.3 m of water.
kind=reed: common reed, over head height, with plumes. kind=reedmace: strap leaves and brown poker heads. kind=sedge: a tussock on its own stool, knee to waist high.
dry=1 is the winter dress: straw, snapped stems, burst heads. wide: metres across. many: how thick it stands. blown: how far the wind has it over, always towards +x, so turn neighbours the same way. flat: the share that something has trodden or the wind has broken"""
from forge.structure import *
from forge.bench.growth import skin
SOFT=True
def build(s,kind='reed',dry=0,wide=1.8,tall=2.7,many=1.,blown=.18,flat=.06,size=1.):
    seed=int(s.p.integers(1,9999)); r=np.random.default_rng(seed); x_='-dry' if int(dry) else ''; every=dict(master=1,pc=1,headset=2,far=5)[s.t]; fat=dict(master=1.,pc=1.,headset=1.4,far=2.3)[s.t]; near=s.t in('master','pc'); fold=.12 if near else 0; dim=.62 if s.t=='far' else 1.; R=wide/2; ph=r.random()*50
    def spot(i,n):      # an uneven patch: thick in the middle, ragged at the edge
        a=i*2.39996+r.random()*.7; q=R*math.sqrt((i+.5)/n)*(1+.35*noise.noise(V3((math.cos(a)*1.3+ph,math.sin(a)*1.3,2.)))); return V3((math.cos(a)*q+r.normal()*.05,math.sin(a)*q+r.normal()*.05,0)),q/R
    def card(m,a,d,L,cell,q,k,wide_=1.,sag=0.,up=None):
        an=r2.random()*6.283; u=up or V3((math.cos(an),math.sin(an),.12)); o=V3((a.x,a.y,0)); o=(o.normalized() if o.length>1e-3 else V3((1,0,0)))*.6+V3((0,0,.7)); s.spray('leaf/'+m+x_,a,d,u,L,cell,wide_,sag,fold,1 if not sag else 3 if near else 2,o,float(np.clip(k,.10,1))*dim,float(np.clip(tone+.5*(r2.random()-.5),0,1)))
    tone=.5; r2=np.random.default_rng(seed+7)
    if kind=='reed':
        n=int(84*many*(wide/1.8)**2)
        for i in range(n):
            p,q=spot(i,n); h=tall*(.74+.34*r.random())*(1-.20*q*q); down=r.random()<flat; ln=blown*(.7+.6*r.random())+(.75+.4*r.random() if down else 0); an=r.normal()*.35+(r.random()*6.28 if down else 0); pl=r.random(); c=[int(r.integers(2)) for _ in range(5)]; tw=r.normal(size=3)*.05; tone=.25+.5*r.random(); w_=r.random()
            if i%every: continue
            a=p+V3((0,0,-.30)); m=max(2,round((h+.3)/.86)); L=(h+.3)/m; d=V3((tw[0],tw[1],1)).normalized(); b=V3((math.cos(an),math.sin(an),0))
            for j in range(m):
                t=(j+1)/m; d=(V3((tw[0],tw[1],1))+b*ln*(t**1.4)*1.3).normalized(); top=j==m-1; cell=(2 if pl<(.50 if tall>1.9 else .3) else 3) if top else c[j]; k=(.24+.76*t**1.2)*(.62+.38*q); card('reed',a,d,L*(1.03 if not top else 1.),cell,q,k,fat if not top else min(1.15,fat))
                a=a+d*L
        for i in range(int(n*.5)):      # what fell last year, lying at its feet
            p,q=spot(i,int(n*.5)); an=r.random()*6.28; tone=.1+.3*r.random(); e=r.random()
            if i%every or s.t=='far': continue
            u,v=x_,None; x_='-dry'; card('reed',p*.95+V3((0,0,.02+.10*e)),V3((math.cos(an),math.sin(an),.10+.25*e)),.55+.35*e,int(r2.integers(2)),q,.30+.3*q,1.,.25,V3((0,0,1))); x_=u
    elif kind=='reedmace':
        n=int(34*many*(wide/1.8)**2)
        for i in range(n):
            p,q=spot(i,n); h=tall*(.78+.30*r.random())*(1-.15*q); down=r.random()<flat; ln=blown*(.6+.6*r.random())+(.8 if down else 0); an=r.normal()*.35+(r.random()*6.28 if down else 0); hd=r.random(); hz=.80+.22*r.random(); tone=.25+.5*r.random(); c=int(r.integers(2)); b=V3((math.cos(an),math.sin(an),0)); e=r.normal(size=2)*.05
            if not(i%every):
                for k_ in range(2 if near else 1): card('reedmace',p+V3((0,0,-.28)),V3((e[0],e[1],1))+b*ln*.7,(h+.28)*(1-.12*k_),(c+k_)%2,q,(.42+.4*q),min(1.6,fat),ln*.35)
            if hd<.55 and (s.t!='far' or i%3==0):      # the head stands on its own stalk, just over the leaves
                H=h*hz*.86; d=(V3((e[1],e[0],1))+b*ln*.8).normalized(); L=min(.95,H*.55); a=p+V3((.03,.02,-.28)); f=a+d*(H+.28-L); g=2 if hd<(.20 if x_ else .46) else 3
                v,g_=skin([(a,.0048*fat),(a.lerp(f,.5),.0046*fat),(f+d*.03,.0044*fat)],4 if near else 3,0,1); s.add('bark/twig',v,g_,[(.2,y*.03) for z in g_ for y in z],.95 if x_ else .7,sky=.7)
                for k_ in range(2 if near else 1): card('reedmace',f,d,L,g,q,.85,1.,0.,V3((math.cos(k_*1.57+c),math.sin(k_*1.57+c),0)))
    else:
        n=max(1,round((wide/.9)**2*1.6)); hump=[]
        for i in range(n):
            p,q=spot(i,n) if n>1 else (V3(),0); h=tall*(.7+.45*r.random())*(1-.25*q); st=(.10+.22*r.random())*min(1,h); b=[r.random(3) for _ in range(int(17*many))]
            # the stool: years of its own dead leaves
            kk=dict(master=16,pc=12,headset=8,far=5)[s.t]; rr=.09+.09*h; P=[]; F=[]; U=[]
            for z in range(4):
                f=z/3; w=rr*(1.25-.55*f)*(1 if f<1 else .5)
                for j in range(kk): aa=j/kk*6.283; g=1+.22*noise.noise(V3((math.cos(aa)*2+ph+i,math.sin(aa)*2,z*.7))); P.append(p+V3((math.cos(aa)*w*g,math.sin(aa)*w*g,-.28+(st+.30)*f)))
            for z in range(3):
                for j in range(kk): F.append((z*kk+j,z*kk+(j+1)%kk,(z+1)*kk+(j+1)%kk,(z+1)*kk+j)); U+=[(j/kk*.6,z*.12),((j+1)/kk*.6,z*.12),((j+1)/kk*.6,z*.12+.12),(j/kk*.6,z*.12+.12)]
            F.append(tuple(3*kk+j for j in range(kk))); U+=[(.3+.1*math.cos(j),.3+.1*math.sin(j)) for j in range(kk)]; s.add('roof/thatch',P,F,U,.15,.1,.6)
            for j in range(0 if s.t=='far' else 11 if near else 6):      # its skirt of dead leaves
                an=j*2.4+r2.random(); o=V3((math.cos(an),math.sin(an),0)); keep=x_; x_='-dry'; tone=.1+.4*r2.random(); card('sedge',p+o*rr*.35+V3((0,0,st*.95)),o*.8+V3((0,0,.25-.5*r2.random())),h*(.42+.25*r2.random()),int(r2.integers(4)),q,.45,1.1,1.5,o*.2+V3((0,0,1))); x_=keep
            for j,(e0,e1,e2) in enumerate(b):
                if j%{'far':3,'headset':2}.get(s.t,1): continue
                an=j*2.4+e0; el=.10+.95*(j/len(b)); o=V3((math.cos(an),math.sin(an),0)); tone=.2+.6*e1; d=(o*math.sin(el)+V3((blown*.6,0,math.cos(el)))).normalized(); keep=x_
                if el>.75 and not x_: x_='-dry'      # the outside leaves are always last year's
                card('sedge',p+o*rr*.45*min(1,el)+V3((0,0,st*(1-.75*el*el)-.02)),d,h*(.78+.35*e2),int(e2*3.99),q,.50+.5*(1-el*.6),min(1.35,fat)*(.8+.3*e0),.35+.55*el,o*-.5+V3((0,0,1)) if e1<.5 else o.cross(V3((0,0,1)))+V3((0,0,.4))); x_=keep
    if size!=1: s.warp(lambda p:p*size)
def life(r,**fixed):
    k=fixed.get('kind') or str(r.choice(['reed','reedmace','sedge'])); hi=dict(reed=(1.7,3.3),reedmace=(1.5,2.4),sedge=(.5,1.15))[k]; L=dict(kind=k,dry=int(r.random()<.5),wide=round(float(r.uniform(.6,1.6) if k=='sedge' else r.uniform(1.,2.6)),2),tall=round(float(r.uniform(*hi)),2),many=round(float(r.uniform(.65,1.35)),2),blown=round(float(r.uniform(.05,.45)),2),flat=round(float(r.choice([.03,.06,.35])),2)); L.update(fixed); return L
