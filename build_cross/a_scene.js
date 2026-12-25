// ================= light, sky, weather =================
const fogU={value:null}, litU={value:1};
const renderer=new T.WebGLRenderer({canvas:$('#view'),antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.xr.enabled=true; renderer.toneMapping=T.ACESFilmicToneMapping; renderer.toneMappingExposure=1.12; renderer.shadowMap.enabled=true; renderer.shadowMap.type=T.PCFShadowMap; renderer.xr.setReferenceSpaceType('local-floor');
const scene=new T.Scene(); scene.fog=new T.Fog('#a9b2ba',10,95);
const camera=new T.PerspectiveCamera(70,1,.04,420), rig=new T.Group(); rig.add(camera); scene.add(rig);
const hemi=new T.HemisphereLight('#dbe5f2','#8d949c',1.5); scene.add(hemi); fogU.value=new T.Color('#a9b2ba').convertLinearToSRGB();
const sun=new T.DirectionalLight('#e9eef6',.8); sun.castShadow=true; sun.shadow.mapSize.set(2048,2048); Object.assign(sun.shadow.camera,{left:-15,right:15,top:15,bottom:-15,near:1,far:70}); sun.shadow.bias=-.0006; sun.shadow.normalBias=.02; scene.add(sun.target,sun);
const fill=new T.DirectionalLight('#aebcc0',.4); fill.position.set(6,8,14); scene.add(fill);
const flash=new T.PointLight('#ffc27a',0,14,1.6); scene.add(flash);
const fireL=new T.PointLight('#ff9a4a',0,30,1.7); scene.add(fireL);            // whatever is burning
// the sky: a gradient you can turn from starlight to flat grey noon. Painted once per hour of the day, blended on a dome
const skyU={a:{value:new T.Color()},b:{value:new T.Color()},g:{value:new T.Color()},gd:{value:v3(0,0,-1)},st:{value:0},fl:{value:0},tm:{value:0},cc:{value:0}};
const skyM=new T.Mesh(new T.SphereGeometry(300,32,20),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:skyU,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform vec3 a,b,g,gd;uniform float st,fl,tm,cc;varying vec3 d;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
   void main(){vec3 q=normalize(d);float u=max(q.y,0.);vec2 c=q.xz/(u+.22);vec2 wd=vec2(tm*.011,tm*.004);float cl=n(c*1.3+wd)*.52+n(c*2.9+4.+wd*1.5)*.29+n(c*6.3+wd*2.4)*.13+n(c*13.+wd*3.)*.06;vec3 k=mix(a,b,smoothstep(0.,.55,u));k*=.80+.42*cl;float cd=smoothstep(.40,.66,cl+.10*(n(c*2.1-wd)-.5));float un=smoothstep(.50,.86,cl);vec3 cw=mix(mix(a,vec3(.93,.94,.96),.55),a*.62,un);k=mix(k,cw,cd*cc*smoothstep(.02,.18,u));float gl=pow(max(dot(q,gd),0.),5.);k+=g*gl*(1.-u*.6)*(.7+.6*cl);
   if(st>.01){vec2 s=q.xz/(u+.3)*70.;float r=h(floor(s));vec2 o=fract(s)-.5;k+=st*step(.985,r)*smoothstep(.25,.0,length(o))*smoothstep(.05,.3,u)*smoothstep(.55,.35,cl);}
   k+=vec3(1.,.72,.42)*fl*smoothstep(.45,0.,u)*pow(max(-q.z,0.),2.);gl_FragColor=vec4(k,1.);\n#include <colorspace_fragment>\n}`})); skyM.frustumCulled=false; skyM.renderOrder=-10; scene.add(skyM);
// top, horizon, sun glow, where it is; how bright each thing is; fog
const SKY={
  predawn:{b:'#0a0f18',a:'#18202b',g:'#1c2836',az:1.9,st:.9,sun:.20,sc:'#9fb6da',se:.9,hemi:.30,fill:.12,env:.10,near:14,far:120,fog:'#111821',lit:.12,back:.17,bc:'#8da4c4'},
  fog:{b:'#7c8791',a:'#99a2a9',g:'#5a5048',az:1.7,st:0,sun:.25,sc:'#e2e6ee',se:.35,hemi:1.35,fill:.3,env:.5,near:3,far:43,fog:'#99a2a9',lit:.8,back:.0,bc:'#99a2a9'},
  haze:{b:'#7e8993',a:'#a9b0b6',g:'#6d5a46',az:1.55,st:0,sun:.6,sc:'#f2e6d4',se:.35,hemi:1.35,fill:.34,env:.54,near:6,far:74,fog:'#a2aab1',lit:.88,back:.30,bc:'#c9cfd4'},
  morning:{b:'#7a8794',a:'#b9bfc3',g:'#8a6a48',az:1.35,st:0,sun:1.15,sc:'#ffe3c0',se:.35,hemi:1.35,fill:.38,env:.58,near:14,far:135,fog:'#aab2b9',lit:.95,back:.80,bc:'#ffffff'},
  noon:{b:'#8f979e',a:'#bcc2c6',g:'#3c3a36',az:.2,st:0,sun:.7,sc:'#eef1f6',se:.9,hemi:1.6,fill:.42,env:.62,near:12,far:120,fog:'#afb6bc',lit:1,back:.82,bc:'#fbfdff'},
  snow:{b:'#878f97',a:'#a9b0b6',g:'#000000',az:.2,st:0,sun:.3,sc:'#eef1f6',se:.9,hemi:1.5,fill:.4,env:.6,near:4,far:66,fog:'#a4abb2',lit:.92,back:.35,bc:'#c9d0d6'},
  clear:{b:'#4f7fb4',a:'#c3d2de',g:'#7a6038',az:1.9,st:0,sun:2.5,sc:'#fff0d6',se:.42,hemi:1.25,fill:.35,env:.62,near:20,far:190,fog:'#b9c7d4',lit:1,back:.95,bc:'#ffffff'},
  dusk:{b:'#2a3040',a:'#6d6263',g:'#a5532a',az:-1.75,st:.15,sun:.75,sc:'#ff9e63',se:.16,hemi:.55,fill:.2,env:.26,near:12,far:120,fog:'#4d4b52',lit:.42,back:.40,bc:'#c0a498'},
  night:{b:'#060910',a:'#0d121a',g:'#0c1420',az:2.4,st:.8,sun:.26,sc:'#8fa9d8',se:.85,hemi:.23,fill:.10,env:.075,near:10,far:100,fog:'#0a0e14',lit:.08,back:.105,bc:'#8da4c4'}};
{ const CC={clear:.92,morning:.34,noon:.42,dusk:.30}; for(const k in SKY) SKY[k].cc=CC[k]||0; }
const NOW={}, KEYC=['a','b','g','sc','fog','bc']; let skyT=null;
const backU={value:new T.Color(1,1,1)};
{ const s=SKY.noon; for(const k in s) NOW[k]=KEYC.includes(k)?new T.Color(s[k]):s[k]; }
function sky(name,secs=0){ const to={},s=SKY[name]; NOW.name=name; for(const k in s) to[k]=KEYC.includes(k)?new T.Color(s[k]):s[k]; const from={}; for(const k in s) from[k]=NOW[k].isColor?NOW[k].clone():NOW[k]; skyT={from,to,t:0,d:Math.max(.001,secs)}; if(!secs) stepSky(1); bakeEnv(name); }
const envs={}; function bakeEnv(name){ if(!envs[name]){ const s=SKY[name],c=document.createElement('canvas'); c.width=64;c.height=32; const x=c.getContext('2d'),q=x.createLinearGradient(0,0,0,32); q.addColorStop(0,s.b); q.addColorStop(.49,s.a); q.addColorStop(.52,'#8d949a'); q.addColorStop(1,'#59606a'); x.fillStyle=q; x.fillRect(0,0,64,32); const t=new T.CanvasTexture(c); t.colorSpace=T.SRGBColorSpace; t.mapping=T.EquirectangularReflectionMapping; const p=new T.PMREMGenerator(renderer), xr=renderer.xr.enabled; renderer.xr.enabled=false; envs[name]=p.fromEquirectangular(t).texture; renderer.xr.enabled=xr; p.dispose(); t.dispose(); } }
let envOn=''; const flares=[]; let fogMul=1;
const lit=()=>flares.reduce((m,f)=>Math.max(m,f.b||0),0);
function stepSky(dt){ if(skyT){ skyT.t=Math.min(1,skyT.t+dt/skyT.d); const k=skyT.t*skyT.t*(3-2*skyT.t); for(const q in skyT.to){ if(skyT.to[q].isColor) NOW[q].copy(skyT.from[q]).lerp(skyT.to[q],k); else NOW[q]=lerp(skyT.from[q],skyT.to[q],k); } if(skyT.t>=1) skyT=null; }
  if(envOn!==NOW.name&&envs[NOW.name]){ envOn=NOW.name; scene.environment=envs[NOW.name]; }
  let L=0,at=null; for(const f of flares) if((f.b||0)>L){ L=f.b; at=f; } const dk=1-Math.min(1,NOW.lit*1.4);
  skyU.a.value.copy(NOW.a); skyU.b.value.copy(NOW.b); skyU.g.value.copy(NOW.g); skyU.st.value=NOW.st*(1-L*.7); skyU.cc.value=NOW.cc; skyU.tm.value+=dt; const sx=Math.sin(NOW.az),sz=-Math.cos(NOW.az); skyU.gd.value.set(sx,.08,sz).normalize();
  sun.position.set(sx*24,24*NOW.se/Math.max(.2,1-NOW.se*.4),sz*24); sun.color.copy(NOW.sc); sun.intensity=NOW.sun; hemi.intensity=NOW.hemi; if(at){ sun.position.set(at.p.x*.6+Math.sin(at.t*1.9)*1.2,at.p.y*.75+6,at.p.z*.8); sun.color.set('#ffeccd'); sun.intensity=NOW.sun+L*2.7*dk; hemi.intensity+=L*.3*dk; } sun.target.position.set(rig.position.x,rig.position.y,rig.position.z); sun.position.add(sun.target.position);
  fill.intensity=NOW.fill; scene.environmentIntensity=NOW.env+L*.12*dk; scene.fog.color.copy(NOW.fog); if(L) scene.fog.color.lerp(col.set('#4a4a44'),L*.32*dk); scene.fog.near=NOW.near*fogMul; scene.fog.far=NOW.far*fogMul; fogU.value.copy(scene.fog.color).convertLinearToSRGB(); litU.value=NOW.lit+L*.45*dk; if(typeof backM!=='undefined') backM.material.uniforms.k.value=clamp(1.36-scene.fog.far/130,.2,1); backU.value.copy(NOW.bc).multiplyScalar(NOW.back+L*.10*dk); skyU.fl.value=Math.max(0,skyU.fl.value-dt*2.2); }

// how sharp the headset draws. Starts at the lenses' own resolution with clean edges, and gives ground only if the headset cannot keep up
const SHARP={q:1,fov:.3,ema:1/72,slow:0,t:0}; try{ SHARP.q=clamp(+localStorage.getItem('cross-sharp')||1,.7,1); }catch{}
SHARP.go=s=>{ let n=1.3; try{ n=XRWebGLLayer.getNativeFramebufferScaleFactor(s)||n; }catch{} SHARP.fov=.3; SHARP.slow=SHARP.t=0; renderer.xr.setFramebufferScaleFactor(clamp(n,1,1.4)*SHARP.q); };
SHARP.tick=dt=>{ if(dt>.2) return; SHARP.t+=dt; if(SHARP.t<5) return; SHARP.ema+=(dt-SHARP.ema)*.02; SHARP.slow=SHARP.ema>1/60?SHARP.slow+dt:Math.max(0,SHARP.slow-dt*.5); if(SHARP.slow>4){ SHARP.slow=0; if(SHARP.fov<.85){ SHARP.fov+=.28; renderer.xr.setFoveation(SHARP.fov); } else if(SHARP.q>.7){ SHARP.q=Math.max(.7,SHARP.q-.1); SHARP.fov=.3; SHARP.t=-600; try{ localStorage.setItem('cross-sharp',SHARP.q); }catch{} } } };
