"""Bakes snap0-5.wav (a rifle bullet going past your head) and slam0-4.wav (one hitting the earth by you) out of the real field recordings."""
import numpy as np, wave
from scipy.signal import butter,sosfilt,resample
D='/home/claude/trench/site/snd/'; sr=44100; R=np.random.default_rng(7)
rd=lambda f:np.frombuffer(wave.open(D+f+'.wav').readframes(9**9),'<i2')/32768.
def wr(f,x): x=x/abs(x).max()*.96; n=600; x[-n:]*=np.linspace(1,0,n); w=wave.open(D+f+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,a,b=None): return sosfilt(butter(2,[a,b],'bandpass',fs=sr,output='sos') if b else butter(2,a,'highpass',fs=sr,output='sos'),x)
ex=lambda n,k:np.exp(-np.arange(n)/sr/k)
def put(o,x,t,g=1.): i=int(t*sr); n=min(len(x),len(o)-i); o[i:i+n]+=x[:n]*g
def thump(f0,f1,k,n): t=np.arange(n)/sr; f=f1+(f0-f1)*np.exp(-t/.018); return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(f)/sr+.9)*np.exp(-t/k))
for i in range(6):
    N=int(.95*sr); o=np.zeros(N); w=int(sr*R.uniform(.0006,.0009)); src=rd(['garand0','garand1','garand2','bar0','bar1','garand0'][i]); k=R.uniform(1.35,1.75)
    up=resample(src[:int(.35*sr)],int(.35*sr/k)); up/=abs(up).max()
    put(o,1-2*np.arange(w)/w,0,1.5)                                   # the pressure step itself
    put(o,band(R.standard_normal(int(.03*sr)),1200,11000)*ex(int(.03*sr),.0060),0,1.15)   # torn air
    put(o,band(up,260)*ex(len(up),.030),0,1.9)                        # the body of the bang, from a real shot, small and close
    put(o,thump(430,165,.038,int(.2*sr)),.0004,.42)                   # the slap on the chest. Kept above 150 Hz so the headset's speakers can play it
    tl=rd(['far0','far1','far2','garand1','far0','far2'][i])[int(.03*sr):]; tl=sosfilt(butter(2,3200,fs=sr,output='sos'),tl/abs(tl).max())
    put(o,tl*np.minimum(1,np.arange(len(tl))/sr/.03),.028,.34)        # then it rolls away through the trees
    for t,g in((R.uniform(.075,.10),.20),(R.uniform(.15,.19),.13),(R.uniform(.25,.31),.08)): put(o,sosfilt(butter(1,2600,fs=sr,output='sos'),up*ex(len(up),.02)),t,g)
    m=int(.05*sr); lv=lambda a,b:np.sqrt((band(o,a,b)[:m]**2).mean())      # even the weight out: chest, bite and snap all in the first twentieth of a second
    lo=sosfilt(butter(2,600,fs=sr,output='sos'),o); hi=band(o,2000); mi=o-lo-hi; ref=lv(600,2000); o=lo*min(4,.95*ref/lv(220,600))+mi+hi*min(7,1.5*ref/lv(2000,8000)); o/=abs(o).max()
    d=np.arange(len(o))/sr; wr(f'snap{i}',np.tanh(o*(1.2+5.5*np.exp(-d/.05))))
for i in range(5):
    N=int(.8*sr); o=np.zeros(N); n=int(.25*sr); put(o,thump(R.uniform(330,420),R.uniform(120,150),.055,n),0,1.1); s=rd(['garand0','bar0','garand1','bar1','garand2'][i])[:int(.12*sr)]
    put(o,sosfilt(butter(2,1500,fs=sr,output='sos'),s/abs(s).max())*ex(len(s),.03),0,1.1); put(o,band(R.standard_normal(n),500,5000)*ex(n,.012),0,.5)
    for _ in range(46): t=.05+R.gamma(1.6,.11); m=int(.012*sr); t<.76 and put(o,band(R.standard_normal(m),900,R.uniform(2500,6000))*ex(m,.0028),t,R.uniform(.05,.4)*np.exp(-t/.35))   # clods and grit coming down
    wr(f'slam{i}',np.tanh(1.3*o))
