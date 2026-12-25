"""The machine ear. Turns a sound, or a phrase, into numbers that can be compared (CLAP), and measures what can be measured.
It can tell a door from a dog. It cannot tell a good door from a dull one: that is Matt's job."""
import os,numpy as np,soundfile as sf,subprocess
os.environ.setdefault('HF_HUB_DISABLE_PROGRESS_BARS','1')
SR=48000; NAME='laion/larger_clap_general'; _m=None
def load(path,sr=SR,mono=True):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,*(['-ac','1'] if mono else []),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def model():
    global _m
    if _m is None:
        import torch; from transformers import ClapModel,ClapProcessor
        torch.set_grad_enabled(False)
        try: _m=(ClapModel.from_pretrained(NAME,local_files_only=True).eval(),ClapProcessor.from_pretrained(NAME,local_files_only=True))
        except Exception: _m=(ClapModel.from_pretrained(NAME).eval(),ClapProcessor.from_pretrained(NAME))
    return _m
def _u(o): o=getattr(o,'pooler_output',o).numpy(); return (o/np.linalg.norm(o,axis=1,keepdims=True)).astype(np.float32)
def hear(xs):
    """list of mono 48k arrays -> unit vectors. Every sound is brought to the same peak first, so loudness does not sway it."""
    m,p=model(); L=[(x[:SR*10]/max(1e-5,np.abs(x[:SR*10]).max())*.7).astype(np.float32) if len(x) else np.zeros(4800,np.float32) for x in xs]
    return _u(m.get_audio_features(**p(audio=L,sampling_rate=SR,return_tensors='pt')))
def words(ts): m,p=model(); return _u(m.get_text_features(**p(text=list(ts),return_tensors='pt',padding=True)))
def measure(x,sr=SR):
    """plain facts about a sound"""
    if len(x)<64 or np.abs(x).max()<1e-5: return dict(empty=True)
    pk=float(np.abs(x).max()); h=max(1,int(sr*.005)); n=len(x)//h; e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-14); d=20*np.log10(e/e.max())
    S=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2; f=np.fft.rfftfreq(len(x),1/sr); c=np.cumsum(S)/S.sum()
    q=lambda k:float(f[min(len(f)-1,np.searchsorted(c,k))])
    # sudden jumps that no real object makes: a sample step far above its neighbourhood
    dx=np.abs(np.diff(x)); loc=np.convolve(dx,np.ones(65)/65,'same')+1e-5*pk; jump=int(((dx/loc>28)&(dx>.12*pk)).sum())
    return {k:float(v) if isinstance(v,np.floating) else v for k,v in dict(seconds=round(len(x)/sr,3),peak_db=round(20*np.log10(pk),1),rms_db=round(10*np.log10((x**2).mean()+1e-14),1),crest_db=round(20*np.log10(pk/np.sqrt((x**2).mean()+1e-14)),1),
        floor_db=round(float(np.percentile(d,5)),1),low=round(q(.05)),mid=round(q(.5)),high=round(q(.95)),below200=round(float(S[f<200].sum()/S.sum()),3),above6k=round(float(S[f>6000].sum()/S.sum()),3),
        clipped=int(((np.abs(x[1:-1])>.985*pk)&(np.abs(x[1:-1]-x[:-2])<.0015*pk)&(np.abs(x[2:]-x[1:-1])<.0015*pk)).sum()),jumps=jump,starts_at=round(float(np.argmax(d>-44))*h/sr,3),ends_db=round(float(d[-3:].mean()),1),dc=round(float(x.mean()/pk),4)).items()}
