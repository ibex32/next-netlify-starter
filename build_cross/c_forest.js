const closeBy=(x,z)=>x*x+z*z<30*30;      // near enough to count the sides
// The barn west of the north road, the house across from it. [x, z, half width, half depth, turn]
const FARM={barn:[-13,-59,5.6,4.3,0],house:[17.5,-62.5,5.8,3.5,-.16],sty:[8.6,-71.5,2.2,1.25,1.2],yard:[14.5,-54.5,5.5,3,0]};
function inVill(x,z){ return z<-74&&z>-124&&Math.abs(x-43)<14+(-74-z)*.36; }      // open fields up to the village on the far ridge
function inFarm(x,z,m){ for(const k in FARM){ const [X,Z,w,d,a]=FARM[k], c=Math.cos(a),s=Math.sin(a), u=(x-X)*c-(z-Z)*s, v=(x-X)*s+(z-Z)*c; if(Math.abs(u)<w+m&&Math.abs(v)<d+m) return true; } return false; }
// ================= the forest =================
const paint=(w,h,f)=>{ const c=canvasTex(w,h,f); c.draw(); return c.t; };
const RND=seeded(4411), HILL=(x,z)=>Math.hypot(x/1.12,(z-4));
const treeT=texL.load('art/trees.webp?v=4',()=>game&&(game.trees=true)); treeT.colorSpace=T.SRGBColorSpace; treeT.anisotropy=4;
// kind: cell, width, height, trunk radius at the foot, bare trunk height
const TK=[[0,0,8,16,.17,7],[1,0,8,16,.19,5],[2,0,8,16,.16,9],[3,0,6.5,13,.2,3.9],[0,1,6.5,13,.15,3.4],[1,1,4,8,.09,.4],[2,1,4,8,.19,7],
  // one-sided, double-stemmed, thin, bowed down, broad, standing dead, top shot off, and two crooked small ones
  [3,1,8,16,.18,6],[0,2,8,16,.17,7],[1,2,8,16,.16,4.4],[2,2,8,16,.12,1.4],[3,2,8,16,.22,2],[0,3,8,16,.15,5],[1,3,8,16,.19,4.4],[2,3,4,8,.09,.3],[3,3,4,8,.10,.2]];
const small=k=>k===5||k===14||k===15, FK={0:0,1:1,2:2,7:4,9:5,11:7}, tall=k=>FK[k]!==undefined;      // FK: the modelled tree behind each picture
const TREES=[];
{ const near=(x,z,m)=>TREES.some(t=>Math.abs(t.x-x)<m&&Math.abs(t.z-z)<m&&Math.hypot(t.x-x,t.z-z)<m), dens=(x,z)=>{ // how thick the wood is here
    const h=HILL(x,z), jd=Math.hypot((x-JX)/1.35,z-JZ+3); if(h<19) return 0; if(jd<23) return 0; if(bil(RD_,x,z)>0) return 0; let k=.25;
    if(x<-26) k=.95; if(z>24) k=1; if(z<-80) k=1; if(x>58) k=.75; if(x>20&&x<58&&z>-34&&z<30) k=.5; if(z<-20&&z>-76&&x>-30&&x<56) k=.10; if(h<27) k*=.42; return k; };
  for(let i=0;i<26000&&TREES.length<1750;i++){ const x=RND(-126,126),z=RND(-126,126),d=dens(x,z); if(RND()>d||RND()>(Math.hypot(x,z)<85?1:.7)) continue; const [ra]=[Math.min(...ROADS.map(P=>segD(x,z,P)[0]))]; if(ra<5) continue; if(segD(x,z,DRAW)[0]<3.4&&RND()<.8) continue; if(inFarm(x,z,2.5)) continue; if(near(x,z,d>.8?2.2:2.8)) continue; const r=RND(), k=d<.3?(r<.4?6:r<.7?4:3):r<.30?0:r<.55?1:r<.80?2:r<.86?3:r<.91?4:r<.985?5:6; TREES.push({x,z,k,s:RND(.82,1.16),a:RND(6.28)}); }
  // a few of our own on the hill: enough to hide behind, enough for a shell to burst in
  for(const [x,z,k] of [[-6,-13,6],[6,1.5,2],[-12,-1,0],[13,-1,2],[-5,11,1],[10,12,6],[-19,1,2],[2,23,1],[20,2,3],[-12,12,2],[14,-11,6],[-14,-14,4],[-1,-17,3]]) TREES.push({x,z,k,s:1,a:RND(6.28),own:1});
  for(let i=0;i<330;i++){ const x=RND(-75,75),z=RND(-85,75); if(HILL(x,z)<17||bil(RD_,x,z)>0||Math.hypot(x-JX,z-JZ)<15||near(x,z,1.6)||segD(x,z,ROADS[1])[0]<5||inFarm(x,z,1.2)) continue; TREES.push({x,z,k:5,s:RND(.25,.62),a:RND(6.28),low:1}); } }
