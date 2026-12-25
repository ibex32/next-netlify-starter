// ================= the place =================
// North is -z. You are dug in on a low hill, looking down at a crossroads.
const HALF=130, JX=3, JZ=-44;
const seeded=s=>{ let a=s>>>0; return (p=1,q)=>{ a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; const r=((t^t>>>14)>>>0)/4294967296; return q===undefined?r*p:p+r*(q-p); }; };
const ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); };
const hash2=(x,z)=>{ const s=Math.sin(x*127.1+z*311.7)*43758.5453; return s-Math.floor(s); };
const vn=(x,z)=>{ const i=Math.floor(x),j=Math.floor(z),f=x-i,g=z-j,u=f*f*(3-2*f),v=g*g*(3-2*g); return lerp(lerp(hash2(i,j),hash2(i+1,j),u),lerp(hash2(i,j+1),hash2(i+1,j+1),u),v)*2-1; };
const fbm=(x,z)=>vn(x,z)*.6+vn(x*2.1+9,z*2.1+4)*.28+vn(x*4.3+3,z*4.3+17)*.12;
// roads are strings of points. The junction is where they meet
const ROADS=[[[JX,JZ],[2,-58],[5,-76],[1,-98],[-4,-132]],[[JX,JZ],[-12,-43],[-34,-37],[-58,-38],[-90,-30],[-132,-34]],[[JX,JZ],[18,-46],[40,-43],[66,-48],[96,-44],[132,-50]],[[JX,JZ],[14,-33],[30,-20],[38,-2],[37,22],[31,50],[34,90],[30,132]]].map(P=>{ // smooth them
  const o=[]; for(let i=0;i<P.length-1;i++){ const a=P[Math.max(0,i-1)],b=P[i],c=P[i+1],d=P[Math.min(P.length-1,i+2)],n=Math.ceil(Math.hypot(c[0]-b[0],c[1]-b[1])/2.5); for(let k=0;k<n;k++){ const t=k/n,h=[0,1].map(q=>.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t*t*t)); o.push(h); } } o.push(P.at(-1)); return o; });
const DRAW=[[70,-74],[56,-58],[45,-40],[36,-27],[27,-15],[25,0],[31,14]];        // the gully they can come up unseen
const segD=(x,z,P)=>{ let best=1e9,at=0,run_=0; for(let i=0;i<P.length-1;i++){ const [ax,az]=P[i],[bx,bz]=P[i+1],dx=bx-ax,dz=bz-az,l=dx*dx+dz*dz,t=clamp(((x-ax)*dx+(z-az)*dz)/l,0,1),d=Math.hypot(x-ax-dx*t,z-az-dz*t); if(d<best){ best=d; at=run_+Math.sqrt(l)*t; } run_+=Math.sqrt(l); } return [best,at,run_]; };
function rawH(x,z){
  let y=6.2*Math.exp(-((x/33)**2+((z-5)/26)**2))+1.1*Math.exp(-(((x+14)/9)**2+((z+9)/8)**2))-.9*Math.exp(-(((x-9)/7)**2+((z+15)/8)**2));
  y+=5.2*ss(-24,-66,x)*(1-.35*ss(-30,-60,z)); y+=8.5*ss(-74,-118,z); y+=5.5*ss(22,70,z)*(1-ss(10,46,x)*.55); y+=4.2*ss(52,96,x);
  y+=fbm(x*.045+2,z*.045)*1.9*(1-.55*Math.exp(-(x*x+(z-4)*(z-4))/260))+fbm(x*.17,z*.17+8)*.42;
  const [d,at,L]=segD(x,z,DRAW); y-=3.1*Math.exp(-((d/4.4)**2))*ss(0,8,at)*ss(L,L-9,at);
  return y; }
