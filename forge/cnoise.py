"""Value noise in C: fbm(points, scale, octaves). One table, so every script agrees with itself."""
import numpy as np,ctypes,subprocess,os
S=r'''
#include <math.h>
#include <omp.h>
static float at(const float*G,int x,int y,int z){return G[((x&63)<<12)|((y&63)<<6)|(z&63)];}
static float vn(const float*G,float x,float y,float z){int a=(int)floorf(x),b=(int)floorf(y),c=(int)floorf(z);x-=a;y-=b;z-=c;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float r[2];for(int i=0;i<2;i++){float q0=at(G,a+i,b,c)*(1-z)+at(G,a+i,b,c+1)*z,q1=at(G,a+i,b+1,c)*(1-z)+at(G,a+i,b+1,c+1)*z;r[i]=q0*(1-y)+q1*y;}return r[0]*(1-x)+r[1]*x;}
void fb(const float*G,const float*p,long n,float s,int o,float*out){
#pragma omp parallel for
for(long i=0;i<n;i++){float v=0,w=0,a=1,q=s;for(int k=0;k<o;k++){v+=a*vn(G,(p[i*3]+7*k)*q+100,(p[i*3+1]+7*k)*q+100,(p[i*3+2]+7*k)*q+100);w+=a;a*=.5f;q*=2;}out[i]=v/w;}}
/* cells: distance to nearest and second nearest feature point */
static unsigned h3(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
void cell(const float*p,long n,float s,float*f1,float*f2,float*id){
#pragma omp parallel for
for(long i=0;i<n;i++){float x=p[i*3]*s,y=p[i*3+1]*s,z=p[i*3+2]*s;int a=floorf(x),b=floorf(y),c=floorf(z);float m1=9,m2=9;unsigned idd=0;for(int X=a-1;X<=a+1;X++)for(int Y=b-1;Y<=b+1;Y++)for(int Z=c-1;Z<=c+1;Z++){unsigned h=h3(X,Y,Z);float u=X+(h&1023)/1023.f-x,v=Y+((h>>10)&1023)/1023.f-y,w=Z+((h>>20)&1023)/1023.f-z,d=u*u+v*v+w*w;if(d<m1){m2=m1;m1=d;idd=h;}else if(d<m2)m2=d;}f1[i]=sqrtf(m1);f2[i]=sqrtf(m2);id[i]=(idd&65535)/65535.f;}}
'''
so='/tmp/cnoise.so'
if not os.path.exists(so): open('/tmp/cnoise.c','w').write(S); subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','/tmp/cnoise.c','-o',so,'-lm'])
_L=ctypes.CDLL(so); _G=np.random.default_rng(2).random(64**3).astype(np.float32); _p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def fbm(p,s,o=4):
    a=np.ascontiguousarray(p,np.float32); r=np.empty(a.shape[:-1],np.float32); _L.fb(_p(_G),_p(a),ctypes.c_long(r.size),ctypes.c_float(s),o,_p(r)); return r
def cells(p,s):
    a=np.ascontiguousarray(p,np.float32); r=[np.empty(a.shape[:-1],np.float32) for _ in range(3)]; _L.cell(_p(a),ctypes.c_long(r[0].size),ctypes.c_float(s),*[_p(x) for x in r]); return r
