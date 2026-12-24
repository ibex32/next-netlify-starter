import numpy as np,ctypes,subprocess,os
C=r'''
#include <math.h>
void ras(const float*A,int ch,const int*F,const float*uv,int nf,int W,int H,float*out,unsigned char*m,int*tid){for(int f=0;f<nf;f++){const float*u=uv+f*6;float d=(u[2]-u[0])*(u[5]-u[1])-(u[4]-u[0])*(u[3]-u[1]);if(fabsf(d)<1e-9)continue;float x0=fminf(u[0],fminf(u[2],u[4])),x1=fmaxf(u[0],fmaxf(u[2],u[4])),y0=fminf(u[1],fminf(u[3],u[5])),y1=fmaxf(u[1],fmaxf(u[3],u[5]));for(int y=(int)fmaxf(0,floorf(y0-1));y<=y1+1&&y<H;y++)for(int x=(int)fmaxf(0,floorf(x0-1));x<=x1+1&&x<W;x++){float px=x+.5f,py=y+.5f;float b=((px-u[0])*(u[5]-u[1])-(u[4]-u[0])*(py-u[1]))/d,c=((u[2]-u[0])*(py-u[1])-(px-u[0])*(u[3]-u[1]))/d,a=1-b-c;int i=y*W+x;float e=-1e-4f;if(a<e||b<e||c<e)continue;for(int k=0;k<ch;k++)out[i*ch+k]=a*A[F[f*3]*ch+k]+b*A[F[f*3+1]*ch+k]+c*A[F[f*3+2]*ch+k];m[i]=1;if(tid)tid[i]=f;}}}
'''
so='/tmp/triras.so'
if not os.path.exists(so): open('/tmp/triras.c','w').write(C); subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC','/tmp/triras.c','-o',so,'-lm'])
L=ctypes.CDLL(so)
def raster(A,F,uv,W,H,tid=False):
    A=np.ascontiguousarray(A,np.float32); A=A.reshape(len(A),-1); F=np.ascontiguousarray(F,np.int32); uv=np.ascontiguousarray(uv.reshape(-1,6),np.float32); o=np.zeros((H*W,A.shape[1]),np.float32); m=np.zeros(H*W,np.uint8); t=np.full(H*W,-1,np.int32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); L.ras(p(A),A.shape[1],p(F),p(uv),len(F),W,H,p(o),p(m),p(t)); return (o,m.astype(bool).reshape(H,W))+((t,) if tid else ())