const GN_=HALF*2+1, HG_=new Float32Array(GN_*GN_), RD_=new Float32Array(GN_*GN_);
{ const lev=ROADS.map(P=>{ const h=P.map(([x,z])=>rawH(x,z)); for(let k=0;k<26;k++) for(let i=1;i<h.length-1;i++) h[i]=(h[i-1]+h[i]*2+h[i+1])/4; h[0]=rawH(JX,JZ); return h; }); const j0=lev[0][0];
  lev.forEach(h=>{ for(let i=0;i<8;i++) h[i]=lerp(j0,h[i],i/8); });
  for(let j=0;j<GN_;j++) for(let i=0;i<GN_;i++){ const x=i-HALF,z=j-HALF; let y=rawH(x,z), bd=1e9, by=0; ROADS.forEach((P,q)=>{ for(let k=0;k<P.length-1;k++){ const [ax,az]=P[k],[bx,bz]=P[k+1],dx=bx-ax,dz=bz-az; if(Math.min(ax,bx)-9>x||Math.max(ax,bx)+9<x||Math.min(az,bz)-9>z||Math.max(az,bz)+9<z) continue; const t=clamp(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1),d=Math.hypot(x-ax-dx*t,z-az-dz*t); if(d<bd){ bd=d; by=lerp(lev[q][k],lev[q][k+1],t); } } });
    if(bd<9){ y=lerp(by+.06,y,ss(2.6,7.5,bd)); y-=.62*Math.exp(-(((bd-4.3)/1.05)**2))*ss(4,12,Math.hypot(x-JX,z-JZ)); } HG_[j*GN_+i]=y; RD_[j*GN_+i]=Math.max(0,1-bd/3.4); } }
const bil=(G_,x,z)=>{ const u=clamp(x+HALF,0,GN_-1.001),v=clamp(z+HALF,0,GN_-1.001),i=u|0,j=v|0,f=u-i,g=v-j,o=j*GN_+i; return (G_[o]*(1-f)+G_[o+1]*f)*(1-g)+(G_[o+GN_]*(1-f)+G_[o+GN_+1]*f)*g; };
// scraped holes: a pit, a lip of thrown-up dirt, higher towards the side it looks at
const HOLES=[ // x, z, which way it looks (0 = north, clockwise), name
  {x:0,z:-7,face:0,n:'the middle'},{x:-9.5,z:-6.5,face:-.35,n:'the left'},{x:9.5,z:-4,face:.55,n:'the right'},{x:16,z:7,face:1.45,n:'the east side'},{x:-16,z:5,face:-1.5,n:'the west side'},{x:4,z:17,face:2.9,n:'the back'},{x:-3.5,z:4,face:0,n:'the dugout',cp:1},{x:-22,z:-9,face:-.9,n:'the log'},{x:21,z:-7,face:.9,n:'the bend'}];
const DEEP=1.14, RIM=.13; HOLES.forEach((h,i)=>{ h.i=i; h.r=h.cp?1.10:.80; h.y=bil(HG_,h.x,h.z)-DEEP+.05; h.top=h.y+DEEP+RIM; h.men=[]; h.hits=0; });
// not a crater: a slot hacked out for two men shoulder to shoulder, 1.8 by 1.2 metres, with corners. Everything in it is in reach from the middle. How far the edge is from the middle, that way
HOLES.forEach(h=>{ h.wx=h.r*1.15; h.wz=h.r*.725; h.cf=Math.cos(h.face); h.sf=Math.sin(h.face); });
const hR=(h,dx,dz,d=Math.hypot(dx,dz))=>{ d=d||1e-6; const u=Math.abs(dx*h.cf+dz*h.sf)/d/h.wx, v=Math.abs(dx*h.sf-dz*h.cf)/d/h.wz, a=(u*u*u)**2, b=(v*v*v)**2; return (a*a+b*b)**(-1/12); }, inSlot=(h,x,z,k=0)=>{ const dx=x-h.x,dz=z-h.z,d=Math.hypot(dx,dz); return d<h.r*1.42+k&&d<hR(h,dx,dz,d)+k; };
const craters=[];
function hgt(x,z){ let y=bil(HG_,x,z); for(const c of craters){ const d=Math.hypot(x-c[0],z-c[1])/c[2]; if(d<1.5) y+=d<1?-(1-d*d)*c[2]*.30:.10*c[2]*Math.max(0,1-Math.abs(d-1.1)*2.4); }
  if(x*x+z*z<900) for(const h of HOLES){ const dx=x-h.x,dz=z-h.z,d=Math.hypot(dx,dz); if(d>h.r*1.42+1.3) continue; const R_=hR(h,dx,dz,d); if(d<R_) return h.y; if(d>R_+1.3) continue; const f=.62+.38*(dx*Math.sin(h.face)-dz*Math.cos(h.face))/(d||1), e=(d-R_)/1.3; y=lerp(Math.max(y,h.y+DEEP-.05),y,ss(.4,1,e))+RIM*(.55+f)*Math.exp(-(((e-.16)/.26)**2)); } return y; }
