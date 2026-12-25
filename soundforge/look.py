"""Pictures of the forged sounds beside the best real one: python3 soundforge/look.py out.png name ..."""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import forge as K,loop,critic as Q; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as M; from scipy.signal import spectrogram
E=loop.events(); N=sys.argv[2:]; F,A=M.subplots(len(N),3,figsize=(15,2.7*len(N)),squeeze=False)
for r,n in enumerate(N):
    J=json.load(open(K.plan_of(n))); R=Q.refs(n,E[n]); b=int(np.argmax(R['S']))
    for c,(t,x) in enumerate((('take 1',K.build(n,E[n],J['plan'],0)),('take 2',K.build(n,E[n],J['plan'],1)),('best real: '+R['ids'][b],R['X'][b]))):
        f,q,S=spectrogram(x,48000,nperseg=1024,noverlap=768); a=A[r][c]; a.pcolormesh(q,f,10*np.log10(S/S.max()+1e-9),vmin=-75,vmax=0,cmap='magma',rasterized=True); a.set_yscale('symlog',linthresh=300); a.set_ylim(40,16000); a.set_title(f'{n} {t}',fontsize=9)
F.tight_layout(); F.savefig(sys.argv[1],dpi=70)
