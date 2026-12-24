"""Pack, photograph the sculpt onto the light mesh, dress each man, write art/para.json and its textures."""
from base import *
import cv2,json,base64,xatlas,triras,time
from embreex import rtcore_scene as rs_,mesh_construction as mc
A=2048; t0=time.time(); PC=[p for f in('cloth','kit1','kit2') for p in pickle.load(open(OUT+f+'.pkl','rb'))]; HD=pickle.load(open(OUT+'heads.pkl','rb'))
# the doctor's spectacles
def torus(R,r,c,n=20,m=5,sx=1.12): u,v=np.meshgrid(np.linspace(0,2*np.pi,n,endpoint=False),np.linspace(0,2*np.pi,m,endpoint=False)); u,v=u.ravel(),v.ravel(); P=np.stack([np.cos(u)*(R+r*np.cos(v))*sx,np.sin(u)*(R+r*np.cos(v)),r*np.sin(v)],1)+c; F=np.array([[[k*n+i,k*n+(i+1)%n,(k+1)%m*n+(i+1)%n],[k*n+i,(k+1)%m*n+(i+1)%n,(k+1)%m*n+i]] for k in range(m) for i in range(n)]).reshape(-1,3); return P,F
e=HD['Vance']['eyes']; ps=[];fs=[];n=0
def app(P,F):
    global n; ps.append(P); fs.append(F+n); n+=len(P)
for sg,(c,r) in zip((1,-1),e): P,F=torus(.0195,.0011,c+[0,-.001,r+.0125]); app(P,F); b=trimesh.creation.box((.0018,.0018,.105)); app(b.vertices+c+[sg*.026,.004,r+.012-.052],b.faces)
b=trimesh.creation.box((.018,.0018,.0018)); app(b.vertices+(e[0][0]+e[1][0])/2+[0,.004,e[0][1]+.0135],b.faces); P,F=np.concatenate(ps),np.concatenate(fs); W_=np.zeros((len(P),B),np.float32); W_[:,BI['head']]=1; PC.append(dict(name='specs',HP=P.astype(np.float32),HF=F.astype(np.int32),col=np.tile(np.float32([[.42,.40,.36]]),(len(P),1)),r=np.full(len(P),.35,np.float32),m=np.full(len(P),.8,np.float32),LP=P,LF=F,W=W_,cloth=0,dens=.5))
# legs a little leaner, and the skirt of the jacket goes with the thighs instead of standing still
def lean(P):
    P=P.copy(); 
    for s in('.L','.R'):
        sg=1 if s=='.L' else -1; a,k,f=(HEAD[BI[n+s]] for n in('upperleg01','lowerleg01','foot')); y=P[:,1]; ax=np.where((y>k[1])[:,None],a+(k-a)*((y-a[1])/(k[1]-a[1]))[:,None],k+(f-k)*((y-k[1])/(f[1]-k[1]))[:,None]); m=(P[:,0]*sg>0)*S(.06,-.10,y); q=(1-.18*m*S(-.42,-.22,y)-(.04 if US else 0)*m); P[:,0]=ax[:,0]+(P[:,0]-ax[:,0])*q; P[:,2]=ax[:,2]+(P[:,2]-ax[:,2])*q
    return P
by={p['name']:p for p in PC}; US='helmetw' not in by
def longer(P):   # jump trousers hang to just above the ankle before they are tucked away
    P=P.copy().astype(float); cuff=P[:,1].min()
    for s,sg in(('.L',1),('.R',-1)):
        k,f=(HEAD[BI[n+s]] for n in('lowerleg01','foot')); m=(P[:,0]*sg>0)&(P[:,1]<k[1]); y=P[m,1]; y2=k[1]+(y-k[1])*(-.640-k[1])/(cuff-k[1]); ax=(f-k)/(f[1]-k[1]); P[m,0]+=ax[0]*(y2-y); P[m,2]+=ax[2]*(y2-y); P[m,1]=y2
    return P
