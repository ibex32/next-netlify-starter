// ================= what the war left here before you came =================
const warR=seeded(1944), GRV=[];
function war(){ const r=(a=1,b)=>b===undefined?warR()*a:a+warR()*(b-a), H=PI/2;
  // a Sherman that got as far as the ditch, and a jeep that found a mine
  { const x=-28,z=-43.6,a=-H-.16; kit('sherman',x,z,a,{rz:.015,rx:-.02,dy:-.10}); addWall(x,z,1.3,2.5,2.7,a,{kind:'metal'}); stain(x,z,a,1.2,2.6,.6,1.1); }
  { const x=-6.8,z=-37.6,a=2.3; kit('jeep',x,z,a,{rz:.03,rx:.02,dy:-.11}); addWall(x,z,.75,1.0,1.55,a,{kind:'metal'}); stain(x,z,a,.6,1.4,.55,.9); }
  // the drop that missed: canopies in the trees, canisters where they fell
  const tree=(x,z)=>TREES.reduce((b,t)=>tall(t.k)&&!t.low&&Math.hypot(t.x-x,t.z-z)<Math.hypot(b.x-x,b.z-z)?t:b,{x:999,z:999});
  for(const [x,z,tn,h] of [[-28,-16,null,10.4],[27,12,[.36,.46,.80],12.6],[-38,-30,[1,.30,.20],10.5]]){ const t=tree(x,z); if(t.x>900) continue; kit('chuteh',t.x,t.z,r(6.28),{y:t.y+h,tint:tn,k:r(.9,1.1)}).tree=t; const a=r(6.28); kit('canister',t.x+Math.cos(a)*1.6,t.z+Math.sin(a)*1.6,r(6.28),{dy:-.05,rx:r(-.1,.2)}); }
  // laid where nothing is growing up through it
  const open_=(x,z,yaw)=>{ const c=Math.cos(yaw),s=Math.sin(yaw); for(let i=0;i<60;i++){ const a=i*2.4,q=.35*Math.sqrt(i)*1.4,X=x+Math.sin(a)*q,Z=z+Math.cos(a)*q; if(!TREES.some(t=>{ const dx=t.x-X,dz=t.z-Z; return Math.abs(dx*c-dz*s)<4.6&&Math.abs(dx*s+dz*c)<2.6; })) return [X,Z]; } return [x,z]; }, cl=(x,z,yaw,o)=>kit('chutel',...open_(x,z,yaw),yaw,o);
  cl(15,-25,.5,{tint:[1,.32,.22],dy:.02}); kit('canister',18.4,-24,1.1,{dy:-.04}); kit('crateo',19.6,-22.6,.4,{rz:.3,dy:.02}); cl(-41.6,-23.6,2.2,{tint:[1,.82,.30]}); kit('canister',-38.6,-22.2,.3);
  // signs, by everyone who has held the place
  kit('enamela',17.4,-35.2,.12,{rz:-.04}); kit('enamelb',-3.9,-51.6,.15,{rz:.05}); kit('boardm',-4.6,-46.8,.5,{rx:-.06}); kit('boarda',30.5,-37.6,-.35,{rz:.07}); kit('boardc',2.4,11.4,PI+.3,{rz:-.04});
  // wire, where nobody is meant to come through
  for(const [x,z,a] of [[13,-20.8,-.32],[16.1,-19.6,-.5],[-16.5,-20.2,.42],[-19.3,-18.5,.66],[25.4,-13.4,-1.0]]) kit('wire',x,z,a,{see:0,rz:Math.atan2(hgt(x+1.4*Math.cos(a),z-1.4*Math.sin(a))-hgt(x-1.4*Math.cos(a),z+1.4*Math.sin(a)),2.8)});
  // what men drop when they run, or no longer need. Nobody lies here, only what he carried
  const drop=(n,x,z,o={})=>{ if(bil(RD_,x,z)>.3||HOLES.some(h=>Math.hypot(h.x-x,h.z-z)<2.6)||inFarm(x,z,.3)) return; kit(n,x,z,r(6.28),{see:32,...o}); };
  for(let i=0;i<15;i++){ const L=[[0,-34],[-12,-36],[6,-27],[33,-24],[-33,-18],[-8,-26],[12,-32],[4,31]][i%8], x=L[0]+r(-5,5), z=L[1]+r(-5,5); drop(i%3?'steelhelm':'kar',x,z,i%3?{rz:r(-.9,.9),rx:r(-.6,2.6),dy:.05}:{rz:H*.9,dy:.03,snow:.6}); if(i%4===0) drop('steelhelm',x+r(.5,1),z+r(-.6,.6),{rx:r(-.4,.4),dy:-.02}); }
  for(const [x,z] of [[-13.5,-11],[13.4,-9.8],[18.8,2.2],[-20,-1.5]]){ drop('garand',x,z,{rz:H*.92,dy:.03,snow:.6}); drop('helmet',x+r(-.9,.9),z+r(.5,1),{rx:r(-.5,2.8),dy:.04}); if(r()<.6) drop('pack',x-.8,z+r(-.6,.6),{rx:-1.2,dy:.06}); }
  kit('wicker',-10.5,-28.4,.8,{rz:.05}); kit('wicker',35,-22,2.1); kit('marker',23.6,-9.6,2.4,{rz:.06}); kit('marker',-24.4,-11.4,.7,{rx:.08}); kit('graveb',7.6,24.2,.25); kit('grave',9.2,24.6,.12); }
