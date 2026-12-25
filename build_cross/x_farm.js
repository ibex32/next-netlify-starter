// ================= the farm =================
function farm(){ kit('hamlet',43,-108,-.18,{y:hgt(43,-108)-.2,see:260}); const on=([X,Z,,,a],u,v)=>[X+u*Math.cos(a)+v*Math.sin(a),Z-u*Math.sin(a)+v*Math.cos(a)], low=(F)=>{ let y=1e9; for(const u of [-1,0,1]) for(const v of [-1,1]){ const [x,z]=on(F,u*F[2],v*F[3]); y=Math.min(y,hgt(x,z)); } return y; };
  const W=(F,u,v,w,h,d,ra=0,o={})=>{ const [x,z]=on(F,u,v); return addWall(x,z,w,h,d,F[4]+ra,{kind:'stone',...o}); }, H=PI/2, put_=(n,F,u,v,a=0,o={})=>{ const [x,z]=on(F,u,v); return kit(n,x,z,F[4]+a,o); };
  { const F=FARM.barn, y=low(F)+.18; kit('barn',F[0],F[1],F[4],{y}); const e=.28; W(F,0,-4.3+e,5.6,3.2,e); W(F,-5.6+e,0,4.3,4.6,e,H); W(F,5.6-e,-2.6,1.7,2.5,e,H); W(F,5.6-e,1.7,2.6,1.1,e,H); W(F,-3.75,4.3-e,1.85,3.0,e); W(F,3.95,4.3-e,1.65,1.05,e); }
  { const F=FARM.house, y=low(F)+.12; kit('house',F[0],F[1],F[4],{y}); const e=.28; for(const [u,v,w,ra] of [[0,3.5-e,5.8,0],[0,-3.5+e,5.8,0],[-5.8+e,0,3.5,H],[5.8-e,0,3.5,H]]) W(F,u,v,w,4.4,e,ra); W(F,-7.05,-.7,1.25,1.9,1.8,0); }
  { const F=FARM.sty; let yl=1e9; for(const u of [-2.3,-1,0,1,2.3]) yl=Math.min(yl,hgt(...on(F,u,3.2)),hgt(...on(F,u,2))); globalThis.styY=[low(F),yl]; kit('pigsty',F[0],F[1],F[4],{y:Math.min(low(F)-.03,yl+.30)}); /* its footings go .6 down: keep them in the ground at the downhill corner */ W(F,0,0,2.2,1.75,1.25); W(F,0,2.2,2.2,.85,.2); }
  const Hs=FARM.house, Bn=FARM.barn;
  put_('waggon',Hs,-3.2,9.0,1.9); { const [x,z]=on(Hs,-3.2,9.0); addWall(x,z,1.9,1.3,.8,Hs[4]+1.9+H,{kind:'wood'}); }
  put_('heap',Hs,8.7,4.9,.5,{snow:.62}); { const [x,z]=on(Hs,8.7,4.9); addWall(x,z,1.5,.95,1.2,0,{kind:'earth'}); SITE.heap=[x,hgt(x,z)+1,z]; }
  put_('pump',Hs,4.4,6.3,.3); { const [x,z]=on(Hs,4.6,7.1); addWall(x,z,.85,.5,.36,Hs[4]+.3,{kind:'stone'}); }
  put_('privy',Hs,-9.9,-1.2,.5); put_('butt',Hs,5.2,4.5,0); put_('churn',Hs,-1.75,3.95,.4); put_('churn',Hs,-2.15,4.05,1.9); put_('churno',Hs,-2.6,4.75,.3,{rx:1.5,dy:.17}); put_('ladder',Hs,-4.9,4.62,PI,{rx:.24,dy:-.05});
  put_('case',Hs,1.9,8.1,2.9); put_('chair',Hs,2.6,7.0,.8); put_('pram',Hs,1.9,10.4,2.7); put_('plough',Hs,10.2,-1.2,2.2); put_('plough',Bn,-7.6,2.4,.7);
  kit('gate',9.6,-53.6,-1.35); kit('gateh',30.6,-52.2,.25); kit('kmstone',5.6,-49.9,-.65,{dy:-.02}); kit('butt',-6.4,-53.5,.4,{rz:1.5,dy:.22}); kit('waggon',-24.2,-55.5,.6,{rz:-.05}); addWall(-24.2,-55.5,1.9,1.3,.8,.6+H,{kind:'wood'}); }