for(let i=TREES.length-1;i>=0;i--) if(inVill(TREES[i].x,TREES[i].z)&&!TREES[i].low) TREES.splice(i,1);      // cleared after the wood is grown, so every other tree stays where it was
for(const t of TREES){ const q=Math.abs(Math.sin(t.x*12.9898+t.z*78.233)*43758.5453)%1, near_=HILL(t.x,t.z)<46; if(t.k<3){ if(near_) t.k=[0,1,2,7,9,11,7,1][q*8|0]; else t.k=q<.15?0:q<.30?1:q<.45?2:q<.57?7:q<.65?8:q<.76?9:q<.82?10:q<.92?11:q<.96?12:13; } else if(t.k===5) t.k=q<.36?5:q<.70?14:15; if(t.k===4&&HILL(t.x,t.z)<46) t.k=3; const k=TK[t.k]; t.y=hgt(t.x,t.z)-.12; t.r=k[4]*t.s; if(!t.low&&!small(t.k)) t.w=addTrunk(t.x,t.z,t.r*1.05,k[3]*t.s*.9); }
const swayU={t:{value:0},k:{value:.4},head:{value:v3()}};
const treeMat=new T.MeshLambertMaterial({map:treeT,alphaTest:.42,side:T.DoubleSide}); treeMat.alphaToCoverage=true;
treeMat.onBeforeCompile=s=>{ s.uniforms.tT=swayU.t; s.uniforms.tK=swayU.k; s.uniforms.hd=swayU.head; s.fragmentShader='varying float vTn;\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=vTn;'); s.vertexShader='varying float vTn;attribute vec4 aI,aJ;uniform float tT,tK;uniform vec3 hd;\n'+s.vertexShader.replace('#include <uv_vertex>','float th=fract(sin(dot(aI.xz,vec2(12.99,78.23)))*4375.5);float fl=step(.5,fract(th*7.));vMapUv=vec2((aJ.x+mix(uv.x,1.-uv.x,fl)*.992+.004)*.25,1.-(aJ.y+1.-uv.y)*.25);vTn=.80+.34*fract(th*31.);').replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);')
   .replace('#include <begin_vertex>',`vec3 rt;if(aJ.z<-50.){vec2 q=normalize(aI.xz-hd.xz);rt=vec3(-q.y,0.,q.x);}else rt=vec3(cos(aJ.z),0.,sin(aJ.z));float hh=position.y*aI.w*aJ.w;vec3 transformed=aI.xyz+rt*position.x*aI.w*aJ.w*.5*(.86+.30*fract(th*17.))+vec3(0.,hh,0.);float sw=hh*hh*.00055*tK;transformed.x+=sw*(sin(tT*.9+aI.x*.7)+.5*sin(tT*2.3+aI.z));transformed.z+=sw*.6*sin(tT*.7+aI.z*.9);`); };
