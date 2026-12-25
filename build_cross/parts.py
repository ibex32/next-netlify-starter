line=lambda s:I[find(s)]
sol=cut('// ================= soldiers','// ================= weapons'); sol='\n'.join(l for l in sol.split('\n') if not l.startswith('const CAP='))
sol=rep(sol,('varying vec3 vR;\\nmat4 bm','varying vec3 vR;varying float vBd;\\nmat4 bm'),('vR=position;','vR=position;vBd=mod(floor(iF.w/32768.),2.);'),("s.fragmentShader='varying vec3 vC;","s.fragmentShader='varying float vBd;varying vec3 vC;"),('vec3 tn=vT.rgb;','if(vBd>.5&&vC.y<.5&&vR.y>.712&&vR.z>.0){float bq=smoothstep(.806,.782,vR.y+.35*max(0.,vR.z-.13)-.18*max(0.,abs(vR.x)-.035));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.045,.03,.02)*(.7+.9*h3(floor(vR*900.))),bq*.86);}vec3 tn=vT.rgb;'),('soldier.json?v=5','soldier.json?v=7'),("tx('soldier.jpg',true)","tx('soldier.jpg?v=2',true)"),("SOL.list.sort((p,q)=>q.z-p.z);","for(const f of SOL.list) f.dd=(f.x-head.x)**2+(f.z-head.z)**2; SOL.list.sort((p,q)=>p.dd-q.dd);"),("near=a<(WATCH?3:inVR()?4:7)&&f.z>(inVR()?-15:-24)","near=a<(inVR()?4:7)&&f.dd<(inVR()?120:500)"),("far:mk('i2',26)","far:mk('i2',52)"))
sol=rep(sol,('s.uniforms.bt={value:SOL.tex}','s.uniforms.bt=SOL.bt'),('SOL.tex.needsUpdate=true;','SOL.tex.needsUpdate=true; SOL.bt={value:SOL.tex};'),('S.m.setMatrixAt(i,M.compose(A.set(f.x,f.y0,f.z),Q.setFromEuler(E.set(0,f.yaw,0)),B.set(h,h,h)))','S.m.setMatrixAt(i,manM(f,h))'),('SOL.list.sort((p,q)=>p.dd-q.dd); for(const f of SOL.list){ const near','SOL.list.sort((p,q)=>p.dd-q.dd); const paras=drawPara(); for(const f of SOL.list){ if(paras&&f.look.para) continue; const near'))
wep=cut('// ================= weapons','// ================= particles'); wep='\n'.join(l for l in wep.split('\n') if not l.startswith('const SLOT=') and not l.startswith('const PIVOT='))
wep=rep(wep,("if(o.m.position.y<.06&&o.v.y<0){ o.m.position.y=.06;","const fy=hgt(o.m.position.x,o.m.position.z)+.03; if(o.m.position.y<fy&&o.v.y<0){ o.m.position.y=fy;"),("()=>portrait(i)","()=>{}"),("portrait(i);","0;"))
par=rep(cut('// ================= particles','// ================= sound'),("const fl=q.z<-1.25&&q.z>-14?hgt(q.x,q.z):q.z>-.75?.05:0; if(fl&&","const fl=q.vy<0?hgt(q.x,q.z):-99; if("))
aud=rep(cut('// ================= sound','// ================= state'),("ag.gain.value=.16","ag.gain.value=.17"))
heatc=rep(cut('// barrels heat up','// ================= grenades'),
 ("const waist=p=>Math.hypot(p.x-head.x,p.z-head.z)<.42&&p.y<head.y-.4&&p.y>head.y-1.05&&p.z>head.z-.3;","const waist=p=>{ const l=local(p,D); return Math.hypot(l.x,l.z)<.42&&l.y<-.4&&l.y>-1.05&&l.z>-.28; };"),
 ("A.set(head.x+(gun.hand?-.2:.2),head.y-.62,head.z-.12).clone()","onBody(gun.hand?-.19:.19,-.62,.12)"),
 ("clods.add(gun.pos.x+.03,gun.pos.y+.06,gun.pos.z-.05,rand(1.2,2.2),rand(1.4,2.4),rand(-.3,.5)","clods.add(gun.pos.x,gun.pos.y+.06,gun.pos.z,you.right.x*rand(1.2,2.2)+rand(-.2,.2),rand(1.4,2.4),you.right.z*rand(1.2,2.2)+rand(-.2,.2)"),
 ("if(strike(","if(strike(") if "if(strike(" in cut('// barrels heat up','// ================= grenades') else ("const byHand=","const byHand="),
 ("Fresh ones are at your waist","Fresh ones are in your pouch, at the waist"),("Empty. A drops it, or just swap in a fresh one","Empty. A drops it, then take a fresh one from your pouch"),
 ("L1&&run.ap","false&&run.ap"))
