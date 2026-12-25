"""The critic. It is meant to be unfair. A sound passes only if nothing below can be said against it.
Judge one (CLAP) steers the forge. Judge two (AST, trained on YouTube sound labels) never does: it only marks at the end, so the forge cannot learn to please it."""
import numpy as np,ear,find as FD,os
SR=48000; _r={}; _a=None
BANDS=[(b/1.12,b*1.12) for b in 1000*2.**(np.arange(-14,13)/3)]
def tone(x):
    P=np.abs(np.fft.rfft(x*np.hanning(len(x)),max(len(x),8192)))**2; f=np.fft.rfftfreq(max(len(x),8192),1/SR); v=np.array([10*np.log10(P[(f>=a)&(f<b)].sum()+1e-12) for a,b in BANDS]); return v-np.log10((10**(v/10)).sum())*10
def sing(x,sr=SR):
    """how much of a sound holds a steady note. Timber and iron creak and ring, but they waver. Pitched-down creaks turn into cellos."""
    import librosa; y=librosa.resample(np.asarray(x,np.float32),orig_sr=sr,target_sr=16000); G=np.abs(librosa.stft(y,n_fft=2048,hop_length=512))[18:]; H,P=librosa.decompose.hpss(G,kernel_size=(17,31),margin=(2.,1.)); return float((H**2).sum()/((G**2).sum()+1e-12))
def expect(two,name): return round(sum(q for l,q in two.items() if any(w.lower() in l.lower() for w in EXPECT[name].split())),3)
def refs(name,E,used=()):
    """real recordings of the same thing, chosen by title and NOT used to make it, and how each of them scores under these very rules. The bar is set by them."""
    if name not in _r:
        import re,forge as K; C,_=FD.shelf(); W=ear.words(['the sound of '+p for p in E['like']]),ear.words(['the sound of '+p for p in E['unlike']]); X=[];ids=[]; I=[c for c in C if c['id'].startswith('fsd') and re.search(E['real'],c.get('says',''),re.I) and .2<c['seconds'] and c['id'] not in used]; np.random.default_rng(1).shuffle(I)
        for c in I[:26]:
            f=os.path.join(K.WORK,'refs'); os.makedirs(f,exist_ok=True); p=f"{f}/{name}-{c['id'].split('/')[1]}.npy"
            if not os.path.exists(p): x=K.raw_bed(c['id'])[:SR*20] if E.get('loop') else K.clean(c['id'],E['like'][0]+' | '+' | '.join(E['unlike'][:2]),min(.2,E['secs']/3),min(9,E['secs']*1.2))[0]; np.save(p,(x/np.abs(x).max()).astype(np.float32))
            X.append(np.load(p)); ids.append(c['id'])
        p=f"{f}/{name}.second.json"; import json; T=json.load(open(p)) if os.path.exists(p) else {}
        for i,x in zip(ids,X):
            if i not in T: T[i]=second(x)
        json.dump(T,open(p,'w')); V=np.concatenate([ear.hear(X[i:i+6]) for i in range(0,len(X),6)]); G=V@V.T; np.fill_diagonal(G,-1); own=np.sort(G,1)[:,-5:].mean(1)
        like=(V@W[0].T).mean(1); un=(V@W[1].T).max(1); _r[name]=dict(ids=ids,V=V,X=X,own=own,L=like,like=W[0],unlike=W[1],S=like-.5*np.maximum(0,un-like+.05)+.35*own,two=np.array([expect(T[i],name) for i in ids]),sec=[T[i] for i in ids],tone=np.array([tone(x) for x in X]),sing=np.array([sing(x) for x in X]))
    return _r[name]
def steer(x,name,E,used=()):
    """one number for judge one: right thing, not the wrong thing, and among real recordings. Also its parts."""
    R=refs(name,E,used); v=ear.hear([x])[0]; a=float((R['like']@v).mean()); b=float((R['unlike']@v).max()); nn=float(np.sort(R['V']@v)[-5:].mean()); pct=float((R['own']<nn).mean())
    sg=sing(x); return a-.5*max(0,b-a+.05)+.35*nn-.8*min(.3,max(0,sg-float(np.percentile(R['sing'],65)))),dict(sing=round(sg,3),like=round(a,3),unlike=round(b,3),near=round(nn,3),among_real=round(pct,2)),v
