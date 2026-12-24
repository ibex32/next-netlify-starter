"""Lines re-performed: the same voices, copied by an engine that reads the sentence. Several takes each; judged on words, melody, energy and likeness.
   python3 voice3.py refs | work <part> <of> | pack"""
import sys,os,json,base64,hashlib,re,glob,numpy as np,parselmouth
from voice import *
import script2; VO.update(getattr(script2,'VO',{}))
import sherpa_onnx as so
M='/home/claude/dl/pocket/m/'; D='/home/claude/dl/pocket/takes/'; os.makedirs(D,exist_ok=True)
def eng(n=1): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=M+'lm_flow.onnx',lm_main=M+'lm_main.onnx',encoder=M+'encoder.onnx',decoder=M+'decoder.onnx',text_conditioner=M+'text_conditioner.onnx',vocab_json=M+'vocab.json',token_scores_json=M+'token_scores.json'),num_threads=n)))
def say(E,ref,t,seed,temp=.75):
    g=so.GenerationConfig(); g.reference_audio=ref; g.reference_sample_rate=24000; g.num_steps=4; g.extra={'temperature':str(temp),'seed':str(seed),'max_reference_audio_len':'14'}; o=E.generate(t,g); return np.array(o.samples,np.float32)
def trim(a):
    a=a/(abs(a).max()+1e-6); e=np.convolve(abs(a),np.ones(480)/480,'same'); i=np.where(e>.012)[0]; return a[max(0,i[0]-600):i[-1]+2200] if len(i) else a[:10]
def feat(y):
    s=parselmouth.Sound(y.astype(float),24000); f=s.to_pitch_ac(time_step=.01,pitch_floor=65,pitch_ceiling=480).selected_array['frequency']; v=f[f>0]
    if len(v)<8: return None
    m=s.to_mfcc(12).to_array()[1:]; e=m[0]*0+1; db=20*np.log10(np.sqrt((y**2).mean())+1e-6); return dict(f=v,med=float(np.median(v)),st=12*np.log2(v/np.median(v)),mf=m.mean(1),db=db,sec=len(y)/24000)
YES={'is','are','do','does','did','you','anybody','can','could','will','would','have','has','was','were','still','that\'s','anything','any','ready','see','me','your'}
def shape(t):
    p=[x.strip() for x in re.split(r'(?<=[.!?])\s+',t) if x.strip()][-1]
    if p.endswith('?'): w=norm(p); return 'up' if w and w[0] in YES else 'down'
    return 'down'
