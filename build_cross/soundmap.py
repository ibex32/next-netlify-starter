"""Swaps the synthesised battlefield for art/foley.json (cx/foley.py) and points every sound in the game at the right recording. apply() runs last, over the finished page."""
import re
def apply(s):
    def r(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,('sound map',s.count(a),a[:110]); s=s.replace(a,b)
    # ---- the synthesiser goes, all but the ringing in your ears and the push of air from a very near miss
    a=s.index("  SND={\n    // the supersonic snap"); b=s.index("  const out=ac.createDynamicsCompressor()"); old=s[a:b]
    ring=re.search(r"    ring:\[mk\(.*\n",old).group(0); thup=re.search(r"    thup:\[mk\(.*\n",old).group(0)
    s=s[:a]+"  Object.assign(SND,{\n"+thup+ring.rstrip().rstrip(',')+"\n  });\n"+s[b:]
    a=s.index("  const shot=(dur,lo,body,tail,drive)"); b=s.index("  Object.assign(SND,{\n"); s=s[:a]+s[b:]
    r("// ================= sound: every sample is synthesised here =================","// ================= sound: recordings, cut and layered by cx/foley.py. Credits in credits.txt =================")
    # ---- load and decode while the menu is up, most needed first
    r("function buildAudio(){","""const b64_=q=>Uint8Array.from(atob(q),c=>c.charCodeAt(0)).buffer, getJ=async(u)=>{ for(let q=0;q<8;q++){ try{ const r=await fetch(u+(q?'&try='+q:'')); if(r.ok) return await r.json(); }catch{} await new Promise(z=>setTimeout(z,500+q*500)); } };
(async()=>{ const D=new (window.OfflineAudioContext||window.webkitOfflineAudioContext)(1,64,48000), j=await getJ('art/foley.json?v=1'); if(!j) return; const first=['click','rackf_1','rackb_1','magin_1','magout_1','stepo','step','crack','dirt','wood','sack','gear','ir']; for(const k of [...first,...Object.keys(j).filter(k=>!first.includes(k))]){ try{ SND[k]=await Promise.all(j[k].map(q=>D.decodeAudioData(b64_(q)))); }catch(e){ console.warn('sound',k,e); } j[k]=0; if(k==='ir') woodEcho(); } if(game) game.fol=1; const w=await getJ('art/bed.json?v=1'); if(w){ SND.bed=await Promise.all(w.bed.map(q=>D.decodeAudioData(b64_(q)))); windBed(); } })();
// the echo of a fir wood under snow, each ear its own
let wg_=null,duckG=null,bedG=null,bedOn=false; function woodEcho(){ if(!ac||!SND.ir||!wg_) return; try{ const k=SND.ir[0].sampleRate/ac.sampleRate, n=Math.min(...SND.ir.map(b=>b.length))/k|0, q=ac.createBuffer(2,n-1,ac.sampleRate); SND.ir.forEach((b,c)=>{ const d=b.getChannelData(0),o=q.getChannelData(c); for(let i=0;i<n-1;i++){ const u=i*k,j=u|0; o[i]=d[j]+(d[Math.min(j+1,d.length-1)]-d[j])*(u-j); } }); const c=ac.createConvolver(); c.buffer=q; c.connect(wg_); wet=c; }catch(e){ console.warn('echo',e); } }
// wind in the firs: two halves of one storm, one each side, that never line up. Quiet, and quieter still while a man is talking
function windBed(){ if(!ac||!SND.bed||!bedG||bedOn) return; bedOn=true; SND.bed.forEach((b,i)=>{ const q=ac.createBufferSource(), p=ac.createStereoPanner(); q.buffer=b; q.loop=true; p.pan.value=i?.65:-.65; q.connect(p).connect(bedG); q.start(0,rand(0,20)); }); }
function hush(sec){ if(!duckG) return; const t=ac.currentTime; for(const [g,lo] of [[duckG.gain,.74],[bedG.gain,.5]]){ g.cancelScheduledValues(t); g.setTargetAtTime(lo,t,.05); g.setTargetAtTime(1,t+sec,.35); } }
// an engine is one loop that moves, not a string of puffs. It dies away by itself when nobody keeps it running
let MOT=null; function motor(p,rate,g){ if(!ac||!SND.motor) return; const t=ac.currentTime,d=p.distanceTo(head); if(!MOT){ const q=ac.createBufferSource(),v=ac.createGain(),f=ac.createBiquadFilter(),n=ac.createPanner(); q.buffer=SND.motor[0]; q.loop=true; v.gain.value=0; f.type='lowpass'; n.panningModel='HRTF'; n.refDistance=9; n.rolloffFactor=1; const w=ac.createGain(); w.gain.value=.25; q.connect(v).connect(f).connect(n).connect(bus); n.connect(w).connect(wet); n.positionX.value=p.x; n.positionY.value=p.y; n.positionZ.value=p.z; q.playbackRate.value=rate; q.start(); MOT={q,v,f,n}; }
  const G_=MOT.v.gain; G_.cancelScheduledValues(t); G_.setTargetAtTime(g,t,.18); G_.setTargetAtTime(0,t+.75,.3); MOT.q.playbackRate.setTargetAtTime(rate,t,.35); MOT.f.frequency.setTargetAtTime(airCut(d),t,.2); for(const [a,v] of [[MOT.n.positionX,p.x],[MOT.n.positionY,p.y],[MOT.n.positionZ,p.z]]) a.setTargetAtTime(v,t,.16); }
const airCut=d=>clamp(17000*Math.exp(-Math.max(0,d-10)/62),900,17000);
// the rest of the war, over the horizon: guns, and now and then a long machine gun. Nothing you need to act on
let warT=0; function farWar(){ if(!ac||!SND.boomF||G.state!=='play'||ac.currentTime<warT) return; const t0=!warT; warT=ac.currentTime+rand(5,17); if(t0) return; const a=rand(-2.4,2.4), at=k=>v3(head.x+Math.sin(a+k)*70,head.y+4,head.z-Math.cos(a+k)*70); if(Math.random()<.72){ const n=Math.random()<.45?1:2+(Math.random()*4|0); let d=0; for(let i=0;i<n;i++){ play('boomF',{pos:at(rand(-.12,.12)),gain:rand(.16,.42),rate:rand(.8,1.05),ref:70,delay:d,lp:rand(260,620),hrtf:false,send:.3}); d+=rand(.25,1.5); } } else { const n=4+(Math.random()*9|0), p=at(0), f=rand(420,900), g=rand(.05,.12); for(let i=0;i<n;i++) play('far',{pos:p,gain:g,rate:.9,ref:70,delay:i*.075,lp:f,hrtf:false,send:.5}); } }
const lastS={}, pickS=n=>{ const L=SND[n]; if(L.length<2) return L[0]; let i; do i=Math.random()*L.length|0; while(i===lastS[n]); lastS[n]=i; return L[i]; };   // never the same one twice running
const HAND={magout:1,magin:1,rackb:1,rackf:1}, REACH={boom:['boomN','boomM','boomF'],frag:['fragN','fragM','boomF']}, BAKED=/^(boom[NMF]|frag|far|zook|pea|whistle|snap|slam|crack|whizz|plane|de_|v_|c_|w_|line)/, MINOR=/^(step|gear|twig|rain|drag|stock|rest|clank)/, WILD=/^(step|gear|twig|dirt|wood|sack|drag|drop|stock|rest|click|clank|tang|hurt|thwack|swish|breath|shiv|mag|rack|crate)/;
function buildAudio(){""")
    # ---- one door for every sound
    r("function play(name,{pos,gain=1,rate=1,delay=0,hrtf=true,send=0,path,ref=2,roll=1,to,who,loud}={}){\n  if(!ac||!SND[name]||voices>46) return; const t=ac.currentTime+Math.max(0,delay),","""function play(name,{pos,gain=1,rate=1,delay=0,hrtf=true,send=0,path,ref=2,roll=1,to,who,loud,lp,loop,dop}={}){
  if(!ac) return; const at_=pos||path&&path[0], d_=at_?at_.distanceTo(head):0;
  if(REACH[name]){ name=REACH[name][d_<24?0:d_<85?1:2]; send*=.35; delay=Math.max(delay,d_/343); if(name==='boomF') gain*=1.8; }      // near, across the field, or over the hill: each its own recording
  else if(HAND[name]) name+='_'+(!pos||pos.distanceTo(gun.pos)<.9?gun.i:1);                                      // every gun has its own metal
  if(!SND[name]||voices>46||voices>30&&MINOR.test(name)) return; if(WILD.test(name)){ rate*=rand(.95,1.05); gain*=rand(.86,1.1); }
  if(at_&&!lp&&d_>12&&to!==near&&!BAKED.test(name)) lp=airCut(d_); if(at_&&!send&&d_>5&&to!==near) send=Math.min(.32,.08+d_*.006); const talk=who&&/^(v_|c_|w_|line)/.test(name);
  const t=ac.currentTime+Math.max(0,delay),""")
    r("s.buffer=pick(SND[name]);","s.buffer=pickS(name); if(talk) setTimeout(()=>hush(s.buffer.duration/rate),Math.max(0,delay)*1000);")
    r("g.gain.value=gain; let end=s.connect(g);","g.gain.value=gain; let end=s.connect(g); let f_=null; if(lp){ f_=ac.createBiquadFilter(); f_.type='lowpass'; f_.frequency.value=lp; f_.Q.value=.4; end=g.connect(f_); }")
    r("p.positionZ.linearRampToValueAtTime(b.z,e); } end=g.connect(p); }","p.positionZ.linearRampToValueAtTime(b.z,e); if(dop){ const v=b.distanceTo(a)/path[2],N=40,R=new Float32Array(N),q=a.clone(); for(let i=0;i<N;i++){ const r0=q.lerpVectors(a,b,i/N).distanceTo(head),r1=q.lerpVectors(a,b,(i+.2)/N).distanceTo(head); R[i]=rate*343/(343+(r1-r0)/(.2*path[2]/N)); } s.playbackRate.setValueCurveAtTime(R,t,path[2]); } } end=end.connect(p); }")
    r("s.onended=()=>{ voices--; g.disconnect(); end.disconnect(); }; s.start(t);","s.onended=()=>{ voices--; g.disconnect(); f_?.disconnect(); end.disconnect(); }; s.start(t); if(loop){ s.loop=true; s.stop(t+loop); }")
    # ---- the mixing desk
    r("bus.connect(tun).connect(muf).connect(out);","duckG=ac.createGain(); bedG=ac.createGain(); bus.connect(duckG).connect(tun).connect(muf).connect(out);")
    r("const wg=ac.createGain(); wg.gain.value=.5; wet.connect(wg).connect(muf);","const wg=wg_=ac.createGain(); wg.gain.value=.5; wet.connect(wg).connect(muf); woodEcho();")
    r("const am=ac.createBufferSource(); am.buffer=SND.amb[0]; am.loop=true; const ag=ac.createGain(); ag.gain.value=.17; amb=ag.gain; am.connect(ag).connect(bus); am.start();","const ag=ac.createGain(); ag.gain.value=.09; amb=ag.gain; bedG.connect(ag).connect(tun); windBed();")
    r("amb.setTargetAtTime(NOW.name==='snow'?.34:.17,ac.currentTime,1)","{ if((G.gust=(G.gust||0)-.2)<0){ G.gust=rand(3,9); G.gustK=rand(.65,1.45); } amb.setTargetAtTime((NOW.name==='snow'?.16:.09)*(G.gustK||1)*(you.mode==='hole'&&covered()?.72:1),ac.currentTime,1.6); farWar(); }")
    r('game.draw=draw;','game.draw=draw; game.motor=motor;')
    # ---- who makes which noise
    P=lambda a,b,n=1:r(a,b,n)
    P("play('tang',{gain:.8,rate:1.25,to:near})","play('helm',{gain:.7,rate:1.12,to:near})"); P("play('tang',{gain:1.1,to:near})","play('helm',{gain:1.05,to:near})")
    P("play('dirt',{pos:p,gain:.8,rate:1.5,ref:6})","play('hurt',{pos:p,gain:1.1,rate:1.15,ref:6})")
    P("play('frag',{pos:p.clone(),gain:1.9*big,ref:5,rate:rand(.92,1.08)/Math.sqrt(big),send:.5,delay:d/343});","{ const top_=p.y>hgt(p.x,p.z)+2.5&&d<60; play(big>1.2?top_?'boomT':'boom':'frag',{pos:p.clone(),gain:big>1.2?2.5:1.9*big,ref:big>1.2?8:5,rate:rand(.94,1.06),to:d<18?near:bus,send:big>1.2&&!top_?.5:.12,delay:d/343}); if(d<26) play('rain',{pos:p.clone().lerp(head,.35).setY(head.y+1.2),gain:1.25*clamp(1.25-d/26,.2,1),ref:3,delay:.42+d/343}); }")
    P(" play('boom',{pos:s.p,gain:1.5,ref:9,send:.6});",""); P(" if(e[4]>1.2) play('boom',{pos:dirOf(e,1),gain:1.4,ref:9,send:.5});","")
    P("play('boom',{pos:q,gain:1.6,ref:9,send:.5})","play('boomS',{pos:q,gain:1.7,ref:9,send:.2})"); P("play('boom',{pos:p,gain:1.5,ref:9,send:.5})","play('boomS',{pos:p,gain:1.6,ref:9,send:.2})")
    P("play('whistle',{pos:v3(x,y+14,z),gain:1.1,rate:rand(.9,1.2),ref:6})","play('whistle',{pos:v3(x,y+14,z),gain:1.5,rate:1.6/Math.max(.8,t+.03),ref:8,send:.2})")
    P("play('wood',{pos:p,gain:2.2,rate:.45,ref:5,send:.4})","play('treeland',{pos:p,gain:1.1,ref:7,delay:.55,send:.1})")
    P("play('whizz',{pos:p,gain:.5,rate:.5,ref:2})","play('swish',{pos:p,gain:1,rate:.8,ref:2})")
    P("play('dirt',{gain:.35,rate:1.7,to:near})","play('gear',{gain:.8,to:near})")
    P("play('dirt',{pos:v3(f.x,f.y0||hgt(f.x,f.z),f.z),gain:.5,rate:rand(.75,1.05),ref:2.2})","{ const q=v3(f.x,f.y0||hgt(f.x,f.z),f.z); play('step',{pos:q,gain:1,ref:2.4}); if(Math.random()<.2) play('gear',{pos:q,gain:.9,ref:1.6}); }")
    P("play('whizz',{pos:v3(f.x,f.y0+1.3,f.z),gain:.4,rate:.45,ref:1,to:near})","play('swish',{pos:v3(f.x,f.y0+1.3,f.z),gain:1,rate:.85,ref:1,to:near})")
    P("play('dirt',{pos:n.p.clone(),gain:Math.min(1,hard*.16),rate:1.35,ref:1.2})","{ play('step',{pos:n.p.clone(),gain:Math.min(1,hard*.2),rate:1.3,ref:1.2}); play('clank',{pos:n.p.clone(),gain:Math.min(.7,hard*.12),rate:.75,ref:1.2}); }")
    P("play('whizz',{pos:n.p.clone(),gain:.4,rate:.5,ref:1.5})","play('swish',{pos:n.p.clone(),gain:.9,ref:1.5})"); P("play('whizz',{pos:held.p.clone(),gain:.35,rate:.5,ref:1})","play('swish',{pos:held.p.clone(),gain:.8,ref:1})"); P("play('whizz',{gain:.3,rate:.5})","play('swish',{gain:.7})")
    P("play('hurt',{pos:v3(m.x,m.y0+1.3,m.z),gain:.7,ref:1.5})","{ play('hurt',{pos:v3(m.x,m.y0+1.3,m.z),gain:1,ref:2}); play('pain',{pos:v3(m.x,m.y0+1.5,m.z),gain:.9,ref:2.5,delay:.09}); }")
    P("play('dirt',{pos:head.clone(),gain:.5,rate:2,ref:1,to:near})","play('gear',{pos:head.clone(),gain:.9,ref:1,to:near})"); P("play('dirt',{pos:head.clone(),gain:.8,rate:1.7,ref:1,to:near})","play('gear',{pos:head.clone(),gain:1.3,ref:1,to:near})")
    P("play('dirt',{pos:v3(hx,m.y0,hz),gain:.7,rate:rand(.45,.6),ref:1.2,to:near})","play('drag',{pos:v3(hx,m.y0,hz),gain:1.1,ref:1.2,to:near})"); P("play('dirt',{pos:v3(h.x,h.y,h.z),gain:1,rate:.5,ref:1,to:near})","play('drop',{pos:v3(h.x,h.y,h.z),gain:1.1,rate:.94,ref:1.2,to:near})")
    P("play('wood',{pos:v3(t.x,t.y+yb,t.z),gain:2.6,rate:.42,ref:7,send:.45}); play('wood',{pos:v3(t.x,t.y+yb,t.z),gain:1.8,rate:.8,ref:6,send:.3,delay:.35});","play('treego',{pos:v3(t.x,t.y+yb,t.z),gain:1.7,rate:rand(.92,1.05),ref:9,send:.12});")
    P("play('boom',{pos:v3(mx,hgt(mx,mz)+1,mz),gain:.9,rate:.62,ref:7,send:.4}); play('dirt',{pos:v3(mx,hgt(mx,mz),mz),gain:2.4,rate:.42,ref:6,send:.3});","play('treeland',{pos:v3(mx,hgt(mx,mz)+1,mz),gain:.95,rate:rand(.92,1.04),ref:9,send:.12}); play('rain',{pos:v3(mx,hgt(mx,mz)+1,mz),gain:.9,ref:5,delay:.35});")
    P("play('dirt',{pos:v3(w.x,w.y+.5,w.z),gain:2,rate:.5,ref:6,send:.3})","play('wall',{pos:v3(w.x,w.y+.5,w.z),gain:1.7,ref:7,send:.1})")
    P("play('breath',{gain:.16+.14*SHV.k,rate:rand(1.5,1.8),delay:q*.13,to:near})","play('shiv',{gain:.3+.26*SHV.k,rate:rand(.95,1.15),delay:q*.15,to:near})")
    P("play('boom',{pos:m,gain:1.0,rate:1.7,ref:2.5,send:.5})","play('zook',{pos:m,gain:1.1,ref:2.8,send:.1})"); P("play('whizz',{pos:m,gain:1.1,rate:.55,ref:3})","play('swish',{pos:m,gain:1.6,rate:.7,ref:3,delay:.05})")
    P("play('wood',{pos:o.pos.clone(),gain:.5,ref:1})","play('crate',{pos:o.pos.clone(),gain:.7,ref:1})")
    s,n=re.subn(r"play\('dirt',\{pos:v3\(f\.x,f\.y0,f\.z\),gain:\.(75|8),rate:rand\(\.55,\.75\),ref:3(\.5)?,send:\.1\}\)","play('step',{pos:v3(f.x,f.y0,f.z),gain:1.05,rate:.94,ref:3.2,send:.1})",s); assert n==2,('walkers',n)
    P("play('wood',{pos:v3(f.x,f.y0,f.z),gain:.5,rate:rand(1.4,1.9),ref:3})","play('twig',{pos:v3(f.x,f.y0,f.z),gain:.9,ref:3})")
    P("play('dirt',{pos:v3(m.x,m.y0,m.z),gain:.9,rate:.7,ref:1})","play('gear',{pos:v3(m.x,m.y0+.8,m.z),gain:1.3,ref:1.2})")
    P("play('hurt',{pos:v3(f.x,f.y0+1.3,f.z),gain:1,ref:4})","{ play('hurt',{pos:v3(f.x,f.y0+1.3,f.z),gain:1,ref:4}); play('pain',{pos:v3(f.x,f.y0+1.5,f.z),gain:1.1,ref:4,delay:.08}); }")
    P("play('wood',{pos:head.clone(),gain:1.1,rate:.7,ref:1,to:near}); play('rackb',{pos:head.clone(),gain:.5,rate:.7,ref:1,to:near});","play('crate',{pos:head.clone(),gain:1.2,ref:1,to:near}); play('gear',{pos:head.clone(),gain:.9,ref:1,to:near});")
    s,n=re.subn(r"play\('dirt',\{pos:v3\(r\.x,base\.position\.y,r\.z\),gain:\.55,rate:rand\(\.6,\.8\),ref:1,to:near\}\)","{ play('stepo',{pos:v3(r.x,base.position.y+.2,r.z),gain:.75,ref:1.2,to:near}); if(Math.random()<.3) play('gear',{pos:head.clone().setY(head.y-.5),gain:.7,ref:1,to:near}); }",s); assert n==1,('own steps',n)
    P("play('dirt',{pos:v3(h.x,h.y,h.z),gain:.8,rate:.6,ref:1,to:near})","play('drop',{pos:v3(h.x,h.y+.3,h.z),gain:.85,ref:1.2,to:near})")
    P("play('dirt',{pos:butt,gain:.45,rate:.7,ref:1,to:near})","play('stock',{pos:butt,gain:1,ref:1,to:near})"); P("play('dirt',{pos:gun.pos.clone(),gain:.5,rate:1.5,ref:1,to:near})","play('rest',{pos:gun.pos.clone(),gain:1,ref:1,to:near})")
    P("play('rackb',{pos:storeP.clone(),gain:.8,rate:.7,ref:1,to:near})","play('crate',{pos:storeP.clone(),gain:1.1,ref:1,to:near})"); P("play(k%2?'click':'magout',{pos:storeP.clone()","play(k%2?'click':'gear',{pos:storeP.clone()")
    P("play('rackb',{pos:b.p.clone(),gain:.7,rate:.8,ref:1,to:near})","play('crate',{pos:b.p.clone(),gain:1.1,ref:1,to:near})"); P("play('rackb',{pos:zkM.position.clone(),gain:.7,ref:1,to:near})","play('crate',{pos:zkM.position.clone(),gain:.8,rate:1.15,ref:1,to:near})"); P("play('magin',{pos:zkTail(),gain:1.3,rate:.8,ref:1,to:near})","play('magin_4',{pos:zkTail(),gain:1.3,rate:.9,ref:1,to:near})")
    P("turnBy(Math.sign(x)*OPT.turn*PI/180); play('click',{gain:.25,to:near});","turnBy(Math.sign(x)*OPT.turn*PI/180); play('gear',{gain:.45,to:near});")
    P("play('heart',{gain:.45+.6*h,to:near})","play('heart',{gain:.5+.6*h,to:near})")
    # engines
    P("play('engine',{pos:v3(CAR.x,carG.position.y+1,CAR.z),gain:1.9,rate:.8+Math.abs(CAR.v)*.08,ref:9})","motor(v3(CAR.x,carG.position.y+1,CAR.z),.82+Math.abs(CAR.v)*.07,.9)"); P("play('engine',{pos:v3(CAR.x,carG.position.y+1,CAR.z),gain:1.6,ref:9})","motor(v3(CAR.x,carG.position.y+1,CAR.z),1,.8)")
    s,n=re.subn(r"for\(let i=0;i<Math\.ceil\(T0/\.42\);i\+\+\) play\('engine',\{path:.*?ref:16\}\)","play('plane',{path:[a.clone(),b.clone(),T0],gain:1.5,ref:18,loop:T0,dop:1,send:.3})",s); assert n==1,('plane',n)
    # men who made no noise until now: a body going down, and your own men running
    P("function startFall(","function startFall(f,...a){ if(ac&&G.state==='play') play('sack',{pos:v3(f.x,(f.y0??hgt(f.x,f.z))+.2,f.z),gain:1.5,ref:3,delay:rand(.5,.72)}); return startFall_(f,...a); }\nfunction startFall_(")
    P("m.low=0; walk(m,tx,tz,s); const inside=","m.low=0; walk(m,tx,tz,s); if((m.fst=(m.fst??0)-s)<0){ m.fst=1.35; const q=v3(m.x,m.y0,m.z); play('step',{pos:q,gain:1,ref:2.2}); if(Math.random()<.3) play('gear',{pos:q.setY(m.y0+1),gain:1,ref:1.6}); } const inside=")
    left=sorted(set(re.findall(r"play\('([a-zA-Z0-9_]+)'",s))); return s,left
