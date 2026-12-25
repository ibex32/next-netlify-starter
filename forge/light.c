// The light, worked out properly. Every small patch of a room asks: how much of each flame can I see, and what comes to me off everything else?
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC forge/light.c -o light.so -lm      used by forge/light.py
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef struct{float x,y,z;}V;static inline V v(float x,float y,float z){V a={x,y,z};return a;}
#define ADD(a,b) v((a).x+(b).x,(a).y+(b).y,(a).z+(b).z)
#define SUB(a,b) v((a).x-(b).x,(a).y-(b).y,(a).z-(b).z)
#define MUL(a,k) v((a).x*(k),(a).y*(k),(a).z*(k))
#define DOT(a,b) ((a).x*(b).x+(a).y*(b).y+(a).z*(b).z)
static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V norm(V a){float l=1.f/sqrtf(DOT(a,a)+1e-20f);return MUL(a,l);}
typedef struct{float lo[3];int32_t a;float hi[3];int32_t n;}Node;   // n>0: a leaf of n triangles from a. n==0: children a and a+1
typedef struct{V p,e1,e2,ng;}Tri;
static Tri*T;static int*ID;static Node*N;static int NN,NT;static float*CE,*BX;
static void build(int id,int a,int b){Node*o=&N[id];for(int k=0;k<3;k++){o->lo[k]=1e9;o->hi[k]=-1e9;}float cl[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};for(int i=a;i<b;i++){float*x=BX+ID[i]*6,*c=CE+ID[i]*3;for(int k=0;k<3;k++){o->lo[k]=fminf(o->lo[k],x[k]);o->hi[k]=fmaxf(o->hi[k],x[k+3]);cl[k]=fminf(cl[k],c[k]);ch[k]=fmaxf(ch[k],c[k]);}}
 int n=b-a;o->a=a;o->n=n;if(n<=3)return;float best=1e30;int ba=-1,bs=0;for(int k=0;k<3;k++){if(ch[k]-cl[k]<1e-7)continue;enum{B=16};float lo[B][3],hi[B][3];int cn[B]={0};for(int q=0;q<B;q++)for(int j=0;j<3;j++){lo[q][j]=1e9;hi[q][j]=-1e9;}float s=B*.9999f/(ch[k]-cl[k]);for(int i=a;i<b;i++){int q=(CE[ID[i]*3+k]-cl[k])*s;cn[q]++;float*x=BX+ID[i]*6;for(int j=0;j<3;j++){lo[q][j]=fminf(lo[q][j],x[j]);hi[q][j]=fmaxf(hi[q][j],x[j+3]);}}
  float ra[B];int rn[B];float l[3]={1e9,1e9,1e9},h[3]={-1e9,-1e9,-1e9};int c=0;for(int q=B-1;q>0;q--){c+=cn[q];for(int j=0;j<3;j++){l[j]=fminf(l[j],lo[q][j]);h[j]=fmaxf(h[j],hi[q][j]);}float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];ra[q]=c?x*y+y*z+z*x:0;rn[q]=c;}for(int j=0;j<3;j++){l[j]=1e9;h[j]=-1e9;}c=0;for(int q=0;q<B-1;q++){c+=cn[q];for(int j=0;j<3;j++){l[j]=fminf(l[j],lo[q][j]);h[j]=fmaxf(h[j],hi[q][j]);}if(!c||!rn[q+1])continue;float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2],w=(x*y+y*z+z*x)*c+ra[q+1]*rn[q+1];if(w<best){best=w;ba=k;bs=q;}}}
 int m;if(ba<0)m=(a+b)/2;else{float s=16*.9999f/(ch[ba]-cl[ba]);int i=a,j=b-1;while(i<=j){if((int)((CE[ID[i]*3+ba]-cl[ba])*s)<=bs)i++;else{int t=ID[i];ID[i]=ID[j];ID[j]=t;j--;}}m=i;if(m==a||m==b)m=(a+b)/2;}int c=NN;NN+=2;o->a=c;o->n=0;build(c,a,m);build(c+1,m,b);}