// ---------- every hole belongs to somebody ----------
// [piece, bearing off the way it looks, how far past the edge (minus is inside), turn, more]
const LIVED=[
 [['stove',2.72,-.20,1],['letters',-1.25,-.13,.4],['ration',2.35,-.16,0],['crateo',2.6,.62,.5],['pack',2.98,.5,2.4,{rx:-.3}],['bags',-2.3,.62,.6]],
 [['tino',1.75,-.17,.3],['tin',2.0,-.15,.5],['cards',-2.75,-.24,.2],['bags',2.2,.5,-.8],['tin',1.6,.44,1.9,{rz:1.5,dy:.04}],['crate',-1.95,.66,.2],['cover',3.14,1.35,0]],
 [['tele',-1.7,-.16,1],['letters',2.7,-.22,2],['tubes',2.5,.62,.9],['pack',-2.6,.48,.4,{rx:-.25}],['kbox',1.5,-.14,.7],['kbox',1.62,-.12,1.4,{dy:.046}]],
 [['stove',-2.8,-.19,.2],['basin',2.5,.42,0],['boots',-2.45,.44,2.2],['shelter',3.14,1.45,0],['ration',-2.4,-.15,1],['ration',-2.25,-.17,2,{rz:1.5,dy:.04}]],
 [['cards',2.7,-.22,1.2],['coverb',3.14,1.1,0],['jerry',2.35,.55,.7],['kbox',-1.6,-.13,.2],['basin',-2.5,.4,0],['bags',-2.2,.62,.9]],
 [['crate',2.6,.6,.2],['crate',2.62,.6,.5,{dy:.21}],['crateo',3.3,.7,1.1],['tubes',-2.6,.62,.4],['jerry',-2.25,.5,1.3],['jerry',-1.8,.78,.9,{rz:1.35,dy:.09}],['letters',2.5,-.2,.8],['boots',1.6,.35,.6]],
 [['tele',.9,-.18,2.2],['reel',2.45,.75,.6],['stretcher',-2.2,1.25,.7],['plasma',-1.62,.62,.3],['pack',2.0,.6,1.9,{rx:-.3}],['crate',-2.85,.7,.3]],
 [['tino',-1.7,-.16,.8],['stove',2.7,-.2,.5],['coverb',-2.2,1.15,.9],['tin',2.35,.42,1.2],['helmet',-1.8,.36,.3,{rx:.1}],['kbox',-2.2,-.18,1.9]],
 [['shelter',3.0,1.4,.1],['boots',2.45,.40,1.2],['basin',2.75,.55,0],['cards',-2.7,-.22,.4],['tubes',-2.5,.66,2.0],['letters',1.7,-.14,1.1]]];
function liveIn(){ HOLES.forEach((h,i)=>{ const L=LIVED[i]; if(!L) return; for(const [n,a,o,yaw,x={}] of L){ const s=Math.sin(h.face+a),c=-Math.cos(h.face+a),R=hR(h,s,c,1)+o,X=h.x+s*R,Z=h.z+c*R, ins=o<0; if(h.cp&&!ins&&Math.abs(Z-h.z)<1.4&&X<h.x&&X>h.x-1.9) continue; const big=n==='cover'||n==='coverb'||n==='shelter'; kit(n,X,Z,-(h.face)+(big?0:-a+yaw)+(n==='shelter'?PI:0),{y:ins?h.y+(n==='letters'||n==='cards'?.05:.024):undefined,snow:ins?0:.75,hole:i,see:ins?8:n.length>5||big||n==='crate'?32:18,...x}); } }); }
// the men who did not see the morning
function graves(){ let ch=0; for(const q of KIT) if(q.grave){ q.gone=1; ch=1; } (G.dawn||[]).forEach((n,i)=>{ kit(i%2?'graveb':'grave',5.4-i*1.75,24.4+.3*Math.sin(i*2.3),.18*Math.sin(i*1.7)+.1).grave=n; ch=1; }); if(ch&&KITJ) layKit(); }
const kitFall=()=>{ let c=0; for(const q of KIT) if(q.tree&&!q.gone&&(q.tree.gone||q.tree.k===6)){ q.gone=1; kit('chutel',q.x+2,q.z+1,q.yaw,{tint:q.o.tint}); c=1; } if(c) layKit(); };