nadel='\n'.join([line('const nadeMat='),line('const NG=')])
car='\n'.join(line(s) for s in ('function carLook','function placeCar','function carHit'))
inp=cut('// ================= input','function placeGuns')
inp=rep(inp,("ptr=new T.Vector2(0,.05), keys={};","ptr=new T.Vector2(0,.0), keys={}; let hoverIn=false;"),
 ("const setPtr=e=>{","const setPtr=e=>{ hoverIn=e.pointerType!=='touch';"),
 ("$('#mor').onclick=mortars; ",""),("$('#quit').onclick=()=>menu();","$('#quit').onclick=()=>pause(); V.addEventListener('pointerleave',()=>hoverIn=false); $('#run').onclick=()=>runTo(target); $('#halt').onclick=challenge; $('#grab').onclick=()=>G.grab?G.grab():useHandy(); $('#zook').onclick=()=>ZK.up?dropZook():takeZook(1); $('#swapg').onclick=()=>cycle(); for(const [b,v] of [['#tl',-1],['#tr',1]]){ $(b).addEventListener('pointerdown',()=>turnBtn=v); for(const n of ['pointerup','pointercancel','pointerleave']) $(b).addEventListener(n,()=>turnBtn=0); }"),
 ("$('#aid').onclick=()=>{ const m=mates.find(m=>m.on&&m.down&&!m.gone); if(m) patch(m); };","$('#aid').addEventListener('pointerdown',e=>{ aidOn=true; try{ e.target.setPointerCapture(e.pointerId); }catch{} }); for(const n of ['pointerup','pointercancel','lostpointercapture']) $('#aid').addEventListener(n,()=>aidOn=false);"),
 ("if(e.code==='KeyM') mortars();","if(e.code==='KeyW') runTo(target); if(e.code==='KeyB') ZK.up?dropZook():takeZook(1); if(e.code==='KeyF') challenge(); if(e.code==='KeyE'){ if(G.grab){ G.grab(); return; } if(handy()){ useHandy(); return; } const l=lootHere(); if(l!==null) takeGun(l); }"),
 ("if(/^Digit[1-6]$/.test(e.code)) wield(+e.code[5]-1);",""),
 ("if(e.code==='Escape'&&(G.state==='fight'||G.state==='range')) menu();","if(e.code==='Escape'&&G.state==='play') pause();"))
