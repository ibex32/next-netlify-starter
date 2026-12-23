// ================= the holes themselves =================
const dw=()=>pick(['~#6e6357','~#5d544a','~#7b7064']); const holeG=new T.Group(); scene.add(holeG); const holeMat=new T.MeshStandardMaterial({vertexColors:true,map:MAT.earth.map,normalMap:MAT.earth.normalMap,normalScale:nv(2.2),roughness:.97,metalness:0,envMapIntensity:.4,side:T.DoubleSide});
function digHoles(){ holeG.clear(); for(const h of HOLES){ const n=30,rings=6,P=[],K=[],U=[],I=[],r2=seeded(h.i*77+5); const top=a=>{ const x=h.x+Math.sin(a)*(h.r+.05),z=h.z-Math.cos(a)*(h.r+.05); return hgt(x,z)+.012; };
    for(let j=0;j<=rings;j++) for(let i=0;i<=n;i++){ const a=i%n/n*PI*2, t=j/rings, T0=top(a), y=lerp(h.y,T0,t), bump=j===0||j===rings?0:(vn(i%n*.9+h.i*9,j*1.3)*.055), r=(h.r-.05)*(1-.09*(1-t))+bump+(j===rings?.10:0); P.push(h.x+Math.sin(a)*r,y,h.z-Math.cos(a)*r); const d=lerp(.34,.86,t**1.3)*(.86+.28*r2()); K.push(d*.56,d*.64,d*.78); U.push(i/n*PI*2*h.r*.95,t*1.2); }
    for(let j=0;j<rings;j++) for(let i=0;i<n;i++){ const a=j*(n+1)+i; I.push(a,a+1,a+n+1,a+1,a+n+2,a+n+1); }
    const c0=P.length/3; P.push(h.x,h.y+.015,h.z); K.push(.25,.25,.25); U.push(0,0); for(let i=0;i<=n;i++){ const a=i/n*PI*2; P.push(h.x+Math.sin(a)*h.r,h.y+.015+.03*vn(i%n,h.i*3),h.z-Math.cos(a)*h.r); K.push(.18,.18,.18); U.push(Math.sin(a)*h.r,Math.cos(a)*h.r); if(i<n) I.push(c0,c0+1+i,c0+2+i); }
    const g=new T.BufferGeometry(); g.setAttribute('position',new T.Float32BufferAttribute(P,3)); g.setAttribute('color',new T.Float32BufferAttribute(K,3)); g.setAttribute('uv',new T.Float32BufferAttribute(U,2)); g.setIndex(I); g.computeVertexNormals(); { const N=g.attributes.normal; for(let i=0;i<c0;i++){ const x=h.x-P[i*3],z=h.z-P[i*3+2],l=Math.hypot(x,z)||1; if(N.getX(i)*x+N.getZ(i)*z<0) N.setXYZ(i,-N.getX(i),-N.getY(i),-N.getZ(i)); } } const m=new T.Mesh(g,holeMat); m.receiveShadow=m.castShadow=true; holeG.add(m);
    // what a cold man puts round himself: a log to shoot over, spruce boughs, a blanket, a box
    const q=[], at=(a,r)=>[h.x+Math.sin(a)*r,h.z-Math.cos(a)*r]; h.log=null;
    { const L=h.cp?2.6:rand(1.5,2.1), [lx,lz]=at(h.face,h.r+.24), ly=hgt(lx,lz)-.005; q.push([cyl(.085,.1,L,10),dw(),lx,ly,lz,0,-h.face,PI/2]); h.lip=ly+.09; h.lx=lx; h.lz=lz; addWall(lx,lz,L/2,.27,.085,-h.face,{kind:'wood',low:1,hole:h.i}); }
    for(const o of [-1.25,1.2]) if(r2()<.8){ const [lx,lz]=at(h.face+o,h.r+.3); q.push([cyl(.07,.085,1.25,8),dw(),lx,hgt(lx,lz)+.01,lz,0,-(h.face+o),PI/2]); }
    { const [bx,bz]=at(h.face+2.5,h.r-.26); q.push([box(.42,.22,.26),'~#6b6a4a',bx,h.y+.13,bz,0,-(h.face+2.5),0],[box(.43,.03,.27),'~#565739',bx,h.y+.25,bz,0,-(h.face+2.5),0]); }
    { const [bx,bz]=at(h.face-2.3,h.r-.2); q.push([new T.SphereGeometry(.23,10,6),'#4b4a38',bx,h.y+.1,bz,0,r2(6),0,1.1,.45,.8]); }
    if(h.cp){ for(let i=0;i<8;i++){ const [ax,az]=[h.x-1.7+i*.2,h.z+.5]; if(i<7) q.push([cyl(.1,.11,2.6,9),wd(),h.x-1.32+i*.2,h.top+.34,h.z+.35,PI/2,0,0]); } q.push([new T.SphereGeometry(1,14,8,0,PI*2,0,PI/2),'#5f564c',h.x-.72,h.top+.36,h.z+.35,0,0,0,1.05,.26,1.55],[new T.SphereGeometry(1,16,8,0,PI*2,0,PI/2),SNOWC,h.x-.70,h.top+.42,h.z+.38,0,.2,0,.98,.27,1.46]); for(const [a,b] of [[-1.42,-.85],[.02,-.85],[-1.42,1.5],[.02,1.5]]) q.push([cyl(.07,.08,1.0,8),wd(),h.x+a,h.top-.12,h.z+b]); addWall(h.x-.72,h.z+.35,.85,.5,1.3,0,{kind:'wood',roof:1,hole:h.i}); { const w=walls.at(-1); w.y=h.top+.26; } 
      q.push([cyl(.13,.15,.5,12),'#3a3634',h.x-.95,h.y+.3,h.z+.75],[cyl(.045,.045,1.5,8),'#2f2c2a',h.x-.95,h.y+1.25,h.z+.75]); h.stove=v3(h.x-.95,h.y+.4,h.z+.6); }
    const gm=model(q,.1,1); const o=new T.Mesh(gm,gm.groups.length?[clothMat,MAT.timber]:clothMat); o.castShadow=o.receiveShadow=true; holeG.add(o); } }
const clothMat=new T.MeshStandardMaterial({vertexColors:true,normalMap:MAT.wool.normalMap,normalScale:nv(.6),roughness:.95,envMapIntensity:.5});
// where men have been walking all night
for(const [a,b] of [[0,1],[0,2],[2,3],[1,4],[6,0],[6,5],[6,3],[6,4],[1,7],[2,8]]) PATHS.push([HOLES[a].x,HOLES[a].z,HOLES[b].x,HOLES[b].z]);
// the foot of every fir is bare
groundMesh(); plant(); digHoles();
