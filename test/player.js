// A simulated player. lag: seconds to read a change of line. quick: how soon he hits back once the fighter is off balance. attack: how often he starts one himself.
import { Duel } from '../src/engine.js'; import { Pose, v3 } from '../src/geom.js'; import { guard, ready } from '../src/lines.js'; import { OPPONENTS } from '../src/opponents.js';
const DT=1/72;const CUT=[[[.2,1.55,-.3],[.6,1,.5],[-.05,1.25,-.62],[-.35,-.15,-1]],[[-.2,1.55,-.3],[-.6,1,.5],[.05,1.25,-.62],[.35,-.15,-1]],[[.05,1.65,-.25],[0,1,.6],[0,1.35,-.65],[0,-.1,-1]],[[.32,1.2,-.25],[1,.1,.3],[-.05,1.15,-.62],[-.5,-.05,-1]]];
export function fight(w,{lag=.3,quick=.12,attack=0,to=5,secs=400}={}){const d=new Duel({mode:'duel',opp:w,roam:true,to}),h=v3(0,1.65,0),head=v3(),pose=ready(h),seen=[],A=new Pose(),W=new Pose(),Y=v3(0,1,0);let acc=0,cut=0,c,tries=0,hits=0,blk=0,was='',abort=0,idle=1,sl=0;
 for(let t=0;t<secs&&!d.done;t+=DT){const f=d.f,on=['tell','strike','feint'].includes(f.state);seen.push(on?f.line:-1);const g=seen[Math.max(0,seen.length-1-Math.round(lag/DT))];h.z=cut>0?Math.max(h.z-2.2*DT,-.65):Math.min(0,h.z+1.5*DT);
  if(cut<=0&&f.state==='open'&&f.strong&&f.t>quick&&was!=='o'){cut=.42;c=CUT[Math.random()*4|0];was='o';tries++}if(f.state!=='open')was='';
  if(cut<=0&&attack&&f.state==='ready'&&(idle-=DT*attack)<0){idle=.6+Math.random();cut=.42;c=CUT[Math.random()*4|0];tries++}
  if(cut>0){cut-=DT;const k=1-cut/.42;A.hilt.set(...c[k<.35?0:2]);A.hilt.z+=h.z;A.dir.set(...c[k<.35?1:3]).normalize();pose.mix(pose,A,k<.35?.4:.3)}else pose.mix(pose,g<0?ready(h):guard(g,h),.2);
  const y=d.frame.yaw,x=d.frame.x,z=d.frame.z;head.copy(h).applyAxisAngle(Y,y);W.hilt.copy(pose.hilt).applyAxisAngle(Y,y);W.dir.copy(pose.dir).applyAxisAngle(Y,y);
  if(f.state==='slip'&&sl===0){sl=1}for(const e of d.step(DT,{head,pose:W})){if(e.type==='score'){if(cut>0||was==='o')hits++;else acc++;}if(e.type==='blocked')blk++;if(e.type==='abort')abort++}}
 return{acc,win:d.score[0]>d.score[1]?1:0,t:d.t/Math.max(1,d.rounds.length),rw:d.score[0]/Math.max(1,d.score[0]+d.score[1]),tries,hits,blk,abort,hurt:d.score[1],n:d.lines.reduce((s,l)=>s+l.n,0)}}