def skirt(P,k): P=P.copy().astype(float); m=(P[:,1]<.17)&(np.abs(P[:,0])<.30); P[m,1]=.17+(P[m,1]-.17)*k; g=1+.05*S(.17,-.05,P[:,1])*m; P[:,0]*=g; P[:,2]=.012+(P[:,2]-.012)*g; return P
def stout(P,s):   # army boots are not ballet shoes
    P=P.copy().astype(float); k,f=(HEAD[BI[n+s]] for n in('lowerleg01','foot')); t=np.clip((P[:,1]-f[1])/(k[1]-f[1]),0,1); c=f+(k-f)*t[:,None]; g=1.24-(.62*S(-.635,-.60,P[:,1]) if US else .06*S(-.70,-.55,P[:,1])); P[:,0]=c[:,0]+(P[:,0]-c[:,0])*g; dz=P[:,2]-c[:,2]; P[:,2]=c[:,2]+dz*np.where(dz>.06,1.06,g-.02)+np.where(dz>.06,.012,0); return P
HS=lambda P:(lambda k:np.array([0,.715,.02])+(P-np.array([0,.715,.02]))*(1+.065*k)[:,None])(S(.70,.76,P[:,1]))
for n in('helmet','helmetw','scrim','chinstrap','chincup','knitcap','fieldcap','specs'):
    if n in by: p=by[n]; p['HP']=HS(p['HP'].astype(float)).astype(np.float32); p['LP']=HS(p['LP'].astype(float))
for n in HD:
    if n!='geo': HD[n]['P']=HS(HD[n]['P'].astype(float)); HD[n]['eyes']=[(HS(np.asarray(c,float)[None])[0],r*1.065) for c,r in HD[n]['eyes']]
for n in('jacket',): p=by[n]; p['HP']=skirt(p['HP'],1.20 if US else 1.10).astype(np.float32); p['LP']=skirt(p['LP'],1.20 if US else 1.10)
for n,s in(('bootL','.L'),('bootR','.R')): p=by[n]; p['HP']=stout(p['HP'],s).astype(np.float32); p['LP']=stout(p['LP'],s)
if US: p=by['trousers']; p['HP']=longer(p['HP']).astype(np.float32); p['LP']=longer(p['LP']); p['W']=skin(p['LP'],8,3,p['LF'])
T_=by['trousers']; T_['HP']=lean(T_['HP'].astype(float)).astype(np.float32); T_['LP']=lean(T_['LP'].astype(float))
for n in('jacket','knife','holster','canteen'):
    p=by[n]; y=p['LP'][:,1] if n=='jacket' else np.full(len(p['LP']),{'knife':-.4,'holster':.0,'canteen':.10}[n]); d,i=cKDTree(T_['LP']).query(p['LP'] if n=='jacket' else np.tile(p['LP'].mean(0),(len(p['LP']),1)),k=10); w=1/(d+.004); w/=w.sum(1,keepdims=True); W2=(T_['W'][i]*w[...,None]).sum(1); m=S(.17,.08,y)[:,None]*({'canteen':.6}.get(n,1)); p['W']=p['W']*(1-m)+W2*m
by['knife']['HP']=by['knife']['HP']+np.float32([.014,0,0]); by['knife']['LP']=by['knife']['LP']+[.014,0,0]
at=xatlas.Atlas()
for p in PC: at.add_mesh((p['LP']*p['dens']).astype(np.float32),p['LF'].astype(np.uint32),nr(p['LP'],p['LF']).astype(np.float32))
co=xatlas.ChartOptions(); co.max_cost=2.6; co.normal_deviation_weight=1.6; po=xatlas.PackOptions(); po.resolution=A; po.padding=4; po.bilinear=True; po.rotate_charts=True; po.create_image=False
at.generate(co,po); print('atlas',at.width,at.height,'charts',at.chart_count,'use',round(at.utilization if not hasattr(at.utilization,'__len__') else at.utilization[0],2),round(time.time()-t0),flush=True); aw,ah=at.width,at.height; SX=A/max(aw,ah)
alb=np.zeros((A,A,3),np.float32); nrmT=np.zeros((A,A,3),np.float32); nrmT[...,2]=1; orm=np.ones((A,A,3),np.float32); full=np.zeros((A,A),bool); posT=np.zeros((A,A,3),np.float32); wnT=np.zeros((A,A,3),np.float32); idT=np.full((A,A),-1,np.int16)
def frames(P,F,uvt,N):
    e1=P[F[:,1]]-P[F[:,0]]; e2=P[F[:,2]]-P[F[:,0]]; d1=uvt[:,1]-uvt[:,0]; d2=uvt[:,2]-uvt[:,0]; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r=np.where(np.abs(r)<1e-9,1e-9,r); T=(e1*d2[:,1:2]-e2*d1[:,1:2])/r[:,None]; Bt=(e2*d1[:,0:1]-e1*d2[:,0:1])/r[:,None]; return T/np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9),Bt/np.maximum(np.linalg.norm(Bt,axis=1,keepdims=True),1e-9)
