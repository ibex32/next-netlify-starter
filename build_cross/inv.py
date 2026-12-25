"""What each downloaded recording is like: length, loudness, brightness, number of events. python3 -I inv.py <folder> [filter]"""
import sys,os,subprocess,numpy as np,re
def load(f,sr=44100):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,'<f4').copy()
def info(f):
    x=load(f); 
    if len(x)<400: return None
    e=np.array([np.sqrt((x[i:i+441]**2).mean()) for i in range(0,len(x)-440,441)]) if len(x)>441 else np.array([abs(x).max()]); pk=abs(x).max(); th=max(e.max()*.18,1e-5); on=(e[1:]>th)&(e[:-1]<=th); S=abs(np.fft.rfft(x[:44100*8]))**2; fr=np.fft.rfftfreq(min(len(x),44100*8),1/44100); c=np.sqrt((S*fr**2).sum()/S.sum()) if S.sum() else 0; flo=np.percentile(e,10)/max(e.max(),1e-9)
    return len(x)/44100,pk,20*np.log10(np.sqrt((x**2).mean())+1e-9),c,int(on.sum()),20*np.log10(flo+1e-6)
if __name__=='__main__':
    for root,_,fs in os.walk(sys.argv[1]):
        if '/.git' in root: continue
        for f in sorted(fs):
            p=os.path.join(root,f)
            if not re.search(r'\.(wav|ogg|mp3|flac|aif+|m4a)$',f,re.I) or (len(sys.argv)>2 and not re.search(sys.argv[2],p,re.I)): continue
            i=info(p); i and print(f"{i[0]:6.2f}s pk{i[1]:.2f} {i[2]:5.0f}dB {i[3]:5.0f}Hz ev{i[4]:<3d} fl{i[5]:4.0f} {p}")