hnd=cut('function point(armed)','// lay the barrel')+'\n'+cut('let busyHand=false;','function holdVR(dt)')
hnd=rep(hnd,("vig,board.mesh,ammoM","vig,capM,ammoM"),("G.state==='fight'","G.state==='play'"),("&&!WATCH",""),("G.env==='night'","dark()"),("if(held.k===2&&held.hand===i){ g='knife'; at=knifeM; } else ",""))
vr=cut('// ================= VR session','let hudT=0;')
vr=rep(vr,("camera.getWorldPosition(A); if(!Number.isFinite(A.x+A.y+A.z))","A.copy(p).applyMatrix4(rig.matrix); if(!Number.isFinite(A.x+A.y+A.z))"),("const off=Math.abs(A.x)>2.3||A.z<-1.35||A.z>.93||A.y<.4||A.y>2.2;","const off=Math.hypot(A.x,A.z)>.95||A.y<.3||A.y>2.3;"),("rig.rotation.set(0,0,0); mits.forEach","rig.rotation.set(0,0,0); lineM.visible=false; capM.visible=false; mits.forEach"),("size(); menu(); document.fonts?.load('400 50px \"Saira Stencil One\"').then(()=>{ if(WATCH) return; hud(); if(ui) panel.draw(); })","size(); document.fonts?.load('400 50px \"Special Elite\"').then(()=>{ hud(); if(ui) panel.draw(); })"))
vr='\n'.join(l for l in vr.split('\n') if not l.startswith('function hold()') and not l.startswith('function carryOn()') and not l.startswith('function heldStep'))
import re as _r
vr=rep(vr,('await renderer.xr.setSession(s); renderer.xr.setFoveation(.8);','SHARP.go(s); await renderer.xr.setSession(s); renderer.xr.setFoveation(SHARP.fov);'))
vr=_r.sub(r"\$\('#note'\)\.textContent=vrOK\?'[^']*':'[^']*'","$('#note').textContent=vrOK?'Stand up for this one, with a clear metre round you. You will turn right round, and duck for real.':'Headphones on. Mouse aims and turns, click fires, S ducks, W runs to the hole you look at, R reloads, G throws.'",vr)
tune='\n'.join(I[find('const TUNE = {'):find('// mag, seconds per shot')]).replace('ally: 1.25,','').replace("const EYE=1.62, GROUND=1.0, TOP=1.36, PZ=-.95, BACK=1.0, BACKTOP=2.4, KEY='stand-to-v1';","const EYE=1.62;")
guns=cut('const GUNS = [','const MATES')
J=rep(R('j_loop.js'),('/*INPUT*/',inp),('/*HANDS*/',hnd),('/*VR*/',vr),('/*SIZE*/',''))
code='\n'.join(['let game=null; const WATCH=false;',tune,guns,helpers,R('a_scene.js'),R('b_world.js'),R('x_thin.js'),R('q_props.js'),(R('c_forest.js')+'\n'+R('c_floor.js')).replace('/*RUINS*/',R('c_ruins.js')+'\n'+R('x_kit.js')+'\n'+R('x_farm.js')+'\n'+R('x_tank.js')+'\n'+R('x_war.js')).replace('/*FIRS*/',R('c_fir.js')),R('d_holes.js'),sol,wep,R('l_para.js')+'\n'+R('x_dress.js'),par,aud,R('e_core.js'),heatc,R('f_foes.js').replace('/*CARPARTS*/',car),R('g_men.js').replace('/*NADELINES*/',nadel),R('m_life.js'),R('s_wound.js'),R('t_tracks.js'),R('u_wreck.js'),R('v_cold.js'),R('n_zook.js'),R('k_watch.js'),R('x_life.js')+'\n'+R('h_day.js'),R('o_night.js'),R('i_ui.js'),'const BUILT=%d;'%(__import__('time').time()//60),R('r_smooth.js'),J])
code=code.replace("fetch('art/say","fetch('art/say")

code=rep(code,('near?0:.8','near?0:SHARP.fov'),('Math.min(real,.05); last=now;','Math.min(real,.05); last=now; if(inVR()) SHARP.tick(real);'))

code=rep(code,('m[0]+=n0.getX(t+k);m[1]+=n0.getY(t+k);m[2]+=n0.getZ(t+k); }','}{ const X=[0,1,2].map(k=>[p0.getX(t+k)*sx,p0.getY(t+k)*sy,p0.getZ(t+k)*sz]),a=[0,1,2].map(k=>X[1][k]-X[0][k]),b=[0,1,2].map(k=>X[2][k]-X[0][k]); m[0]=a[1]*b[2]-a[2]*b[1];m[1]=a[2]*b[0]-a[0]*b[2];m[2]=a[0]*b[1]-a[1]*b[0]; }'))

code=rep(code,("if(!SOL.ready) return; let a=0,b=0;","if(!SOL.ready) return; let a=0,b=0; if(typeof bodies!=='undefined') for(const q of bodies) SOL.list.push(q);"),
 ("const one=!both&&near&&AI.w>.35, L=one?(side>0?2:1):0; if(L+gun.i*4!==AI.L){ AI.L=L+gun.i*4; const put=o=>o.traverse(q=>q.layers.set(L)); gunMesh.forEach((m,i)=>m.traverse(q=>q.layers.set(i===gun.i?L:0))); [gripM,foreM,ammoM,lensM,beadM,hotM].forEach(put); renderer.xr.setFoveation?.(near?0:SHARP.fov); }",
  "MONO.w=clamp(MONO.w+(near&&!both?dt*3.2:-dt*4),0,1); if(!MONO.set){ MONO.set=1; [...gunMesh,gripM,foreM,ammoM,lensM,beadM,hotM].forEach(o=>o.traverse(monoOn)); } const fk=near?1:0; if(AI.L!==fk){ AI.L=fk; renderer.xr.setFoveation?.(near?0:SHARP.fov); }"),
 ("const bothEyes=()=>{ AI.on=false; AI.w=0; AI.L=-1; [...gunMesh,gripM,foreM,ammoM,lensM,beadM,hotM].forEach(o=>o.traverse(q=>q.layers.set(0)));","const bothEyes=()=>{ AI.on=false; AI.w=0; AI.L=-1; MONO.w=0;"),
 ("function aimEye(dt,k){","""// A rifle at your cheek is so close that each eye gets a different picture of it, and two rifles is worse than none. So while you aim, the second eye is
// shown the rifle from where the first eye sits: both see one rifle, sights in line, and it eases over as you bring it up
const MONO={w:0,set:0,d:v3()}; function monoOn(o){ if(!o.isMesh||o.userData.mono) return; o.userData.mono=1; const keep=[0,0,0]; let moved=false; o.onBeforeRender=(r,s,cam)=>{ moved=false; if(!MONO.w||!inVR()) return; const xc=renderer.xr.getCamera().cameras; if(xc.length<2) return; const aim=xc[AI.side>0?1:0]; if(cam===aim||!xc.includes(cam)) return; const w=MONO.w*MONO.w*(3-2*MONO.w), e=o.matrixWorld.elements,a=cam.matrixWorld.elements,b=aim.matrixWorld.elements; moved=true; for(let k=0;k<3;k++){ keep[k]=e[12+k]; e[12+k]+=(a[12+k]-b[12+k])*w; } if(o===lensM){ o.material.uniforms.c.value.x+=e[12]-keep[0]; o.material.uniforms.c.value.y+=e[13]-keep[1]; o.material.uniforms.c.value.z+=e[14]-keep[2]; o.material.uniformsNeedUpdate=true; } }; o.onAfterRender=()=>{ if(!moved) return; const e=o.matrixWorld.elements; if(o===lensM){ o.material.uniforms.c.value.x-=e[12]-keep[0]; o.material.uniforms.c.value.y-=e[13]-keep[1]; o.material.uniforms.c.value.z-=e[14]-keep[2]; } for(let k=0;k<3;k++) e[12+k]=keep[k]; moved=false; }; }
function aimEye(dt,k){"""))

# ---- 24 Dec: weight, not hiss. One output that cannot clip, bullets baked from real shots, no warning sound before the crack
code=rep(code,("const REC={colt:2,","const REC={snap:6,slam:5,colt:2,"),
 ("out.release.value=.12; out.connect(ac.destination);","out.release.value=.12; const mas=ac.createWaveShaper(),mg_=ac.createGain(); { const q=new Float32Array(4097); for(let i=0;i<4097;i++){ const x=(i/2048-1)*4; q[i]=Math.abs(x)<.7?x:Math.sign(x)*(.7+.28*Math.tanh((Math.abs(x)-.7)/.28)); } mas.curve=q; mg_.gain.value=.25; mg_.connect(mas).connect(ac.destination); } out.connect(mg_);"),
 ("near.connect(c).connect(ac.destination);","near.connect(mg_);"),
 ("play(k.snd||k.id,{gain:TUNE.own,","play(k.snd||k.id,{gain:TUNE.own*.95,to:near,"))

code=rep(code,("fetch(`snd/${k}${i}.wav`).then(r=>{ if(!r.ok) throw 0; return r.arrayBuffer(); })","(async()=>{ for(let q=0;;q++){ const r=await fetch(`snd/${k}${i}.wav${q?'?try='+q:''}`).catch(()=>null); if(r?.ok) return r.arrayBuffer(); if(q>7) throw 0; await new Promise(z=>setTimeout(z,600+q*500)); } })()"))

# ---- 24 Dec: new gloves and sleeves
code=code.replace('guns.json?v=3','guns.json?v=4'); code=re.sub(r'(gun_hand(?:_[no])?\.webp)\?v=2',r'\1?v=3',code)
code=rep(code,("diffuseColor.a=vF;if(vF<.02)discard;","if(!gl_FrontFacing)diffuseColor.rgb*=.10;"),("handMat.alphaToCoverage=true;",""),
 ("h.setAttribute('aF',F); h.setIndex(I);","h.setAttribute('aF',F); h.setIndex(I); { const q=h.attributes.position,e=v3(),L=[]; for(let i=0;i<F.count;i++) if(F.getX(i)<.5) L.push(v3().fromBufferAttribute(q,i)); L.forEach(o=>e.addScaledVector(o,1/L.length)); h.userData.elb=e; h.userData.er=L.reduce((a,o)=>a+o.distanceTo(e)/L.length,0); }"),
 ("const draw=()=>{","const draw=()=>{ stepArms(); swapProps(); stepFirs(1/72); drawFirs(); kitSee();"),
 ("function showHands(grip,fore){","/*ARMS*/\nfunction showHands(grip,fore){"))
code=code.replace('/*ARMS*/',R('p_arms.js'),1)

code=code.replace('#cdd3da','#e8ebee')
code=rep(code,("`art/gun_car${n}.webp`","`art/gun_car${n}.webp?v=3`"),("carMat.needsUpdate=true; }","carMat.normalScale.set(1.2,1.2); grain(carMat,{detail:22,tone:.4,bump:.3}); carMat.needsUpdate=true; } setTimeout(()=>{ carLook(); dressCar(); },1500);   // ready before it is needed, or it drives on as a black shape\n"))
code=rep(code,('ref=2,roll=1,to}={}){','ref=2,roll=1,to,who,loud}={}){'),('s.buffer=pick(SND[name]);','s.buffer=pick(SND[name]); if(who) who.voice={b:s.buffer,t,r:rate,loud};'))
code=rep(code,("if(e.code==='KeyH') $('#aid').onclick();","if(e.code==='KeyH') aidOn=true;"),("addEventListener('keyup',e=>","addEventListener('keyup',e=>{ if(e.code==='KeyH') aidOn=false; }); addEventListener('keyup',e=>"))
code=rep(code,("handMat.onBeforeCompile=s=>{ s.vertexShader=","handMat.onBeforeCompile=s=>{ s.uniforms.uB=bloodU; s.vertexShader="),("s.fragmentShader='varying float vF;\\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\\nif(!gl_FrontFacing)diffuseColor.rgb*=.10;');","s.fragmentShader='varying float vF;uniform float uB;float bW;float bH(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*4373.5);}float bN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(bH(i),bH(i+vec2(1.,0.)),f.x),mix(bH(i+vec2(0.,1.)),bH(i+1.),f.x),f.y);}\\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\\nif(!gl_FrontFacing)diffuseColor.rgb*=.10;{float bn=bN(vMapUv*19.)*.6+bN(vMapUv*57.+7.)*.4,th=mix(1.02,.44,uB);bW=smoothstep(th,th+.10,bn)*step(vMapUv.y,.655);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.105,.012,.010),bW*.92);}').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\\nroughnessFactor=mix(roughnessFactor,.32,bW);');"))
code=rep(code,("roughness:1,metalness:1,envMapIntensity:1.35}); }","roughness:1,metalness:1,envMapIntensity:1.35}); frosted(gunMat[i],i); }"))

# ---- 24 Dec, evening: he played it. Steady pictures first, a rifle that stays in your hands, and no guessed arms
_a=code.index("const SHARP={"); _b=code.index("\n",code.index("SHARP.tick=dt=>"))
code=code[:_a]+"""const SHARP={q:1,fov:.6,v:1,w:0,px:0,n:0,off:0}; try{ SHARP.q=clamp(+localStorage.getItem('cross-sharp3')||1,.7,1); }catch{}
SHARP.go=s=>{ SHARP.v=1; SHARP.w=0; SHARP.n=0; SHARP.off=0; let n=1.2; try{ n=XRWebGLLayer.getNativeFramebufferScaleFactor(s)||n; }catch{} renderer.xr.setFramebufferScaleFactor(clamp(n,1,1.12)*SHARP.q); };
// the lens can be asked to show a smaller picture from one moment to the next. Where a headset will not do that, what was learnt is used next time you put it on
SHARP.view=frame=>{ const p=frame?.getViewerPose?.(renderer.xr.getReferenceSpace()), xc=renderer.xr.getCamera().cameras; if(!p||!xc.length) return; const w=xc[0].viewport.width; SHARP.w=Math.max(SHARP.w,w); SHARP.px=w; for(const v of p.views) v.requestViewportScale?.(SHARP.v); if(++SHARP.n%720===0&&SHARP.v<.9&&w>SHARP.w*.97){ SHARP.off=1; try{ localStorage.setItem('cross-sharp3',clamp(SHARP.q*SHARP.v,.7,1).toFixed(2)); }catch{} } else if(SHARP.n%9000===0&&SHARP.v===1&&SHARP.q<1) try{ localStorage.setItem('cross-sharp3',Math.min(1,SHARP.q+.06).toFixed(2)); }catch{} };"""+code[_b:]
code=rep(code,('if(inVR()) SHARP.tick(real);','if(inVR()) SHARP.view(frame);'),
 ("await renderer.xr.setSession(s); renderer.xr.setFoveation(SHARP.fov);","dull(); await renderer.xr.setSession(s); renderer.xr.setFoveation(SHARP.fov); s.updateTargetFrameRate?.(72)?.catch?.(()=>{});"),
 ("const fk=near?1:0; if(AI.L!==fk){ AI.L=fk; renderer.xr.setFoveation?.(near?0:SHARP.fov); }",""),
 ("G.hold?heldStep(dt):step(dt); }catch(e){","{ const c0=performance.now(); G.hold?heldStep(dt):step(dt); SM.cs+=performance.now()-c0; } }catch(e){"),
 ("sendLive(now); draw(); });","sendLive(now); { const c0=performance.now(); draw(); SM.cd+=performance.now()-c0; } });"))
# the rifle stays where your hands put it. Against the shoulder it steadies, and nothing moves it to your eye
code=rep(code,("d=butt.distanceTo(seat), ahead=dir.dot(look), on=SH.on?d<.32&&ahead>.35:d<.19&&ahead>.6;","d=butt.distanceTo(seat), ahead=dir.dot(look), on=SH.on?d<.40&&ahead>.35:d<.27&&ahead>.55;"),
 ("buzz(gun.hand,.45,40); if(!SH.told&&G.state==='play'){ SH.told=true; say('In your shoulder. Steer with the front hand',2.4); }","buzz(gun.hand,.3,30);"),
 ("SH.s.lerp(butt.lerp(seat,.7),1-Math.exp(-dt*9));","SH.s.lerp(butt,1-Math.exp(-dt*13));"),
 ("near=held_&&l<(sh?(AI.on?.14:.085):AI.on?.05:.028);","near=held_&&l<(AI.on?.055:.034);"),
 ("if(sh&&AI.w) gun.pos.addScaledVector(off,smooth(AI.w));",""),
 ("MONO.w=clamp(MONO.w+(near&&!both?dt*3.2:-dt*4),0,1);","MONO.w=clamp(MONO.w+(near&&!both?dt*2:-dt*3),0,1);"))
# hands and a short cuff. A headset knows where your hands are and nothing about your elbows
code=rep(code,("h.setAttribute('aF',F); h.setIndex(I);","h.setAttribute('aF',F); h.setIndex(I); { const a=h.index.array,o=[]; for(let q=0;q<a.length;q+=3){ const c=[0,1,2].map(k=>U.getY(a[q+k])); if(!c.every(v=>v>.66&&v<.895)) o.push(a[q],a[q+1],a[q+2]); } h.setIndex(o); capCuff(h); }"),
 ("stepArms(); swapProps();","swapProps();"))

# reach: the nearest thing within a comfortable stretch, not a pixel hunt
code=rep(code,("h.pos.distanceTo(LOOT[L].p)<.42","h.pos.distanceTo(LOOT[L].p)<.55"),("h.pos.distanceTo(gun.pos)<.16) gun.hand=i;","h.pos.distanceTo(gun.pos)<.20) gun.hand=i;"))

# ---- loading: replaced whole
def swapfn(code,start,end,new=''):
    a=code.index(start); b=code.index(end,a); return code[:a]+new+code[b:]
code=swapfn(code,"function insert(){ const i=gun.i","function reload(){",R('w_load.js'))
code=swapfn(code,"const ammo=canvasTex(192,144","// ---------- in flight ----------",'')
code=rep(code,("if(i!==gun.hand){ if(held.k===0","if(i!==gun.hand){ if(work.held||LD.on||work.racking) g='nade'; else if(held.k===0"),
 ("bead(); fistOf(0); fistOf(1); ammoM.visible=!ui&&(OPT.count||seized[gun.i]); ammoM.position.set(-.068,GEO[gun.i].eye+.004,-.16)","bead(); fistOf(0); fistOf(1); loadHand(); autoLoad(dt); ammoM.visible=!ui&&(OPT.pips!==false||!!seized[gun.i]); ammoM.position.set(-.074,GEO[gun.i].eye+.002,-.17)"),
 ("else if(OPT.count||seized[gun.i]) ammo.draw();","else if(ammoM.visible) ammo.draw();"),
 ("hud(); }\nconst cycle=","LD.on=false; hud(); }\nconst cycle="),
 ("play('click',{gain:.7}); play('click',{gain:.7,delay:k.rl*.5}); play('click',{gain:.9,delay:k.rl*.92,rate:.8}); hud(); }","play('magout',{gain:.9,to:near}); hud(); }"),
 ("Fresh ones are in your pouch, at the waist","Empty. Fresh ones are on your belt"),("Empty. A drops it, then take a fresh one from your pouch","Empty. Take a fresh one from your belt"),("Rack it: grip the handle, pull back","Now the bolt: grip the handle, pull it back"))

code=rep(code,("if(zookFlat()) return; m.visible=true; m.position.copy(gun.pos); m.quaternion.copy(gun.q);","if(zookFlat()) return; m.visible=true; m.position.copy(gun.pos); m.quaternion.copy(gun.q); autoLoad(dt);"),
 ("if(you.mode==='run') stepRun(dt); placeGuns();","stepBelt(); if(you.mode==='run') stepRun(dt); placeGuns();"),
 ("game.dull=dull;","game.dull=dull; game.LD=LD; game.beltM=beltM; game.ammoM=ammoM; game.freshMesh=freshMesh;"))

# the short cuff is closed off, so you never look down an empty sleeve
code=rep(code,("const HG={}, HP=","""function capCuff(h){ const ix=[...h.index.array],P=h.attributes.position,N=h.attributes.normal,U=h.attributes.uv,F=h.attributes.aF,key=i=>Math.round(P.getX(i)*2e4)+','+Math.round(P.getY(i)*2e4)+','+Math.round(P.getZ(i)*2e4), E_=new Map(); for(let q=0;q<ix.length;q+=3) for(let k=0;k<3;k++){ const a=ix[q+k],b=ix[q+(k+1)%3],ka=key(a),kb=key(b),r=kb+'|'+ka; if(E_.has(r)) E_.delete(r); else E_.set(ka+'|'+kb,[a,b]); }
  const L=[...E_.values()].filter(([a,b])=>[a,b].every(i=>U.getY(i)>.86&&U.getY(i)<.945)); if(L.length<6) return; const p=[...P.array.slice(0,P.count*3)],n=[],u=[],f=[]; for(let i=0;i<P.count;i++){ n.push(N.getX(i),N.getY(i),N.getZ(i)); u.push(U.getX(i),U.getY(i)); f.push(F.getX(i)); }
  const c=v3(),w=v3(); for(const [a] of L) c.add(A.fromBufferAttribute(P,a)); c.divideScalar(L.length); for(const [a,b] of L) w.add(A.fromBufferAttribute(P,b).sub(c).cross(B.fromBufferAttribute(P,a).sub(c))); w.normalize(); const add=(v,k)=>{ p.push(v.x,v.y,v.z); C.copy(v).sub(c).normalize().multiplyScalar(k?.8:0).add(w).normalize(); n.push(C.x,C.y,C.z); u.push(.5+(v.x-c.x)*3,.93+(v.y-c.y)*.3); f.push(1); return p.length/3-1; }, o=add(c.clone().addScaledVector(w,.014),0); for(const [a,b] of L){ const i=add(v3().fromBufferAttribute(P,a),1),j=add(v3().fromBufferAttribute(P,b),1); ix.push(j,i,o); }
  h.setAttribute('position',new T.Float32BufferAttribute(p,3)); h.setAttribute('normal',new T.Float32BufferAttribute(n,3)); h.setAttribute('uv',new T.Float32BufferAttribute(u,2)); h.setAttribute('aF',new T.Float32BufferAttribute(f,1)); h.setIndex(ix); }
const HG={}, HP="""))

code=rep(code,("if(k.id==='garand'&&gun.mag[1]===0){ playPing(mz);","if(k.id==='garand'&&gun.mag[1]===0){ playPing(mz); pingRush();"))

# a hint is for somebody who does not know yet: each one is shown twice in a lifetime, not once a day
code=rep(code,("const tell=(key,m,t=3)=>{ if((work.told[key]=(work.told[key]||0)+1)<=3) say(m,t); };","""const LRN=(()=>{ try{ return JSON.parse(localStorage.getItem('cross-learnt'))||{}; }catch{ return {}; } })(), learnt=(k,n=2)=>{ const c=(LRN[k]||0)+1; if(c>n) return false; LRN[k]=c; try{ localStorage.setItem('cross-learnt',JSON.stringify(LRN)); }catch{} return true; };
const tell=(key,m,t=3)=>{ if(learnt('w_'+key,4)) say(m,t); };"""),
 ("const off=Math.hypot(A.x,A.z)>.95||A.y<.3||A.y>2.3;","const off=A.y<.3||A.y>2.3; if(Math.hypot(A.x,A.z)>1.15&&!track.want){ if((track.far=(track.far||0)+dt)>.35){ track.far=0; G.blink=1; rig.position.x-=A.x; rig.position.z-=A.z; rig.updateMatrixWorld(true); } } else track.far=0;"))