const slope=(x,z,o)=>o.set(hgt(x-.4,z)-hgt(x+.4,z),.8,hgt(x,z-.4)-hgt(x,z+.4)).normalize();
// ---------- ground you can see ----------
const TL={amb:{value:new T.Color(1,1,1)},fog:{value:new T.Color()},near:{value:20},far:{value:90},fp:{value:new T.Vector4(0,-99,0,0)},fc:{value:new T.Color()},tm:{value:0},sway:{value:.3}};
const GTX=(()=>{ const t=(f,c,r)=>{ const x=texL.load('art/'+f+'.webp?v=2'); x.anisotropy=8; if(c) x.colorSpace=T.SRGBColorSpace; if(r) x.wrapS=x.wrapT=T.RepeatWrapping; return {value:x}; }; return {gA:t('ground'),gN:t('groundn'),gL:t('litter',1,1),gR:t('road',1,1)}; })();      // the ground as it lies, painted from this map by cx/ground.py
const snowG=MAT.earth.clone(); const holeU={value:HOLES.map(h=>new T.Vector4(h.x,h.z,h.r,h.face))};
snowG.onBeforeCompile=s=>{ s.uniforms.hs=holeU; Object.assign(s.uniforms,GTX); s.vertexShader='attribute vec3 aG;varying vec3 vG;varying vec3 vW;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvG=aG;vW=position;');
  s.fragmentShader=`uniform sampler2D gA,gN,gL,gR;uniform vec4 hs[${HOLES.length}];vec3 gn_;varying vec3 vG;varying vec3 vW;float sK,wK;\n`+s.fragmentShader.replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>\nif(dot(vW.xz,vW.xz)<900.)for(int i=0;i<${HOLES.length};i++){vec2 q=vW.xz-hs[i].xy;if(dot(q,q)<hs[i].z*hs[i].z*2.02){float c=cos(hs[i].w),s=sin(hs[i].w);vec2 e=abs(vec2(q.x*c+q.y*s,q.x*s-q.y*c))/(hs[i].z*vec2(1.15,.725)*.975);e*=e;e=e*e*e;e*=e;if(e.x+e.y<1.)discard;}}`)
   .replace('#include <map_fragment>',`vec3 f1=texture2D(map,vW.xz*.93).rgb,f2=texture2D(map,vW.zx*.071+.3).rgb,f3=texture2D(map,vW.xz*.23+.7).rgb;const vec3 LW=vec3(.3,.6,.1);float a1=dot(f1,LW),a2=dot(f2,LW),a3=dot(f3,LW);
     vec3 mud=mix(vec3(a1),f1,.62)*(.46+a2*1.9)*vec3(.80,.80,.82);wK=smoothstep(.30,.75,vG.y+(a1-.3)*-.6);mud*=1.-wK*.45;
     float br=a2*1.7+a3*1.2+a1*.45;sK=smoothstep(.30,.62,vG.x*1.05+(br-.75)*.75);vec3 sn=vec3(.60,.645,.725)*(.74+.40*a1+.55*a3+.30*a2);sn*=1.-.10*smoothstep(.5,.0,a2);
     vec2 gu=vec2((vW.x+70.)/140.,1.-(vW.z+92.)/140.);vec3 ga=texture2D(gA,gu).rgb;gn_=texture2D(gN,gu).rgb;if(gu.x<0.||gu.x>1.||gu.y<0.||gu.y>1.){ga=vec3(0.);gn_=vec3(.5);}
     vec3 rd=texture2D(gR,vW.xz*.42).rgb;float on=smoothstep(.02,.16,vG.z),rl=dot(rd,LW);mud=mix(mud,rd*(.62+a2*1.1),on*.85);
     // on the road the wheels decide where the snow is; off it, feet and falling needles do
     float rs=smoothstep(.45,.33,ga.g+(rl-.12)*1.9+(a1-.42)*.75+(a3-.42)*.35);sK=mix(sK*(1.-.92*smoothstep(.40,.62,ga.g+(br-.75)*.55+(a1-.42)*.5)),rs,on);
     wK=max(wK*(1.-on*.6),smoothstep(.86,.99,ga.g)*on*smoothstep(.34,.2,a2)*.9);mud*=1.-.38*smoothstep(.75,1.,ga.g)*on;
     vec3 li=texture2D(gL,vW.xz*.59).rgb;float ll=dot(li,LW),lk=smoothstep(.27,.42,ga.r*1.05-(ll-.05)*2.6+(a1-.42)*1.15+(a3-.42)*.4)*smoothstep(.12,.4,vG.x);
     sn*=.70+.60*gn_.b;sn*=1.-.80*smoothstep(.25,.8,ga.b+(a1-.45)*.5);diffuseColor.rgb=mix(mix(mud,sn,sK),li*(.75+a2),lk);sK*=1.-lk;`).replace('#include <color_fragment>','')
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(mix(.95,.16,wK),.92,sK);')
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=normalize(mix(normal,nonPerturbedNormal,max(sK*.62,wK*.85)));normal=normalize(normal+(viewMatrix*vec4((.5-gn_.r)*1.6,0.,(.5-gn_.g)*1.6,0.)).xyz*(1.-wK*.6));'); };
const LAND=new T.Group(); scene.add(LAND);
function axis(lo,hi,c0,c1,fine){ const o=[c0]; for(let p=c0;p<c1-1e-3;){ p=Math.min(c1,p+fine); o.push(p); } let s=fine; for(let p=c1;p<hi-.01;){ s=Math.min(3.6,s*1.085); p=Math.min(hi,p+s); o.push(p); } s=fine; for(let p=c0;p>lo+.01;){ s=Math.min(3.6,s*1.085); p=Math.max(lo,p-s); o.unshift(p); } return o; }
const GCH=[]; let groundM, GX=null, GZ=null; const PATHS=[];
function groundPatch(cx,cz,R){ const g=groundM.geometry,P=g.attributes.position,N=g.attributes.normal,G_=g.attributes.aG,n=GX.length; for(let j=0;j<GZ.length;j++){ if(Math.abs(GZ[j]-cz)>R) continue; for(let i=0;i<n;i++){ if(Math.abs(GX[i]-cx)>R) continue; const k=j*n+i,x=GX[i],z=GZ[j],y=hgt(x,z),d=Math.hypot(x-cx,z-cz); if(!HOLES.some(h=>inSlot(h,x,z))) P.setY(k,y); slope(x,z,A); N.setXYZ(k,A.x,A.y,A.z); const e=d/(R*.55); if(e<1) G_.setXY(k,G_.getX(k)*Math.min(1,.1+e*.9),Math.max(G_.getY(k),e<.4?.25:0)); } } P.needsUpdate=N.needsUpdate=G_.needsUpdate=true; }
function groundMesh(){ const X=axis(-HALF,HALF,-27,27,.62), Z=axis(-HALF,HALF,-34,24,.62), n=(GX=X).length,m=(GZ=Z).length, P=new Float32Array(n*m*3),N=new Float32Array(n*m*3),G_=new Float32Array(n*m*3), I=new Uint32Array((n-1)*(m-1)*6); let k=0;
  for(let j=0;j<m;j++) for(let i=0;i<n;i++,k++){ const x=X[i],z=Z[j]; let y=hgt(x,z); for(const h of HOLES) if(inSlot(h,x,z)) y=h.y+DEEP+.12; P[k*3]=x;P[k*3+1]=y;P[k*3+2]=z; slope(x,z,A); N.set([A.x,A.y,A.z],k*3); const r=bil(RD_,x,z), steep=1-A.y; let sn=1-Math.min(1,r*1.45)*.86-steep*1.6, wet=r>0?.35*r+.3*Math.max(0,fbm(x*.4,z*.4)):.0; for(const h of HOLES){ const d=Math.hypot(x-h.x,z-h.z)-hR(h,x-h.x,z-h.z); if(d<1.9) sn-=1.15*(1-d/1.9); } for(const c of craters){ const d=Math.hypot(x-c[0],z-c[1])/c[2]; if(d<1.9){ sn-=1.25*(1-d/1.9); if(d<.5) wet+=.2; } } for(const [ax,az,bx,bz] of PATHS){ const dx=bx-ax,dz=bz-az,t=clamp(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1),d=Math.hypot(x-ax-dx*t,z-az-dz*t); if(d<.9) sn-=.55*(1-d/.9); } G_.set([clamp(sn,0,1),clamp(wet,0,1),r],k*3); }
  k=0; for(let j=0;j<m-1;j++) for(let i=0;i<n-1;i++){ const a=j*n+i; I.set([a,a+n,a+1,a+1,a+n,a+n+1],k); k+=6; }
  const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(P,3)); g.setAttribute('normal',new T.BufferAttribute(N,3)); g.setAttribute('aG',new T.BufferAttribute(G_,3)); g.setAttribute('uv',new T.BufferAttribute(new Float32Array(n*m*2).map((_,i)=>P[(i>>1)*3+(i&1?2:0)]*.93),2)); g.setAttribute('color',new T.BufferAttribute(new Float32Array(n*m*3).fill(1),3)); g.setIndex(new T.BufferAttribute(I,1));
  if(groundM){ groundM.geometry.dispose(); groundM.geometry=g; } else { groundM=new T.Mesh(g,snowG); groundM.receiveShadow=true; groundM.frustumCulled=false; groundM.visible=false; LAND.add(groundM); }
  for(const c of GCH.splice(0)){ LAND.remove(c); c.geometry.dispose(); } const cut=(A_,q)=>{ const o=[]; for(let i=0;i<=q;i++) o.push(Math.round(i/q*(A_-1))); return o; }, ci=cut(n,6), cj=cut(m,6); for(let v=0;v<6;v++) for(let u=0;u<6;u++){ const ix=[]; let lo=1e9,hi=-1e9; for(let j=cj[v];j<cj[v+1];j++) for(let i=ci[u];i<ci[u+1];i++){ const a=j*n+i; ix.push(a,a+n,a+1,a+1,a+n,a+n+1); lo=Math.min(lo,P[a*3+1]); hi=Math.max(hi,P[a*3+1]); } const q=new T.BufferGeometry(); for(const k in g.attributes) q.setAttribute(k,g.attributes[k]); q.setIndex(new T.BufferAttribute(new Uint32Array(ix),1)); const x0=X[ci[u]],x1=X[ci[u+1]],z0=Z[cj[v]],z1=Z[cj[v+1]]; q.boundingSphere=new T.Sphere(v3((x0+x1)/2,(lo+hi)/2,(z0+z1)/2),Math.hypot(x1-x0,z1-z0,hi-lo+3)/2); const o=new T.Mesh(q,snowG); o.receiveShadow=true; LAND.add(o); GCH.push(o); } }
// ---------- solid things: what stops a bullet and what a man hides behind ----------
const walls=[], trunks=[], TG=new Map(), tkey=(x,z)=>(Math.floor(x/6)+64)*256+Math.floor(z/6)+64;
const addTrunk=(x,z,r,h)=>{ const t={x,z,r,y:hgt(x,z),h}; trunks.push(t); const k=tkey(x,z); (TG.get(k)||TG.set(k,[]).get(k)).push(t); return t; };
const addWall=(x,z,w,h,d,ry=0,o={})=>{ const q={x,z,w,h,d,ry,y:hgt(x,z)-.15,c:Math.cos(ry),s:Math.sin(ry),...o}; walls.push(q); return q; };
// ONE rule for every bullet, theirs and ours: how far it goes before the ground, a tree or a wall stops it
function solid(o,d,max=170){ let L=max, kind='sky';
  { let s=.06; const near0=o.x*o.x+o.z*o.z<1100; while(s<L){ const x=o.x+d.x*s,z=o.z+d.z*s,y=o.y+d.y*s; if(Math.abs(x)>HALF||Math.abs(z)>HALF) break; const c=y-hgt(x,z); if(c<=0){ let a=Math.max(0,s-.5),b=s; for(let k=0;k<6;k++){ const m=(a+b)/2; if(o.y+d.y*m<hgt(o.x+d.x*m,o.z+d.z*m)) b=m; else a=m; } L=b; kind='ground'; break; } if(y>26&&d.y>0) break; s+=clamp(c*.62,x*x+z*z<700?.11:.3,3); } }
  for(const w of walls){ const px=o.x-w.x,pz=o.z-w.z, dd=px*d.x+pz*d.z; if(-dd>L+w.w+2||dd>w.w+w.d) continue; const L_=[px*w.c-pz*w.s,o.y-w.y-w.h/2,px*w.s+pz*w.c],D_=[d.x*w.c-d.z*w.s,d.y,d.x*w.s+d.z*w.c],H=[w.w,w.h/2,w.d]; let a=0,b=1e9; for(let k=0;k<3;k++){ if(Math.abs(D_[k])<1e-6){ if(Math.abs(L_[k])>H[k]){ a=1;b=0; } continue; } const p=(-H[k]-L_[k])/D_[k],r=(H[k]-L_[k])/D_[k]; a=Math.max(a,Math.min(p,r)); b=Math.min(b,Math.max(p,r)); } if(a<b&&a>.02&&a<L){ L=a; kind=w.kind||'stone'; } }
  { const hl=Math.hypot(d.x,d.z); if(hl>.02){ const ux=d.x/hl,uz=d.z/hl, end=L*hl; let last=new Set(); for(let s=0;s<=end+3;s+=3){ const cx=o.x+ux*s,cz=o.z+uz*s; for(let i=-1;i<2;i++) for(let j=-1;j<2;j++){ const k=tkey(cx+i*6,cz+j*6); if(last.has(k)) continue; last.add(k); const C_=TG.get(k); if(!C_) continue; for(const t of C_){ const px=t.x-o.x,pz=t.z-o.z,a=px*ux+pz*uz; if(a<=0) continue; const m=px*uz-pz*ux; if(Math.abs(m)>=t.r) continue; const q=(a-Math.sqrt(t.r*t.r-m*m))/hl; if(q<L&&q>.02){ const y=o.y+d.y*q; if(y<t.y+t.h){ L=q; kind='wood'; } } } } } } }
  return [L,kind]; }
const _ld=v3(); const sees=(a,b)=>{ _ld.copy(b).sub(a); const l=_ld.length(); return solid(a,_ld.divideScalar(l),l)[0]>=l-.05; };