def second(x):
    global _a
    import torch
    if _a is None:
        from transformers import ASTForAudioClassification as K,AutoFeatureExtractor as X; n='MIT/ast-finetuned-audioset-10-10-0.4593'; torch.set_grad_enabled(False); _a=(K.from_pretrained(n).eval(),X.from_pretrained(n))
    from scipy.signal import resample_poly; y=resample_poly(x/max(1e-6,np.abs(x).max())*.5,1,3).astype(np.float32); p=torch.sigmoid(_a[0](**_a[1](y,sampling_rate=16000,return_tensors='pt')).logits)[0].numpy(); return {_a[0].config.id2label[i]:round(float(p[i]),3) for i in np.argsort(-p)[:8]}
EXPECT={'gate-shut':'Door Slam Creak Thump Wood Squeak Thunk Bang','gate-open':'Door Creak Squeak Wood Groan','bar-drop':'Wood Thump Thunk Door Clang Slam Bang Hammer Clatter Chop','chain':'Rattle Clatter Clang Chain Clink Chink Jingle Keys Scrape','step':'Walk Thump Wood Footstep Knock Creak Tap Thunk','touch':'Scrape Scratch Wood Rub Creak Scratching Squeak','taps':'Knock Tap Wood Door Thump Thunk','lean':'Creak Squeak Door Wood Crack Groan','wind':'Wind Rustling Howl'}
WRONG=('Music','Speech','Vehicle','Car','Synthesizer','Drum','Static','Noise','Animal','Cat','Dog','Siren','Beep','Buzz','Hum','Explosion','Gunshot','Water','Rain','Aircraft','Train','Keys')
SILLY='Fart Burping, Burping Snort Gasp Pant Grunt Oink Duck Quack Frog Croak Chicken, Cluck Meow Cat Sneeze Hiccup Moo Bleat Squish Boing Snoring Pig Goat'.split()
def shapeof(x):
    n=1200; k=len(x)//n; Y=np.abs(np.fft.rfft(x[:k*n].reshape(k,n)*np.hanning(n),axis=1))**2; f=np.fft.rfftfreq(n,1/SR); return 10*np.log10(np.stack([Y[:,(f>=a)&(f<b)].sum(1) for a,b in ((60,200),(200,400),(400,800),(800,1600),(1600,3200),(3200,6400),(6400,14000))],1)+1e-9)