let treeM, trunkM, trunkN, treeH; const trunkG=n=>{ const c=new T.CylinderGeometry(.62,1.22,1,n,1,true).translate(0,.5,0), u=c.attributes.uv; for(let i=0;i<u.count;i++) u.setXY(i,.004+u.getX(i)*.492,u.getY(i)*3.2); return c; };
/*FIRS*/
function plant(){ const L=[]; for(const t of TREES){ if(t.gone) continue; const k=TK[t.k], near=HILL(t.x,t.z)<38, h=k[3]; if(near) for(let i=0;i<(t.k===3||t.k===4?2:3);i++) L.push([t.x,t.y,t.z,t.s,k[0],k[1],t.a+i*PI/(t.k===3||t.k===4?2:3),h,t]); else L.push([t.x,t.y,t.z,t.s,k[0],k[1],-99,h,t]); }
  const g=new T.InstancedBufferGeometry(); g.setAttribute('position',new T.Float32BufferAttribute([-.5,0,0,.5,0,0,.5,1,0,-.5,1,0],3)); g.setAttribute('normal',new T.Float32BufferAttribute([0,1,0,0,1,0,0,1,0,0,1,0],3)); g.setAttribute('uv',new T.Float32BufferAttribute([0,0,1,0,1,1,0,1],2)); g.setIndex([0,1,2,0,2,3]); L.sort((a,b)=>Math.hypot(a[0],a[2])-Math.hypot(b[0],b[2]));
  g.setAttribute('aI',new T.InstancedBufferAttribute(new Float32Array(L.flatMap(q=>q.slice(0,4))),4)); g.setAttribute('aJ',new T.InstancedBufferAttribute(new Float32Array(L.flatMap(q=>q.slice(4,8))),4)); g.instanceCount=L.length; if(treeM){ treeM.geometry.dispose(); treeM.geometry=g; } else { treeM=new T.Mesh(g,treeMat); treeM.frustumCulled=false; scene.add(treeM); } treeM.userData.own=L.map(q=>q[8]); firOn.clear(); if(firM) firM.forEach(m=>m.count=0); firT=0;
  const N=TREES.filter(t=>!t.gone&&HILL(t.x,t.z)<58&&!small(t.k)&&t.k!==4), c=trunkG(7); if(trunkM){ scene.remove(trunkM); trunkM.dispose(); } if(trunkN){ scene.remove(trunkN); trunkN.dispose(); } const near=N.filter(t=>closeBy(t.x,t.z)); for(let i=N.length-1;i>=0;i--) if(closeBy(N[i].x,N[i].z)) N.splice(i,1); const c2=trunkG(20); const lay_=(g,L)=>{ const Q_=new T.InstancedMesh(g,trunkMat,Math.max(1,L.length)); Q_.count=L.length; Q_.castShadow=Q_.receiveShadow=true; Q_.frustumCulled=false; L.forEach((t,i)=>{ Q_.setColorAt(i,col.set(t.k===3?'#b9b4ae':['#ffffff','#dcd6d0','#f2e6da','#c9c8c4'][Math.abs(t.x*9|0)%4])); Q_.setMatrixAt(i,M.compose(A.set(t.x,t.y,t.z),Q.setFromAxisAngle(UP,(t.a-PI)*.13),B.set(t.r,TK[t.k][5]*t.s+.4,t.r))); }); scene.add(Q_); return Q_; }; trunkM=lay_(c,N); trunkN=lay_(c2,near); }
