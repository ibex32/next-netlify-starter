"""Every look in materials/ that is not a scan is made here. Run from the kit folder: python3 recipes/materials.py [stand-to art folder]"""
import sys; sys.path.insert(0,'recipes'); from noise import *
S=1024; A=sys.argv[1] if len(sys.argv)>1 else None
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)/S
# timber: three looks cut from the oak sheet, laid as four boards
sh={k:cv2.imread(f'sheets/oak_{k}.png') for k in('c','n','orm')}; R=2048//8
for nm,rows in(('tarred',(0,1,2,0)),('bare',(3,4,5,3)),('worn',(6,6,6,6))):
    for k in sh:
        im=np.vstack([np.roll(sh[k][r*R:(r+1)*R],[0,300,900,1500][i],1) for i,r in enumerate(rows)]); im=cv2.resize(im,(2048,512) if 0 else (S,S//1),interpolation=cv2.INTER_AREA); cv2.imwrite(f'materials/timber-{nm}_{k}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,86])
# stone: dressed granite, courses of 40 cm
co=5; hh=np.zeros((S,S),np.float32); tone=np.zeros((S,S),np.float32); r=np.random.default_rng(5); wob=(fbm(6,S,S,31)-.5)*.018
for c in range(co):
    n=3; off=r.random(); y=(yy+wob)*co-c; m=(y>=0)&(y<1) if c else (y<1)&(y>=0)|(y>=co); y=np.where(y>=co,y-co,y); w=np.cumsum([0]+list(.8+.4*r.random(n))); w=w/w[-1]; u=(xx+off+wob*.7)%1
    for i in range(n):
        q=(u-w[i])/(w[i+1]-w[i]); s=m&(q>=0)&(q<1); ex=np.minimum(q,1-q)*(w[i+1]-w[i])*2; ey=np.minimum(y,1-y)*.4; e=np.minimum(ex,ey); hh=np.where(s,.016*sm(.004,.02,e)+.004*r.random(),hh); tone=np.where(s,r.random(),tone)
grit=fbm(170,S,S,40,2); spk=tile(400,400,S,S,44); wv=fbm(8,S,S,41); hh+=.0016*grit+.004*(wv-.5)
C=mix(hx('#6f6e6b'),hx('#8f8a82'),tone*.6+wv*.4); C=mix(C,hx('#2f2e2e'),sm(.70,.80,spk)*.75); C=mix(C,hx('#c3beb4'),sm(.24,.14,spk)*.6); C=mix(C,hx('#4a4a3c'),sm(.5,.8,fbm(5,S,S,47))*.45); joint=sm(.012,.004,hh); C=mix(C,hx('#4d483f'),joint)
save('stone-granite',C,hh,.82-.2*sm(.24,.14,spk)+.1*joint,(2,2))
# iron: forged. Hammer dents, black scale, rust where the scale has gone
d1,d2,w=cells(196,S,S,8); dent=.0011*np.minimum(d1,.75)**2; ru=fbm(13,S,S,60,5); fr=fbm(70,S,S,61,3); rust=sm(.50,.70,ru*.62+fr*.38)*.9; h=dent+.00012*fr+rust*.00035*fbm(140,S,S,63,2); sc=fbm(20,S,S,66)
C=mix(hx('#3a3a3d'),hx('#57565a'),sc); C=mix(C,mix(hx('#35211a'),hx('#5f3c26'),fbm(90,S,S,64,2)),rust*.92); save('iron-forged',C,h,.42+.18*sc+.42*rust,(.5,.5),metal=.92*(1-rust),cavk=1.4)
# cloth: a twill for coats, a plain weave for sails
N=96; a=xx*N; b=yy*N; tw=((a+b)%4)<2; th=np.where(tw,np.abs(np.sin(np.pi*b)),np.abs(np.sin(np.pi*a))); fz=fbm(200,S,S,70,2); wr=fbm(4,S,S,72); h=.00045*th**.6+.0005*fz+.004*(wr-.5)
C=mix(hx('#23241f'),hx('#4b4a41'),.35*th+.65*fz); C=mix(C,hx('#5a5142'),sm(.55,.85,fbm(9,S,S,74))*.35); save('cloth-wool',C,h,.96-.04*fz,(.4,.4),nk=.7,cavk=2)
N=128; a=xx*N; b=yy*N; ov=((np.floor(a)+np.floor(b))%2)<1; th=np.where(ov,np.abs(np.sin(np.pi*b)),np.abs(np.sin(np.pi*a))); seam=np.minimum(np.abs(((yy*2)%1)-.5),1)*.6; se=sm(.016,.010,seam); st=sm(.0025,.001,np.abs(seam-.012))*(np.sin(xx*2*np.pi*60)>-.2); wr=fbm(4,S,S,81); h=.0004*th+.0012*se+.0006*st+.008*(wr-.5)
C=mix(hx('#8a7f66'),hx('#b8ad92'),.5*th+.5*wr); C=mix(C,hx('#5a4a33'),sm(.5,.85,fbm(5,S,S,83))*.55); C=mix(C,hx('#4a3a26'),st*.6); save('cloth-sail',C,h,.93-.05*th,(1.2,1.2),nk=.8,cavk=1.2)
# rope: three strands, one metre along, once round
ph=(xx*14+yy)%1 if 0 else (xx*12+yy*3)%1; sd=np.sqrt(np.clip(1-(ph*2-1)**2,0,1)); ya=.5+.5*np.sin((xx*12*7-yy*9)*2*np.pi); fi=tile(S//2,S//3,S,S,90); h=.0065*sd+.0007*ya+.0007*fi; C=hx('#8d7a58')*(.22+.78*sd[...,None])*(.7+.5*fi[...,None]); C=mix(C,hx('#4c4232'),sm(.5,.8,fbm(4,S,S,92))*.5); save('rope-hemp',C,h,.95+0*h,(1,.12),nk=.16,cavk=.5)
# mud: cut peat. Black, wet, full of old roots
fb=np.zeros((S,S),np.float32); r=np.random.default_rng(3)
for i in range(420):
    x,y=r.random(2)*S; an=(r.random()-.5)*1.1; L=60+r.random()*200; p=[]
    for k in range(9): p.append((x,y)); x+=np.cos(an)*L/8; y+=np.sin(an)*L/8; an+=(r.random()-.5)*.5
    p=np.array(p); t=1+int(r.random()**3*4); v=.35+.65*r.random()
    for dx in(-S,0,S):
        for dy in(-S,0,S): cv2.polylines(fb,[(p+[dx,dy]).astype(np.int32)],False,float(v),t,cv2.LINE_AA)
lay=fbm(26,S,S,101,3,.25); cl=fbm(12,S,S,103); h=.006*lay+.012*(cl-.5)+.0016*blur(fb,.8); C=mix(hx('#120d09'),hx('#33251a'),lay*.6+cl*.4); C=mix(C,hx('#6a4f33'),blur(fb,.6)*.55); save('mud-peat',C,h,.62+.3*lay-.12*cl,(1,1),cavk=.5)
# sand: rippled by the tide
wp=fbm(4,S,S,110,3); rp=.5+.5*np.sin((yy*14+wp*2.4)*2*np.pi); gr=tile(500,500,S,S,113); h=.011*rp**1.4+.0009*gr+.005*(fbm(8,S,S,112)-.5); C=mix(hx('#877d68'),hx('#b7ab90'),rp*.55+gr*.45); C=mix(C,hx('#3d3830'),sm(.86,.95,tile(260,260,S,S,114))*.6); save('sand-ripple',C,h,.9-.35*(1-rp)**2,(2,2),cavk=.3)
# snow: soft, with a crust that glitters
h=.03*(fbm(3,S,S,120)-.5)+.004*fbm(30,S,S,121,3)+.0009*tile(500,500,S,S,122); C=mix(hx('#d5dde4'),hx('#f1f4f5'),fbm(14,S,S,123)); save('snow-fresh',C,h,.72-.45*sm(.8,.95,tile(480,480,S,S,125)),(2,2),cavk=.12)
# bone: old, brown in the pores, split along its length
po=sm(.72,.86,tile(230,120,S,S,130))*sm(.35,.7,fbm(6,S,S,131)); ck=blur(((np.abs(fbm(40,S,S,133,3,.12)-.5)<.010)*sm(.5,.7,fbm(5,S,S,134))).astype(np.float32),.7); wv=fbm(5,S,S,135); h=.0012*(wv-.5)-.0007*po-.0009*ck+.0002*fbm(120,S,S,136,2); C=mix(hx('#a3906b'),hx('#d2c6a6'),wv); C=mix(C,hx('#4a3820'),np.clip(po*.7+ck*.9,0,1)); C=mix(C,hx('#6e5836'),sm(.55,.85,fbm(4,S,S,138))*.6); save('bone-old',C,h,.5+.3*po+.15*wv,(.3,.3),cavk=2)
if A:   # scans already used in Stand To (Poly Haven and ambientCG, CC0)
    q=[cv2.IMWRITE_WEBP_QUALITY,84]
    for src,nm,ro,me in(('wood','timber-boards',.88,0),('walnut','timber-walnut',.5,0),('stone','stone-field',.92,0),('steel','iron-steel',None,.9),('sack','cloth-sack',.97,0),('mud','mud-trench',None,0)):
        c=cv2.imread(f'{A}/{src}.jpg'); n=cv2.imread(f'{A}/{src}_n.jpg'); 
        if src in('wood','walnut'): c=c if src=='walnut' else cv2.rotate(c,cv2.ROTATE_90_CLOCKWISE)
        H=c.shape[0]; g=(c.mean(2).astype(np.float32)/255)**2.2
        if n is None: gy=(np.roll(g,-1,0)-np.roll(g,1,0))*2.; gx=(np.roll(g,-1,1)-np.roll(g,1,1))*2.; v=np.dstack([-gx,gy,np.ones_like(g)]); v/=np.linalg.norm(v,axis=2,keepdims=True); n=((v*.5+.5)*255).astype(np.uint8)[...,::-1]
        elif src=='wood':     # turned a quarter clockwise, so the slopes turn too
            n=cv2.rotate(n,cv2.ROTATE_90_CLOCKWISE); b,gg,rr=cv2.split(n); n=cv2.merge([b,255-rr,gg])
        rg=cv2.imread(f'{A}/{src}_r.jpg',0); rg=np.clip(ro-.12*(g/g.mean()-1),.2,1) if rg is None else rg.astype(np.float32)/255
        oc=np.clip(1+(g-blur(g,H/60))/max(.02,g.mean())*.6,.35,1); cv2.imwrite(f'materials/{nm}_c.webp',c,q); cv2.imwrite(f'materials/{nm}_n.webp',n,[cv2.IMWRITE_WEBP_QUALITY,90]); cv2.imwrite(f'materials/{nm}_orm.webp',(np.dstack([oc,rg,np.full_like(g,me)])*255).astype(np.uint8)[...,::-1],q)