void scene(int nt,const float*P){NT=nt;free(T);free(ID);free(N);T=malloc(nt*sizeof(Tri));ID=malloc(nt*4);N=malloc(nt*2*sizeof(Node)+64);CE=malloc(nt*12);BX=malloc(nt*24);Tri*U=malloc(nt*sizeof(Tri));for(int i=0;i<nt;i++){const float*p=P+i*9;for(int k=0;k<3;k++){float a=p[k],b=p[k+3],c=p[k+6];BX[i*6+k]=fminf(a,fminf(b,c));BX[i*6+3+k]=fmaxf(a,fmaxf(b,c));CE[i*3+k]=(a+b+c)/3;}ID[i]=i;V a=v(p[0],p[1],p[2]),b=v(p[3],p[4],p[5]),c=v(p[6],p[7],p[8]);U[i].p=a;U[i].e1=SUB(b,a);U[i].e2=SUB(c,a);U[i].ng=norm(cross(U[i].e1,U[i].e2));}NN=1;build(0,0,nt);for(int i=0;i<nt;i++)T[i]=U[ID[i]];free(U);free(CE);free(BX);}
// nearest hit, or any hit at all. gives the place in the sorted list, -1 for none
static int ray(V o,V d,float*tm,int any){float inv[3]={1/(fabsf(d.x)<1e-9f?1e-9f:d.x),1/(fabsf(d.y)<1e-9f?1e-9f:d.y),1/(fabsf(d.z)<1e-9f?1e-9f:d.z)},O[3]={o.x,o.y,o.z};int st[64],sp=0,hit=-1,id=0;float t=*tm;for(;;){Node*n=&N[id];if(n->n){for(int i=n->a;i<n->a+n->n;i++){Tri*q=&T[i];V p=cross(d,q->e2);float det=DOT(q->e1,p);if(fabsf(det)<1e-12f)continue;float iv=1/det;V s=SUB(o,q->p);float u=DOT(s,p)*iv;if(u<0||u>1)continue;V r=cross(s,q->e1);float w=DOT(d,r)*iv;if(w<0||u+w>1)continue;float z=DOT(q->e2,r)*iv;if(z>1e-5f&&z<t){t=z;hit=i;if(any){*tm=t;return i;}}}}
  else{float tn[2];int c=n->a;for(int k=0;k<2;k++){Node*m=&N[c+k];float a=0,b=t;for(int j=0;j<3;j++){float x=(m->lo[j]-O[j])*inv[j],y=(m->hi[j]-O[j])*inv[j];a=fmaxf(a,fminf(x,y));b=fminf(b,fmaxf(x,y)*1.0000004f);}tn[k]=a<=b?a:1e30f;}if(tn[0]<1e29f&&tn[1]<1e29f){int f=tn[1]<tn[0];st[sp++]=c+!f;id=c+f;continue;}if(tn[0]<1e29f){id=c;continue;}if(tn[1]<1e29f){id=c+1;continue;}}
  if(!sp)break;id=st[--sp];}*tm=t;return hit;}
typedef struct{uint64_t s;}R;static inline float rnd(R*r){r->s=r->s*6364136223846793005ULL+1442695040888963407ULL;uint32_t x=((r->s>>18)^r->s)>>27,k=r->s>>59;x=(x>>k)|(x<<((-k)&31));return x*2.3283064e-10f;}
static inline V ball(R*r){float z=rnd(r)*2-1,a=rnd(r)*6.2831853f,q=sqrtf(fmaxf(0,1-z*z));return v(q*cosf(a),q*sinf(a),z);}static inline V cosine(R*r,V n){V b=ball(r);return norm(v(n.x+b.x*.9999f,n.y+b.y*.9999f,n.z+b.z*.9999f));}
// which triangles can be seen by anybody standing or sitting in here. eyes: places a head could be
void seen(int ne,const float*eyes,int nt,const float*P,uint8_t*out){
#pragma omp parallel for schedule(dynamic,512)
 for(int i=0;i<nt;i++){R r={i*7919ULL+3};const float*p=P+i*9;V a=v(p[0],p[1],p[2]),b=v(p[3],p[4],p[5]),c=v(p[6],p[7],p[8]),m=v((a.x+b.x+c.x)/3,(a.y+b.y+c.y)/3,(a.z+b.z+c.z)/3);out[i]=0;V g=cross(SUB(b,a),SUB(c,a));for(int k=0;k<ne&&!out[i];k++){V e=v(eyes[k*3],eyes[k*3+1],eyes[k*3+2]),q,d;float x=.02f+.96f*rnd(&r),y=.02f+.96f*rnd(&r);if(x+y>1){x=1-x;y=1-y;}q=k?ADD(a,ADD(MUL(SUB(b,a),x),MUL(SUB(c,a),y))):m;d=SUB(q,e);float l=sqrtf(DOT(d,d));if(l<1e-4f)continue;d=MUL(d,1/l);float t=l-.0015f;if(ray(e,d,&t,1)<0)out[i]=1;}}}