const trunkMat=new T.MeshLambertMaterial({map:(()=>{ const t=texL.load('art/bark.webp?v=1'); t.colorSpace=T.SRGBColorSpace; t.wrapS=t.wrapT=T.RepeatWrapping; t.anisotropy=8; return t; })()});
// ---------- the painted distance: three ranks of forest and the ridge beyond them, all round ----------
const backT=texL.load('art/treeline.webp'); backT.colorSpace=T.SRGBColorSpace; backT.wrapS=T.RepeatWrapping; backT.repeat.set(3,1); backT.anisotropy=4;
const backM=new T.Mesh(new T.CylinderGeometry(127,127,32,48,1,true),new T.ShaderMaterial({side:T.BackSide,transparent:true,uniforms:{map:{value:backT},c:backU,f:{value:scene.fog.color},k:{value:.25}},vertexShader:'varying vec2 u;void main(){u=vec2(uv.x*3.,uv.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform sampler2D map;uniform vec3 c,f;uniform float k;varying vec2 u;void main(){vec4 t=texture2D(map,u);if(t.a<.02)discard;gl_FragColor=vec4(mix(t.rgb*c,f,k),t.a);\n#include <colorspace_fragment>\n}'})); backM.position.y=19; backM.renderOrder=-9; scene.add(backM);
// ================= built things =================
const SNOWC='#e8eef6';
const PM=[MAT.earth,MAT.timber], PG=new T.Group(); scene.add(PG); const solids=[]; const snowMat=new T.MeshStandardMaterial({color:'#dfe6ee',normalMap:MAT.earth.normalMap,normalScale:nv(.35),roughness:.93,metalness:0,envMapIntensity:.6}); const caps=(parts,g)=>{ const S_=parts.filter(p=>p[1]===SNOWC); if(S_.length){ const m=new T.Mesh(model(S_,0,1),snowMat); m.receiveShadow=true; g.add(m); } return parts.filter(p=>p[1]!==SNOWC); };
const FLOG=[], putAll=P=>{ const C={}; for(const p of P){ const k=Math.floor((p[2]+200)/34)+'_'+Math.floor((p[4]+200)/34); (C[k]??=[]).push(p); } for(const k in C) put(C[k]); };
const put=(parts0,g=PG)=>{ const parts=caps(parts0,g), geo=model(parts,.12,1); const m=new T.Mesh(geo,geo.groups.length?[stoneMat,MAT.timber]:stoneMat); m.castShadow=m.receiveShadow=true; g.add(m); return m; };
const SITE={};
/*RUINS*/
const  st=()=>pick(['#cfc8ba','#b9b2a5','#a9a398','#b4b0a9','#c4b59c','#aaa99d']), wd=()=>pick(['~#8d7f6a','~#7a6d5a','~#998a74']);
const slab=(P,x,z,w,h,d,ry=0,o={})=>{ const y=hgt(x,z)-.35; const [g1,g2]=wallG(w,h+.35,d,x,z,ry,h>1.15); P.push([g1,o.c||st(),x,y,z,0,ry,0]); if(!o.bare) P.push([g2,SNOWC,x,y,z,0,ry,0]); addWall(x,z,w,h+.2,d,ry,{kind:o.kind||'stone'}); };
{ const P=[],PILE=[],POLE=[]; SITE.pile=PILE; SITE.poles=POLE;
  farm(); war();
  // field walls, broken where the shells found them
  const run_=(x0,z0,x1,z1,h=.95)=>{ const L=Math.hypot(x1-x0,z1-z0),n=Math.round(L/3.1),ry=-Math.atan2(z1-z0,x1-x0); for(let i=0;i<n;i++){ if(RND()<.2) continue; const t=(i+.5)/n; slab(P,lerp(x0,x1,t),lerp(z0,z1,t),L/n/2+.05,h*RND(.6,1.05),.24,ry); } }; run_(-6,-51,-28,-48); run_(10,-52,30,-52); run_(12,-38,26,-32); run_(-8,-34,-26,-30,.85); run_(9,-62,7,-78); run_(-7,-66,-6,-80);
  // a wayside cross, a signpost and what is left of a truck that tried
  { const x=8.4,z=-39.6,y=hgt(x,z); stain(x,z,.06,.62,.62,.7,.4); addProp('cross',propMat('cross',{mat:{metalness:.6},detail:9,tone:.45,bump:.3}),G_=>{ G_.position.set(x,y+.03,z); G_.rotation.set(.012,.06,-.03); },16); addWall(x,z,.42,1.1,.42,.06,{kind:'stone'}); }
  { const x=22,z=-45.4,y=hgt(x,z)+.1,a=.35; truck(x,y,z,a); addWall(x,z,2.9,1.7,1,a,{kind:'metal'}); }
  for(let i=0;i<5;i++) for(let k=0;k<4-Math.floor(i/2);k++){ const x=-30+k*.36+(i%2)*.18,z=-15,y=hgt(-29.5,z)+.17+i*.3; PILE.push([x,y,z,i]); } addWall(-29.4,-15,.8,1.3,1.7,0,{kind:'wood'});
  // telegraph poles down the road, wires down
  const R=ROADS[0]; for(let i=5;i<R.length-4;i+=8){ const [x,z]=R[i], X=x+4.9,y=hgt(X,z),l=RND(-.09,.09); POLE.push([X,z,l]); addTrunk(X,z,.12,6); }
  for(let i=0;i<14;i++){ const x=RND(-60,60),z=RND(-78,50); if(HILL(x,z)<15||bil(RD_,x,z)>0||Math.hypot(x-JX,z-JZ)<9) continue; const L=RND(3.5,7.5),a=RND(6.28),y=hgt(x,z)+.16; if(Math.hypot(x+4,z+34)<6.5||inFarm(x,z,3)) continue; FLOG.push([x,z,L,a,L>4.8]); addWall(x,z,L/2,.5,.2,a,{kind:'wood',low:1}); }     // blown-down trunks
  putAll(P); }