for k,p in enumerate(PC):
    vm,f,uv=at[k]; f=f.astype(int); uv=uv*([aw,ah] if uv.max()<=1.001 else [1,1])*SX; LPv=p['LP'][vm]; Ns=nr(p['LP'],p['LF'])[vm]; p['v']=vm;p['f']=f;p['uv']=uv/A; p['N']=Ns; uvt=uv[f]; o,m,tid=triras.raster(np.c_[LPv,Ns],f,uvt,A,A,True); i=np.where(m.ravel())[0]; P=o[i,:3]; N=o[i,3:]; N/=np.linalg.norm(N,axis=1,keepdims=True)
    HN=nr(p['HP'].astype(float),p['HF']); tr=cKDTree(p['HP']); d,j_=tr.query(P,k=8,workers=2); w=1/(d**2+(.0007)**2)*((HN[j_]*N[:,None]).sum(2)>.25); bad=w.sum(1)<1e-6; w[bad]=1/(d[bad]**2+1e-6); w/=w.sum(1,keepdims=True); hn=(HN[j_]*w[...,None]).sum(1); hn/=np.maximum(np.linalg.norm(hn,axis=1,keepdims=True),1e-9); hp=(p['HP'][j_]*w[...,None]).sum(1)
    T,Bt=frames(LPv,f,np.stack([uvt[...,0]/A,1-uvt[...,1]/A],-1),N); T=T[tid[i]]; Bt=Bt[tid[i]]; T=T-N*(T*N).sum(1,keepdims=True); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); B2=np.cross(N,T); B2*=np.sign((B2*Bt).sum(1,keepdims=True)); tn=np.stack([(hn*T).sum(1),(hn*B2).sum(1),(hn*N).sum(1)],1); tn[:,2]=np.maximum(tn[:,2],.12); tn/=np.linalg.norm(tn,axis=1,keepdims=True)
    alb.reshape(-1,3)[i]=(p['col'][j_]*w[...,None]).sum(1); nrmT.reshape(-1,3)[i]=tn; orm.reshape(-1,3)[i,1]=(p['r'][j_]*w).sum(1); orm.reshape(-1,3)[i,2]=(p['m'][j_]*w).sum(1); full.ravel()[i]=True; posT.reshape(-1,3)[i]=hp; wnT.reshape(-1,3)[i]=hn; idT.ravel()[i]=k
print('photographed',round(time.time()-t0),'filled',full.mean().round(2),flush=True)
def scene(L): sc=rs_.EmbreeScene(); q=np.concatenate([P[F] for P,F in L]).astype(np.float32); mc.TriangleMesh(sc,q); return sc
rg=np.random.default_rng(2); DIR=rg.normal(size=(56,3)); DIR/=np.linalg.norm(DIR,axis=1,keepdims=True)
def occl(sc,P,N,dist=.22,n=56):
    h=np.zeros(len(P),np.float32); 
    for d in DIR[:n]: s=np.where((N@d)[:,None]<0,-d,d)+N*.45; s/=np.linalg.norm(s,axis=1,keepdims=True); r=sc.run((P+N*.0022).astype(np.float32),s.astype(np.float32),query='DISTANCE',dists=np.full(len(P),dist,np.float32)); h+=(r<dist*.999)*(1-np.clip(r/dist,0,1))**.5
    return 1-h/n