// is a point in clear air? the share of rays that first meet the back of something
void air(int n,const float*p,float*out){
#pragma omp parallel for
 for(int i=0;i<n;i++){R r={i*31ULL+5};int bad=0;float near_=9;for(int k=0;k<48;k++){V d=ball(&r);float t=50;int h=ray(v(p[i*3],p[i*3+1],p[i*3+2]),d,&t,0);if(h<0)bad++;else{if(DOT(T[h].ng,d)>0)bad++;near_=fminf(near_,t);}}out[i]=near_<.06f?1:bad/48.f;}}
// L: per lamp x,y,z,radius. vis: how much of each lamp a patch sees, 0 to 1
void lamps(int n,const float*pos,const float*nor,const float*ng,int nl,const float*L,int spp,float*vis){
#pragma omp parallel for schedule(dynamic,1024)
 for(int i=0;i<n;i++){R r={i*2654435761ULL+11};V p=v(pos[i*3],pos[i*3+1],pos[i*3+2]),q=v(nor[i*3],nor[i*3+1],nor[i*3+2]),g=v(ng[i*3],ng[i*3+1],ng[i*3+2]);p=ADD(p,MUL(g,.002f));for(int l=0;l<nl;l++){V c=v(L[l*4],L[l*4+1],L[l*4+2]),d0=SUB(c,p);float rad=L[l*4+3],s=0,w=0;for(int k=0;k<spp;k++){float z=(k+rnd(&r))/spp*2-1,a=(k*.61803f+rnd(&r)*.15f)*6.2831853f,qq=sqrtf(fmaxf(0,1-z*z)),u=rad*cbrtf(rnd(&r));V x=ADD(c,v(qq*cosf(a)*u,z*u*1.25f,qq*sinf(a)*u)),d=SUB(x,p);float ln=sqrtf(DOT(d,d));d=MUL(d,1/ln);float co=DOT(d,g);w+=1;if(co<=0)continue;float t=ln-.001f;if(ray(p,d,&t,1)<0)s+=1;}vis[i*nl+l]=s/w;}}}
