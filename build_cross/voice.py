import sys,re,json,base64,subprocess,numpy as np,sherpa_onnx,random
sys.path.insert(0,'.'); from script import *
R='/home/claude/dl/voice/'; KD=R+'kok/kokoro-multi-lang-v1_0/'
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=KD+'model.onnx',voices=KD+'voices.bin',tokens=KD+'tokens.txt',data_dir=KD+'espeak-ng-data',lexicon=KD+'lexicon-us-en.txt'),num_threads=1)))
LEX={l.split()[0].lower() for l in open(KD+'lexicon-us-en.txt',encoding='utf8') if l.strip()}
WD=R+'wh/sherpa-onnx-whisper-tiny.en/'; asr=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=WD+'tiny.en-encoder.int8.onnx',decoder=WD+'tiny.en-decoder.int8.onnx',tokens=WD+'tiny.en-tokens.txt',num_threads=1)
SAY={}
run=lambda c,i:subprocess.run(c,input=i,stdout=subprocess.PIPE,check=True).stdout
norm=lambda t:re.sub(r"[^a-z' ]"," ",t.lower()).split()
def spoken(t): return re.sub(r"[A-Za-z']+",lambda m:SAY.get(m.group().lower(),m.group()) if m.group().lower() not in LEX else m.group(),t)
def oov(t): return [w for w in norm(spoken(t)) if w not in LEX]
def hear(y,sr=24000): s=asr.create_stream(); s.accept_waveform(sr,np.r_[np.zeros(3000),y*.7,np.zeros(6000)].astype(np.float32)); asr.decode_stream(s); return s.result.text
AF={'q':'highpass=f=80,equalizer=f=250:t=q:w=1:g=1.5,acompressor=threshold=-24dB:ratio=2.2:attack=6:release=140:makeup=2',
 't':'highpass=f=95,equalizer=f=2600:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2.6:attack=5:release=110:makeup=2',
 'c':'rubberband=pitch=1.05:formant=preserved,highpass=f=140,equalizer=f=2200:t=q:w=1:g=3.5,equalizer=f=900:t=q:w=1:g=1.5,acompressor=threshold=-24dB:ratio=3.5:attack=3:release=90:makeup=3',
 's':'rubberband=pitch=1.13:formant=preserved,highpass=f=180,equalizer=f=1300:t=q:w=.9:g=4,equalizer=f=2900:t=q:w=1.1:g=4.5,acompressor=threshold=-26dB:ratio=5:attack=2:release=80:makeup=4'}
SP={'q':.93,'t':1.0,'c':1.06,'s':1.16}; DR={'q':0,'t':0,'c':.5,'s':1.5}
def take(who,how,text):
    sid,pace=VO[who]; t=spoken(text); 
    if how in'cs' and not t.endswith('?'): t=t.replace('.','!')
    best=(-1,None); want=[w for w in norm(text) if w not in('haney','kowalski','doc')]
    for j in(0,.06,-.05,.1):
        a=np.array(tts.generate(t,sid=sid,speed=pace*SP[how]+j).samples,np.float32); a=a/(abs(a).max()+1e-6); a=np.trim_zeros(np.where(abs(a)<.006,0,a))
        y=np.frombuffer(run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',AF[how],'-ar','24000','-f','f32le','-'],a.tobytes()),'<f4').copy(); y/=abs(y).max()+1e-6
        if DR[how]: y=np.tanh(y*(1+DR[how])); y/=abs(y).max()
        h=norm(hear(y)); g=sum(w in h for w in want)/max(1,len(want))
        if g>best[0]: best=(g,y)
        if g>=.8: break
    mp=run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af','apad=pad_dur=0.05','-b:a','56k','-f','mp3','-'],best[1].astype('<f4').tobytes()); return best[0],base64.b64encode(mp).decode(),round(len(best[1])/24000,2)
if __name__=='__main__':
    allt=[x[1:] and t for x in BARK.values() for t in x[1:]]+[t for d in(DAY1,YOU,SIT,LOST) for s in d.values() for _,_,t in s]+[TAKE[0][2]]; bad={w for t in allt for w in oov(t)}; print('unknown words',bad,'lines',len(allt),flush=True)
    if len(sys.argv)>1 and sys.argv[1]=='check': sys.exit()
    low=[]; import os; bk=json.load(open('../site/art/say_barks.json')) if os.path.exists('../site/art/say_barks.json') else {}
    for who in(K,T,B,A,D,Y,P):
        if who in bk: continue
        for k,(how,*ls) in BARK.items():
            for t in ls: g,m,s=take(who,how,t); bk.setdefault(who,{}).setdefault(k,[]).append(m); low+= [(who,t,round(g,2))] if g<.6 else []
        print(who,flush=True); json.dump(bk,open('../site/art/say_barks.json','w'))
    sc={}
    for nm,d in(('',DAY1),('lost_',LOST),('sit_',SIT),('you_',YOU),('',{'take':TAKE})):
        for k,L in d.items():
            sc[nm+k]=[]
            for who,how,t in L: g,m,s=take(who,how,t); sc[nm+k].append([who,how,t,s,m]); low+= [(who,t,round(g,2))] if g<.6 else []
    json.dump(sc,open('../site/art/say_one.json','w')); print('DONE',len(low),low)