def judge(y,t,how,base,dur):
    x=feat(y)
    if not x: return -9,'mute'
    want=[w for w in norm(t) if w not in('haney','kowalski','doc','syrup','sarge')]; h=norm(hear(y)); g=sum(w in h for w in want)/max(1,len(want)); extra=max(0,len(h)-len(norm(t))*1.25-1)
    s=x['st']; n=len(s); end=s[-min(9,n//4):].mean()-s[-min(38,n):-min(9,n//4)].mean(); rg=np.percentile(s,95)-np.percentile(s,5); lift=12*np.log2(x['med']/base['med'])
    tgt={'q':-.3,'t':.5,'c':4,'s':6.5}[how]; e=0
    e-=abs(lift-tgt)*(.10 if how in'qt' else .13); e-=max(0,(1.2 if shape(t)=='up' else 0)-end)*.28 if shape(t)=='up' else max(0,end+.6)*.30+max(0,-end-8)*.1
    e-=max(0,5.5-rg)*.14 if n>25 else 0; e-=max(0,rg-15)*.08; r=x['sec']/dur; e-=max(0,.72-r)*2.2+max(0,r-1.35)*1.6; like=np.linalg.norm((x['mf']-base['mf'])/base['sd'])/3.5; e-=extra*.5; core=g*3+e; e-=like*.22
    return g*3+e,dict(words=round(g,2),lift=round(lift,1),end=round(float(end),1),range=round(float(rg),1),ratio=round(r,2),like=round(float(like),2),core=round(float(core),2))
CALM="I was down by the river when they called me up. I didn't think much of it. You know how it is. So I got my coat, and I went. What else was I going to do?"
LOUD=["Get down! Get down! They're right in front of us! What are you waiting for? Shoot! Shoot!","Over here! Hurry up! They're coming through the trees! Move! Move!"]
def key(who,how,t): return hashlib.md5(f'{who}|{how}|{t}'.encode()).hexdigest()[:14]
def lines():
    L=[]; 
    for who in(K,T,B,A,D_,Y,P):
        for k,(how,*ls) in BARK.items(): L+=[(who,how,t) for t in ls]
    S=[]
    for f in('say_one','say_two'):
        for v in json.load(open(f'../site/art/{f}.json')).values(): S+=[(l[0],l[1],l[2]) for l in v]
    if os.environ.get('NEW'):
        import script3 as Z; S=[]; L=[]
        for d in(Z.ZOOK,Z.AMMO,Z.RUN_): S+=[x for v in d.values() for x in v]
        for h,ls in Z.CALL.values(): S+=[(w,h,t) for w in Z.CALLERS for t in ls]
    out=[]; seen=set()
    for x in S+L:
        if x not in seen: seen.add(x); out.append(x)
    return out
D_='Vance'
if __name__=='__main__':
    if sys.argv[1]=='refs':
        E=eng(2); R_={}
        for who,(sid,pace) in VO.items():
            if os.path.exists(D+who+'.npz'): continue
            a=trim(np.array(tts.generate(CALM,sid=sid,speed=pace).samples,np.float32)); b=feat(a); hop=[feat(a[i:i+48000]) for i in range(0,len(a)-48000,24000)]; sd=np.std([h['mf'] for h in hop if h],0)+4
            base=dict(med=b['med'],mf=b['mf'],sd=sd); best=None
            for j in range(8):
                y=trim(say(E,a,LOUD[j%2],j+1,.95)); x=feat(y)
                if not x: continue
                w=norm(LOUD[j%2]); h=norm(hear(y)); g=sum(q in h for q in w)/len(w); lift=12*np.log2(x['med']/b['med']); like=np.linalg.norm((x['mf']-b['mf'])/sd)/3.5; sc=g*3+min(lift,7)*.32-like*.45
                if best is None or sc>best[0]: best=(sc,y,round(lift,1),round(g,2),round(like,2))
            np.savez(D+who+'.npz',calm=a,loud=best[1],med=b['med'],mf=b['mf'],sd=sd); print(who,round(b['med']),'Hz, shouting',best[2:],flush=True)
    elif sys.argv[1]=='work':
        part,of=int(sys.argv[2]),int(sys.argv[3]); E=eng(1); RF={w:dict(np.load(D+w+'.npz')) for w in VO if os.path.exists(D+w+'.npz')}
        for i,(who,how,t) in enumerate(lines()):
            fn=D+key(who,how,t)+'.npz'
            if i%of!=part or os.path.exists(fn): continue
            if who not in RF: continue
            r=RF[who]; base=dict(med=float(r['med']),mf=r['mf'],sd=r['sd']); ref=r['loud'] if how in'cs' else r['calm']; sid,pace=VO[who]; tx=spoken(t); tx=tx.replace('.','!') if how=='s' else tx
            dur=len(trim(np.array(tts.generate(tx,sid=sid,speed=pace*{'q':.95,'t':1,'c':1.05,'s':1.12}[how]).samples,np.float32)))/24000; best=(-99,None,None)
            for j in range(7):
                y=trim(say(E,ref,tx,i*13+j+1,.7 if how in'qt' else .85)); s,inf=judge(y,t,how,base,dur)
                if s>best[0]: best=(s,y,inf)
                if best[2] and isinstance(best[2],dict) and (j>=1 and best[2]['core']>2.7 or j>=2 and best[2]['core']>2.35) or j>=4: break
            np.savez(fn,y=best[1],s=best[0]); CNT=globals().get('CNT',0)+1; print(i,who,how,round(best[0],2),best[2],t[:44],flush=True)
            if CNT>=14: sys.exit(3)
    else:
        FX={'q':'highpass=f=80,equalizer=f=250:t=q:w=1:g=1.2,acompressor=threshold=-24dB:ratio=2:attack=8:release=160:makeup=2','t':'highpass=f=90,equalizer=f=2600:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2.3:attack=6:release=120:makeup=2',
            'c':'highpass=f=130,equalizer=f=2300:t=q:w=1:g=3,acompressor=threshold=-24dB:ratio=3:attack=4:release=100:makeup=3','s':'highpass=f=160,equalizer=f=1400:t=q:w=.9:g=2.5,equalizer=f=2900:t=q:w=1.1:g=3.5,acompressor=threshold=-26dB:ratio=4:attack=3:release=90:makeup=4'}
        def done(who,how,t):
            f=D+key(who,how,t)+'.npz'
            if not os.path.exists(f): return None
            y=np.load(f)['y'].astype('<f4'); y=np.frombuffer(run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',FX[how],'-ar','24000','-f','f32le','-'],y.tobytes()),'<f4').copy(); y/=abs(y).max()+1e-6
            if how in'cs': d=1.4 if how=='c' else 2.0; y=np.tanh(y*d); y/=abs(y).max()
            y*=.97; mp=run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af','apad=pad_dur=0.05','-b:a','56k','-f','mp3','-'],y.astype('<f4').tobytes()); return base64.b64encode(mp).decode(),round(len(y)/24000,2)
        miss=0; bk=json.load(open('../site/art/say_barks.json'))
        for who in(K,T,B,A,D_,Y,P):
            for k,(how,*ls) in BARK.items():
                for i,t in enumerate(ls):
                    r=done(who,how,t)
                    if r: bk[who][k][i]=r[0]
                    else: miss+=1
        json.dump(bk,open('../site/art/say_barks.json','w'))
        for f in('say_one','say_two'):
            j=json.load(open(f'../site/art/{f}.json'))
            for v in j.values():
                for l in v:
                    r=done(l[0],l[1],l[2])
                    if r: l[4],l[3]=r
                    else: miss+=1
            json.dump(j,open(f'../site/art/{f}.json','w'))
        import script3 as Z; cj={}; sc={}
        for w in Z.CALLERS:
            for k,(h,ls) in Z.CALL.items():
                for t in ls:
                    r=done(w,h,t)
                    if r: cj.setdefault(w,{}).setdefault(k,[]).append([t,r[1],r[0]])
                    else: miss+=1
        for pre,d in(('zk_',Z.ZOOK),('am_',Z.AMMO),('rn_',Z.RUN_)):
            for k,v in d.items():
                sc[pre+k]=[]
                for w,h,t in v:
                    r=done(w,h,t); sc[pre+k].append([w,h,t,r[1] if r else 2,r[0] if r else '']); miss+=not r
        json.dump(cj,open('../site/art/say_calls.json','w')); json.dump(sc,open('../site/art/say_new.json','w'))
        print('missing',miss,[os.path.getsize(f'../site/art/{f}.json')>>10 for f in('say_barks','say_one','say_two')])