// bounced light. A: albedo of every triangle in the order given to scene(). C: each lamp's colour times strength. group: 0 flickers with the fire, 1 with the candles, 2 stays still
// moon: direction, colour. sky: colour. out: n x 3 groups x rgb of light arriving. bad: patches buried in something
void bounce(int n,const float*pos,const float*nor,const float*ng,const float*A,int nl,const float*L,const float*C,const int*group,const float*moon,const float*sky,int spp,int deep,float*out,uint8_t*bad){
#pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<n;i++){R r={i*2654435761ULL+77};V p0=v(pos[i*3],pos[i*3+1],pos[i*3+2]),n0=v(nor[i*3],nor[i*3+1],nor[i*3+2]),g0=v(ng[i*3],ng[i*3+1],ng[i*3+2]);p0=ADD(p0,MUL(g0,.002f));float S[9]={0};int in=0;V M=v(moon[0],moon[1],moon[2]);
  {float cm=DOT(n0,M);if(cm>0){float t=60;for(int k=0;k<16;k++){V d=norm(ADD(M,MUL(ball(&r),.012f)));t=60;if(ray(p0,d,&t,1)<0)for(int c=0;c<3;c++)S[6+c]+=cm*moon[3+c]*spp/16.f/3.14159265f;}}}
  for(int s=0;s<spp;s++){V p=p0,q=n0,g=g0;float th[3]={1,1,1};for(int b=0;b<deep;b++){V d=cosine(&r,q);if(DOT(d,g)<=0.001f){if(b)break;d=SUB(d,MUL(g,2*DOT(d,g)));}float t=60;int h=ray(p,d,&t,0);if(h<0){for(int c=0;c<3;c++)S[6+c]+=th[c]*sky[c];break;}V hg=T[h].ng;if(DOT(hg,d)>0){if(!b&&t<.05f)in++;hg=MUL(hg,-1);}const float*al=A+ID[h]*3;p=ADD(ADD(p,MUL(d,t)),MUL(hg,.002f));q=g=hg;for(int c=0;c<3;c++)th[c]*=al[c];
    for(int l=0;l<nl;l++){float pick=1;if(l){int k=1+(int)(rnd(&r)*(nl-1));if(k>nl-1)k=nl-1;if(l>1)break;pick=nl-1;l=k;}V x=ADD(v(L[l*4],L[l*4+1],L[l*4+2]),MUL(ball(&r),L[l*4+3]*.8f)),e=SUB(x,p);float d2=DOT(e,e),ln=sqrtf(d2);e=MUL(e,1/ln);float co=DOT(e,q);if(co>0){float tt=ln-.001f;if(ray(p,e,&tt,1)<0){float k=fminf(pick*co/fmaxf(d2,.05f)/3.14159265f,2.5f);for(int c=0;c<3;c++)S[group[l]*3+c]+=th[c]*C[l*3+c]*k;}}if(l)break;}
    float cm=DOT(q,M);if(cm>0){float tt=60;if(ray(p,M,&tt,1)<0)for(int c=0;c<3;c++)S[6+c]+=th[c]*moon[3+c]*cm/3.14159265f;}
    float mx=fmaxf(th[0],fmaxf(th[1],th[2]));if(b>1){float k=fminf(.95f,mx*2.f);if(rnd(&r)>k)break;for(int c=0;c<3;c++)th[c]/=k;}}}
  for(int c=0;c<9;c++)out[i*9+c]=S[c]*3.14159265f/spp;bad[i]=in>spp*.35f;}}
// takes the speckle out: each patch is averaged with patches near it in the room that face the same way, whatever part of the picture they are in
void smooth(int n,const float*pos,const float*nor,const uint8_t*bad,int ch,float rad,const float*in,float*out){int H=1<<20;int*hd=malloc(H*4),*nx=malloc(n*4);memset(hd,255,H*4);
#define KEY(x,y,z) (((uint32_t)((x)*73856093)^(uint32_t)((y)*19349663)^(uint32_t)((z)*83492791))&(H-1))
 for(int i=0;i<n;i++){if(bad[i])continue;uint32_t k=KEY((int)floorf(pos[i*3]/rad),(int)floorf(pos[i*3+1]/rad),(int)floorf(pos[i*3+2]/rad));nx[i]=hd[k];hd[k]=i;}
#pragma omp parallel for schedule(dynamic,512)
 for(int i=0;i<n;i++){double S[16]={0},W=0;const float*p=pos+i*3,*q=nor+i*3;int cx=floorf(p[0]/rad),cy=floorf(p[1]/rad),cz=floorf(p[2]/rad);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++)for(int j=hd[KEY(cx+a,cy+b,cz+c)];j>=0;j=nx[j]){const float*x=pos+j*3,*y=nor+j*3;float dx=x[0]-p[0],dy=x[1]-p[1],dz=x[2]-p[2],d2=dx*dx+dy*dy+dz*dz;if(d2>rad*rad)continue;float al=y[0]*q[0]+y[1]*q[1]+y[2]*q[2];if(al<.7f)continue;float pl=fabsf(dx*q[0]+dy*q[1]+dz*q[2]);if(pl>rad*.45f)continue;float w=(1-d2/(rad*rad))*(al-.7f)*(al-.7f);W+=w;for(int k=0;k<ch;k++)S[k]+=w*in[j*ch+k];}
  for(int k=0;k<ch;k++)out[i*ch+k]=W>0?S[k]/W:bad[i]?-1:in[i*ch+k];}free(hd);free(nx);}
