"""art/crows.json: caws, a raven, and a flock getting up. CC0 recordings from FSD50K, fetched by the forge's sound tools."""
import soundfile as sf,numpy as np,json,base64,subprocess,os
D='/tmp/soundforge/src/fsd50k/'; sr=44100; R=np.random.default_rng(5); ld=lambda n:(lambda x:x if x.ndim==1 else x.mean(1))(sf.read(D+n+'.wav')[0]); pk=lambda x,p=.85:x/np.abs(x).max()*p
def hp(x,f): X=np.fft.rfft(x); k=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(X*(k**4/(k**4+f**4))**.5,len(x))
def cut(x,a,b,f=.012): y=hp(x[int(a*sr):int(b*sr)].copy(),260); n=int(f*sr); y[:n]*=np.linspace(0,1,n); m=min(len(y)//3,int(.06*sr)); y[-m:]*=np.linspace(1,0,m)**2; return pk(y)
rs=lambda x,r:np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x)
c=ld('56234'); C=[cut(c,a,b) for a,b in((.36,1.02),(1.08,1.62),(1.80,2.34),(2.46,2.98),(3.05,3.60),(3.72,4.20))]+[cut(ld('54973'),0,.46)]; r=ld('275466'); C2=[cut(r,.08,.62),cut(r,.90,1.62)]
W=[hp(ld(n),120) for n in('244976','244977','244978','244979')]
def flock(n=5,d=2.2):
    o=np.zeros(int(d*sr))
    for b in range(n):
        t=R.uniform(0,.35); g=R.uniform(.4,1); f=R.uniform(5.2,6.8)
        while t<d-.8: w=pk(rs(W[R.integers(4)],R.uniform(1.0,1.5))); i=int(t*sr); m=min(len(w),len(o)-i); o[i:i+m]+=w[:m]*g*np.exp(-t*1.1); t+=1/f*R.uniform(.9,1.12)
    m=int(.4*sr); o[-m:]*=np.linspace(1,0,m); return pk(o,.8)
ogg=lambda x:base64.b64encode(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-c:a','libvorbis','-q:a','4','-f','ogg','-'],input=np.clip(x,-1,1).astype('<f4').tobytes(),capture_output=True).stdout).decode()
J=dict(caw=[ogg(x) for x in C+C2],flock=[ogg(flock(k)) for k in(4,6,7)]); f='/home/claude/trench/site/art/crows.json'; json.dump(J,open(f,'w')); print(os.path.getsize(f)//1000,'KB',[round(len(x)/sr,2) for x in C+C2])