def faults(x,E):
    """things no listener would forgive, found by measuring"""
    m=ear.measure(x); o=[]
    if m.get('empty'): return m,['silent']
    if m['clipped']>12: o.append('clipped')
    if m['jumps']>3: o.append(f"clicks ({m['jumps']})")
    if not E.get('loop') and m['ends_db']>-38: o.append(f"cut off at the end ({m['ends_db']} dB)")
    if m['starts_at']>.12: o.append(f"starts late ({m['starts_at']} s)")
    if E.get('loop'):
        k=int(.25*SR); a,b=x[-k:],x[:k]; d=abs(20*np.log10(np.sqrt((a**2).mean())/np.sqrt((b**2).mean()))); s=0 if abs(float(x[0]-x[-1]))<=1.2*np.percentile(np.abs(np.diff(x)),99.9) else 1
        if d>3 or s>.05: o.append(f'the loop shows ({d:.1f} dB)')
        e=np.sqrt((x[:len(x)//4800*4800].reshape(-1,4800)**2).mean(1)); e=(e-e.mean())/e.std(); c=np.correlate(e,e,'full')[len(e)+20:]/len(e); 
        if len(c) and c.max()>.6: o.append(f'it repeats itself ({c.max():.2f})')
    else:
        d=20*np.log10(np.sqrt((x[:len(x)//480*480].reshape(-1,480)**2).mean(1))+1e-7); d-=d.max(); live=np.where(d>-45)[0]; d=d[:live[-1]+1]; dead=0; run=0
        for v in d: run=run+1 if v<-75 else 0; dead=max(dead,run)
        # digital silence between events is the mark of something pasted together
        if dead*.01>.35 and not E.get('gaps_ok'): o.append(f'dead digital silence inside ({dead*.01:.2f} s)')
        h=np.percentile(d,20)
        if h>-22 and E.get('blow'): o.append('smeared: no quiet around the blow')
    return m,o
def judge(xs,name,E,used=(),best_single=None):
    """verdict on all takes of one sound"""
    F=[]; T=[]; V=[]
    for i,x in enumerate(xs):
        m,o=faults(x,E); s,p,v=steer(x,name,E,used); V.append(v); two=second(x); hit=[l for l in list(two)[:4] if any(w.lower() in l.lower() for w in EXPECT[name].split())]; bad=[f'{l} {q}' for l,q in two.items() if q>.25 and any(l.startswith(w) or l==w for w in WRONG) and l not in hit]
        bar=lambda a,q:float(np.percentile(a,q)); R=refs(name,E,used)
        if s<bar(R['S'],50): o.append(f"weaker than the typical real recording ({s:.2f} against {bar(R['S'],50):.2f})")
        if p['like']-p['unlike']<min(.02,bar(R['L']-(R['V']@R['unlike'].T).max(1),35)): o.append('sounds more like the wrong thing')
        if p['sing']>bar(R['sing'],85)+.01: o.append(f"sings ({p['sing']:.2f} against {bar(R['sing'],50):.2f} for real ones)")
        if p['among_real']<.1: o.append(f"does not sit among real recordings (below {round((1-p['among_real'])*100)}% of them)")
        silly=[f'{l} {q}' for l,q in two.items() if q>.06 and l.split(' ')[0].strip(',') in SILLY and q>bar([t.get(l,0) for t in R['sec']],85)]
        if silly: o.append('second judge hears something laughable: '+', '.join(silly))
        ex=expect(two,name); bad=[f'{l} {q}' for l,q in two.items() if q>max(.25,bar([t.get(l,0) for t in R['sec']],90)+.05) and any(l.startswith(w) or l==w for w in WRONG) and l not in hit]
        if np.median(R['two'])>=.02 and ex<max(.02,bar(R['two'],35)): o.append(f"second judge is not convinced ({ex:.2f} against {bar(R['two'],50):.2f} for real ones; hears {', '.join(list(two)[:2])})")
        if bad: o.append('second judge hears '+', '.join(bad[:2]))
        z=(tone(x)-np.median(R['tone'],0))/(np.std(R['tone'],0)+2.5); q=np.array([(a*b)**.5 for a,b in BANDS])
        for lab,lo,hi in(('boomy',40,160),('muddy',160,450),('boxy',450,1000),('harsh',2200,5000),('hissy',5500,14000)):
            k=float(z[(q>=lo)&(q<hi)].mean())
            if k>1.9: o.append(f'{lab} ({k:.1f} sd over real ones)')
            if k<-2.2 and lab in('muddy','harsh','hissy'): o.append({'muddy':'thin','harsh':'dull','hissy':'no air'}[lab]+f' ({k:.1f} sd)')
        T.append(dict(score=round(s,3),**p,second=two,measure=m,faults=o)); F+=o
    A=[]
    if len(xs)>1:
        G=np.array(V)@np.array(V).T; g=G[np.triu_indices(len(V),1)]
        Z=[np.maximum(shapeof(x),-60) for x in xs]; h=max(float(np.corrcoef(a.ravel(),b.ravel())[0,1]) for i,a in enumerate(Z) for b in Z[:i])
        if h>(.95 if E['secs']<1 else .9): A.append(f'two takes are nearly the same ({h:.2f} alike in shape)')
        if g.max()>.985: A.append(f'two takes are nearly the same ({g.max():.3f})')
        import space; l=[space.loud(x/np.abs(x).max()) for x in xs]
        if max(l)-min(l)>9: A.append(f'takes differ in loudness by {max(l)-min(l):.1f} dB')
    if best_single is not None and np.mean([t['score'] for t in T])<best_single-.04: A.append(f"layering made it worse than its best ingredient ({np.mean([t['score'] for t in T]):.3f} against {best_single:.3f})")
    return dict(takes=T,together=A,ok=not F and not A,score=round(float(np.mean([t['score'] for t in T])),3),n_faults=len(F)+len(A))