// lays the triangles out in the picture: each dot learns where in the room it is, which way it faces, and which triangle it belongs to
void lay(int nt,const float*uv,const float*P,const float*NR,int sz,int32_t*tri,float*pos,float*nor){for(int i=0;i<sz*sz;i++)tri[i]=-1;for(int pass=0;pass<2;pass++)for(int i=0;i<nt;i++){const float*u=uv+i*6;float x[3],y[3];for(int k=0;k<3;k++){x[k]=u[k*2]*sz-.5f;y[k]=u[k*2+1]*sz-.5f;}float ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);if(fabsf(ar)<1e-9f)continue;float gr=pass?1.f:0;int x0=floorf(fminf(x[0],fminf(x[1],x[2]))-gr),x1=ceilf(fmaxf(x[0],fmaxf(x[1],x[2]))+gr),y0=floorf(fminf(y[0],fminf(y[1],y[2]))-gr),y1=ceilf(fmaxf(y[0],fmaxf(y[1],y[2]))+gr);for(int b=y0<0?0:y0;b<=y1&&b<sz;b++)for(int a=x0<0?0:x0;a<=x1&&a<sz;a++){float w1=((a-x[0])*(y[2]-y[0])-(x[2]-x[0])*(b-y[0]))/ar,w2=((x[1]-x[0])*(b-y[0])-(a-x[0])*(y[1]-y[0]))/ar,w0=1-w1-w2;int in=w0>=0&&w1>=0&&w2>=0;if(!in){if(!pass||tri[b*sz+a]>=0)continue;w0=fmaxf(0,w0);w1=fmaxf(0,w1);w2=fmaxf(0,w2);float s=w0+w1+w2;w0/=s;w1/=s;w2/=s;float dx=w0*x[0]+w1*x[1]+w2*x[2]-a,dy=w0*y[0]+w1*y[1]+w2*y[2]-b;if(dx*dx+dy*dy>1.01f)continue;}else if(pass&&tri[b*sz+a]>=0)continue;int k=b*sz+a;tri[k]=i;const float*p=P+i*9,*q=NR+i*9;for(int c=0;c<3;c++){pos[k*3+c]=w0*p[c]+w1*p[c+3]+w2*p[c+6];nor[k*3+c]=w0*q[c]+w1*q[c+3]+w2*q[c+6];}float l=1/sqrtf(nor[k*3]*nor[k*3]+nor[k*3+1]*nor[k*3+1]+nor[k*3+2]*nor[k*3+2]+1e-20f);for(int c=0;c<3;c++)nor[k*3+c]*=l;}}}
// ---------- out of doors: light kept in the air, so whatever stands or walks there can take it ----------
static uint8_t*SEE;   // per triangle: how solid it is, 0 to 255. Leaves let some light past
void solidity(const uint8_t*s,int n){free(SEE);SEE=malloc(n);memcpy(SEE,s,n);}
static int past(V o,V d,float*tm,R*r){float gone=0,left=*tm;for(int k=0;k<12;k++){float t=left;int h=ray(o,d,&t,0);if(h<0)return -1;if(!SEE||SEE[ID[h]]==255||rnd(r)*255<SEE[ID[h]]){*tm=gone+t;return h;}t+=.004f;o=ADD(o,MUL(d,t));gone+=t;left-=t;if(left<=0)return -1;}return -1;}
static void skylight(V d,const float*sky,float*o){float y=fmaxf(d.y,0),k=powf(y,.45f),m=fmaxf(d.x*sky[6]+d.y*sky[7]+d.z*sky[8],0);for(int c=0;c<3;c++)o[c]=(sky[3+c]*(1-k)+sky[c]*k)*(d.y<0?.5f:1)+sky[9+c]*(.02f+.18f*powf(m,9));}
// lamps on posts: P x,y,z,r and colour. windows: W the same. out: cool rgb, cool lean xyz, warm rgb, warm lean xyz, share of sky, seen[3 lamps], bad
void in_air(int n,const float*pos,const float*A,int np,const float*P,const float*Pc,int nw,const float*W,const float*Wc,const float*sky,const float*moon,int spp,float*out){V M=v(moon[0],moon[1],moon[2]);
#pragma omp parallel for schedule(dynamic,64)
 for(int i=0;i<n;i++){R r={i*2654435761ULL+901};V p0=v(pos[i*3],pos[i*3+1],pos[i*3+2]);float C[3]={0},Cd[3]={0},H[3]={0},Hd[3]={0},open_=0,back=0,near_=9;
#define TAKE(X,Xd,rgb,k,d) {float l_=(rgb[0]*.3f+rgb[1]*.59f+rgb[2]*.11f)*(k);for(int c_=0;c_<3;c_++)X[c_]+=rgb[c_]*(k);Xd[0]+=l_*d.x;Xd[1]+=l_*d.y;Xd[2]+=l_*d.z;}
  // the windows, straight
  for(int w=0;w<nw;w++){for(int s=0;s<6;s++){V x=ADD(v(W[w*4],W[w*4+1],W[w*4+2]),MUL(ball(&r),W[w*4+3])),e=SUB(x,p0);float d2=DOT(e,e),ln=sqrtf(d2);if(ln>24)continue;e=MUL(e,1/ln);float t=ln-.05f;if(t<0||past(p0,e,&t,&r)<0){float k=1/fmaxf(d2,.5f)/6;TAKE(H,Hd,(Wc+w*3),k,e);}}}
  float*o=out+i*17;for(int l=0;l<3;l++){float s=0;if(l<np)for(int k=0;k<24;k++){V x=ADD(v(P[l*4],P[l*4+1],P[l*4+2]),MUL(ball(&r),P[l*4+3])),e=SUB(x,p0);float ln=sqrtf(DOT(e,e));e=MUL(e,1/ln);float t=ln-.02f;if(t<0||past(p0,e,&t,&r)<0)s+=1/24.f;}o[13+l]=s;}
  for(int s=0;s<spp;s++){V d=ball(&r),p=p0;float th[3]={1,1,1};V first=d;float w=4*3.14159265f/spp;for(int b=0;b<3;b++){float t=200;int h=past(p,d,&t,&r);if(h<0){float k[3];skylight(d,sky,k);for(int c=0;c<3;c++)k[c]*=th[c];TAKE(C,Cd,k,w,first);if(!b)open_+=1;break;}V g=T[h].ng;int cut=SEE&&SEE[ID[h]]<255;if(DOT(g,d)>0){if(!b&&!cut){back++;}g=MUL(g,-1);}if(!b)near_=fminf(near_,t);p=ADD(ADD(p,MUL(d,t)),MUL(g,.004f));const float*al=A+ID[h]*3;for(int c=0;c<3;c++)th[c]*=al[c];
    float cm=DOT(g,M);if(cm>0){float tt=200;if(past(p,M,&tt,&r)<0){float k[3];for(int c=0;c<3;c++)k[c]=th[c]*moon[3+c]*cm/3.14159265f;TAKE(C,Cd,k,w,first);}}
    for(int q=0;q<2;q++){int N_=q?nw:np;if(!N_)continue;int l=rnd(&r)*N_;if(l>=N_)l=N_-1;const float*Q=q?W+l*4:P+l*4,*Qc=q?Wc+l*3:Pc+l*3;V x=ADD(v(Q[0],Q[1],Q[2]),MUL(ball(&r),Q[3])),e=SUB(x,p);float d2=DOT(e,e),ln=sqrtf(d2);e=MUL(e,1/ln);float co=DOT(e,g);if(co<=0||ln>24)continue;float tt=ln-.05f;if(tt<0||past(p,e,&tt,&r)<0){float k[3],f=N_*co/fmaxf(d2,.3f)/3.14159265f;for(int c=0;c<3;c++)k[c]=fminf(th[c]*Qc[c]*f,.6f);TAKE(H,Hd,k,w,first);}}
    d=cosine(&r,g);if(b==1){float m=fmaxf(th[0],fmaxf(th[1],th[2]));if(m<.03f)break;}}}
  for(int c=0;c<3;c++){o[c]=C[c]*.25f;o[3+c]=Cd[c]*.5f;o[6+c]=H[c]*.25f;o[9+c]=Hd[c]*.5f;}o[12]=open_/spp;o[16]=back/spp>.25f||near_<.03f;}}