WORN={'jacket','trousers','collar','belt','bootL','bootR','gloveL','gloveR'}; core=[(p['LP'],p['LF']) for p in PC if p['name'] in WORN]
half=(slice(None,None,2),slice(None,None,2)); ao=np.ones((A//2,A//2),np.float32); hid=idT[half]
for k,p in enumerate(PC):
    i=np.where((hid==k).ravel())[0]; 
    if len(i): ao.ravel()[i]=occl(scene(core+([(p['LP'],p['LF'])] if p['name'] not in WORN else [])),posT[half].reshape(-1,3)[i].astype(float),wnT[half].reshape(-1,3)[i].astype(float))
print('shade',round(time.time()-t0),flush=True)
def bleed(I,m,n=10):
    I=I.copy(); m=m.copy(); ke=np.ones((3,3),np.float32)
    for _ in range(n): c=cv2.filter2D(m.astype(np.float32),-1,ke); q=cv2.filter2D(np.where(m[...,None],I,0).astype(np.float32),-1,ke); q=q.reshape(I.shape)/np.maximum(c,1)[...,None]; g=(~m)&(c>0); I[g]=q[g]; m|=g
    return I
hm=full[half]; ao=bleed(ao[...,None],hm,8)[...,0]; ao=cv2.GaussianBlur(ao,(0,0),.7); aoF=cv2.resize(ao,(A,A),interpolation=cv2.INTER_LINEAR); alb=alb*np.clip(.66+.38*aoF,0,1)[...,None]; alb=bleed(alb,full); nrmT=bleed(nrmT,full); orm[...,0]=np.clip(aoF*.85+.18,0,1); orm=bleed(orm,full)
S8=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8); W_=lambda n,I,q:cv2.imwrite('/home/claude/trench/site/art/'+n,S8(I)[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
W_('para.webp',alb,88); W_('para_n.webp',nrmT*.5+.5,90); W_('para_o.webp',cv2.resize(orm,(A//2,A//2),interpolation=cv2.INTER_AREA),86)
# ---------------------------------------------------------------- heads: 4 by 2 on one sheet
g=HD['geo']; names=[n for n in HD if n!='geo']; CW,CH=512,1024; hA=np.zeros((2048,2048,3),np.float32); hN=np.zeros((2048,2048,3),np.float32); hN[...,2]=1; hR=np.full((2048,2048),.6,np.float32); byn={p['name']:p for p in PC}
import pymeshlab
def decuv(P,F,uv,n):
    with open('/tmp/m.mtl','w') as o: o.write('newmtl a\nmap_Kd dummy.png\n')
    with open('/tmp/m.obj','w') as o: u=uv.reshape(-1,2); o.write('mtllib m.mtl\nusemtl a\n'+''.join('v %.6f %.6f %.6f\n'%tuple(p) for p in P)+''.join('vt %.6f %.6f\n'%tuple(p) for p in u)+''.join('f %d/%d %d/%d %d/%d\n'%(f[0]+1,3*k+1,f[1]+1,3*k+2,f[2]+1,3*k+3) for k,f in enumerate(F)))
    ms=pymeshlab.MeshSet(); ms.load_new_mesh('/tmp/m.obj'); ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=n,preserveboundary=True,extratcoordw=.6,qualitythr=.3); m=ms.current_mesh(); return m.vertex_matrix(),m.face_matrix(),m.wedge_tex_coord_matrix().reshape(-1,3,2)
OUTFIT={'Haney':'helmet scrim chinstrap chincup scarf bandolier fragL fragR canteen musette','Kowalski':'helmet scrim holster fragL canteen musette spade spadeshaft','Tully':'knitcap scarf bandolier knife canteen fragR','Brooks':'helmet scrim scarf fragL fragR canteen musette aid','Ames':'helmet scrim chinstrap chincup musette spade spadeshaft canteen aid','Vance':'helmet scrim specs scarf musette canteen aid','Doyle':'helmet scrim chinstrap chincup bandolier knife canteen fragR','Petrov':'knitcap scarf spade spadeshaft holster bandolier'}
BASE='jacket trousers collar bootL bootR gloveL gloveR belt suspL suspR'.split(); nk=QUADS['body']; nk=nk[(V[nk][...,1].mean(1)>.64)&(V[nk][...,1].mean(1)<.80)&(np.abs(V[nk][...,0]).max(1)<.085)&(TC[QT['body']][...,0].mean(1)<=.60)]; NF_=np.vstack([nk[:,[0,1,2]],nk[:,[0,2,3]]]); hw=VW
geo=dict(p=[],n=[],u=[],b=[],w=[],k=[]); nv=0; MENO={}; used=json.load(open('/tmp/used.json'))
M_={b:i for i,b in enumerate(used)}
def emit(P,N,uv,W,F,kind):
    """kind 0 plain kit, 1 cotton, 2 wool, 3 skin, 4 eye"""
    global nv; W=W[:,used]; t=np.argsort(-W,1)[:,:4]; q=np.take_along_axis(W,t,1); q=q/np.maximum(q.sum(1,keepdims=True),1e-9); q=np.round(q*255).astype(int); q[:,0]+=255-q.sum(1); geo['p'].append(P);geo['n'].append(N);geo['u'].append(uv);geo['b'].append(t);geo['w'].append(q);geo['k'].append(np.full(len(P),kind)); r=[int(x) for x in(F.astype(int)+nv).ravel()]; nv+=len(P); return r
IDX={}
for p in PC: IDX[p['name']]=emit(p['LP'][p['v']],p['N'],p['uv'],p['W'][p['v']],p['f'],p['cloth'])
for q,nm in enumerate(names):
    h=HD[nm]; cx,cy=(q%4)*CW,(q//4)*CH; P=h['P']; F=g['F']; uv=g['uv']; H_,W0=h['h'].shape; im=cv2.resize(h['im'],(CW,CH),interpolation=cv2.INTER_AREA); hh=cv2.resize(h['h'],(CW,CH),interpolation=cv2.INTER_AREA); up=uv*[CW,CH]; Nv=nr(P,F); wear=OUTFIT[nm].split()
    o,m,tid=triras.raster(np.c_[P,Nv],F,up,CW,CH,True); i=np.where(m.ravel())[0]; pp=o[i,:3].astype(float); nn=o[i,3:].astype(float); nn/=np.linalg.norm(nn,axis=1,keepdims=True); T,Bt=frames(P,F,np.stack([uv[...,0],1-uv[...,1]],-1),Nv); du=np.linalg.norm(P[F[:,1]]-P[F[:,0]],axis=1)/np.maximum(np.linalg.norm(up[:,1]-up[:,0],axis=1),1e-6); gx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/8; sc=.0010/np.clip(du[tid[i]],2e-4,2e-3); n3=np.stack([-gx.ravel()[i]*sc,gy.ravel()[i]*sc,np.ones(len(i))],1); n3/=np.linalg.norm(n3,axis=1,keepdims=True); no=np.zeros((CH,CW,3),np.float32); no[...,2]=1; no.reshape(-1,3)[i]=n3
    oc=[(P,F)]+[(byn[x]['LP'],byn[x]['LF']) for x in ['collar','jacket']+[y for y in wear if y in('helmet','knitcap','scarf')]]; a=np.ones(CW*CH,np.float32); hat_='helmet' in wear or 'helmetw' in wear; a[i]=occl(scene(oc),pp,nn,.20,48)*(1-(.42 if hat_ else .22)*S(.800,.848,pp[:,1])*S(.02,.06,pp[:,2])-(.30 if hat_ else .12)*S(.80,.84,pp[:,1])); a=cv2.GaussianBlur(bleed(a.reshape(CH,CW)[...,None],m,8)[...,0],(0,0),.8); im=im*np.clip(.34+.78*a,0,1.02)[...,None]**np.array([.8,1.05,1.1]); im=bleed(im,m,14); no=bleed(no,m,14); hA[cy:cy+CH,cx:cx+CW]=np.clip(im,0,1); hN[cy:cy+CH,cx:cx+CW]=no
    # eyes: painted on a spare corner of the sheet, one iris per man
    ex,ey=cx+6,cy+6; E=116; yy,xx=np.mgrid[0:E,0:E]; u=(xx-E/2+.5)/(E/2); v=(yy-E/2+.5)/(E/2); d=np.hypot(u,v); an=np.arctan2(v,u); ic=(np.array(h['eye'])/255*.6+np.array(h['eye']).mean()/255*.4)*.40; I=np.tile(np.array([.46,.43,.40])*(.86 if ('helmet' in wear or 'helmetw' in wear) else 1),(E,E,1)); I=I-np.array([.02,.16,.16])*np.clip((d-.55)/.45,0,1)[...,None]*(.6+.4*np.sin(an*9+4*d))[...,None]; ir=S(.475,.44,d)[...,None]; I=I*(1-ir)+ic*(.75+.45*np.clip(d/.42,0,1)+.18*np.sin(an*37))[...,None]*ir; I*=(1-.6*np.exp(-((d-.455)/.035)**2))[...,None]; I=np.where((d<.17)[...,None],.015,I); I*=(1-.62*S(.12,-.42,v))[...,None]; hA[ey:ey+E,ex:ex+E]=np.clip(I,0,1); hN[ey:ey+E,ex:ex+E]=[0,0,1]
    keepF=F if 0 else F[~((P[F][...,1].min(1)>(.900 if 'helmet' in wear else .885)))]; ku=uv[~((P[F][...,1].min(1)>(.900 if 'helmet' in wear else .885)))]; u_=np.unique(keepF); r=-np.ones(len(P),int); r[u_]=np.arange(len(u_)); p2,f2,uv2=decuv(P[u_],r[keepF],ku,2500); N2=nr(p2,f2); vv=np.c_[f2.reshape(-1,1),np.round(uv2.reshape(-1,2),5)]; uu,inv=np.unique(vv,axis=0,return_inverse=True); vi=uu[:,0].astype(int); u2=(uu[:,1:]*[CW,CH]+[cx,cy])/2048; dd,ii=cKDTree(P[:13380]).query(p2,k=3); ww=1/(dd+.001); ww/=ww.sum(1,keepdims=True); W2=(VW[ii]*ww[...,None]).sum(1); hdw=[BI[n] for n in BN if BN.index(n)>=BI['head'] and not any(x in n for x in('arm','clav','should','wrist','finger','meta','leg','foot','toe','pelvis'))]; hs=W2[:,hdw].sum(1); W2=W2.copy(); W2[:,hdw]=0; W2[:,BI['head']]=hs; ix=emit(p2[vi],N2[vi],u2,W2[vi],inv.reshape(-1,3),3)
    n_=np.unique(NF_); r=-np.ones(len(P),int); r[n_]=np.arange(len(n_)); q_=P[n_]; lo_=dec(q_,r[NF_],260); W3=skin(lo_[0],4); W3[:,BI['head']]+=W3[:,hdw].sum(1)-W3[:,BI['head']]; th=np.arctan2(lo_[0][:,0],lo_[0][:,2]-.02); cn=np.array([.36*CW+cx,.52*CH+cy]); 
    j0=np.argmin(np.linalg.norm(pp-np.array([.055,.735,.045]),axis=1)); pj=np.array([i[j0]%CW,i[j0]//CW],float)+[cx,cy]; un=(pj+np.stack([th*2.5,(lo_[0][:,1]-.70)*60],1))/2048; ix+=emit(lo_[0],nr(*lo_),un,W3,lo_[1],3)
    for gn,(c,rad) in zip(('helper-l-eye','helper-r-eye'),h['eyes']): qd=QUADS[gn]; f3=np.vstack([qd[:,[0,1,2]],qd[:,[0,2,3]]]); u3=np.unique(f3); r=-np.ones(len(P),int); r[u3]=np.arange(len(u3)); pe=P[u3]; keep=(pe[:,2]>c[2]-.002)[r[f3]].all(1); q3=(pe-c)/rad; W4=np.zeros((len(u3),B),np.float32); W4[:,BI['head']]=1; ix+=emit(pe,q3/np.linalg.norm(q3,axis=1,keepdims=True),np.stack([(ex+E/2+q3[:,0]*E*.49)/2048,(ey+E/2-(q3[:,1]+.02)*E*.49)/2048],1),W4,r[f3][keep],4)
    MENO[nm]=dict(head=ix,wear=BASE+(['pouches'] if nm not in('Vance','Brooks') else [])+wear); print(nm,round(time.time()-t0),flush=True)
W_('para_h.webp',hA,88); W_('para_hn.webp',cv2.resize(hN,(1024,1024),interpolation=cv2.INTER_AREA)*.5+.5,90)
cat=lambda k:np.concatenate(geo[k]); np.savez('/tmp/para_geo.npz',p=cat('p'),n=cat('n'),u=cat('u'),b=cat('b'),w=cat('w'),k=cat('k')); json.dump(dict(idx=IDX,men=MENO),open('/tmp/para_idx.json','w')); print('verts',nv,'secs',round(time.time()-t0)); print({k:(len(v['head'])+sum(len(IDX[x]) for x in v['wear']))//3 for k,v in MENO.items()})
