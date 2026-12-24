"""German shouts: Thorsten Mueller's own angry readings (CC0, made for this use), as several men of different size."""
import sys,json,base64,subprocess,numpy as np
D='/home/claude/dl/de/vits-piper-de_DE-thorsten_emotional-medium/'; run=lambda c,i:subprocess.run(c,input=i,stdout=subprocess.PIPE,check=True).stdout
from piper import PiperVoice,SynthesisConfig
T=PiperVoice.load(D+'de_DE-thorsten_emotional-medium.onnx',D+'de_DE-thorsten_emotional-medium.onnx.json')
def talk(t,sid,sp): return np.concatenate([c.audio_float_array for c in T.synthesize(t,syn_config=SynthesisConfig(speaker_id=sid,length_scale=1/sp,noise_scale=.8,noise_w_scale=.95))]).astype(np.float32)
L=dict(go=["Vorwärts! Vorwärts!","Los! Los! Los!","Weiter! Nicht stehen bleiben!","Angriff!"],nade=["Handgranate!","Achtung! Handgranate!"],down=["Deckung!","Runter! Runter!","In Deckung!"],mg=["Feuer!","Feuer frei!"],car=["Panzer vor!","Hinter den Panzer!"],back=["Zurück! Zurück!","Alle zurück!","Rückzug!"],hurt=["Sanitäter! Sanitäter!","Hilfe! Hilfe!","Ich bin getroffen!"])
MEN=[(.90,1),(1.0,0),(1.05,0),(.94,1.5)]   # size of the man (deeper below one), then how far he is straining, in semitones
def one(t,sid,size,lift,sp):
    a=talk(t,sid,sp); a/=abs(a).max()+1e-6; e=np.convolve(abs(a),np.ones(440)/440,'same'); i=np.where(e>.02)[0]; a=a[max(0,i[0]-300):i[-1]+1800]
    af=f'asetrate={int(22050*size)},aresample=24000,rubberband=pitch={2**(lift/12):.4f}:formant=preserved,highpass=f=150,equalizer=f=1500:t=q:w=.9:g=3,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-24dB:ratio=3:attack=3:release=90:makeup=3'
    y=np.frombuffer(run(['ffmpeg','-v','error','-f','f32le','-ar','22050','-ac','1','-i','-','-af',af,'-ar','24000','-ac','1','-f','f32le','-'],a.astype('<f4').tobytes()),'<f4').copy(); y/=abs(y).max()+1e-6; y=np.tanh(y*1.5); return y/abs(y).max()*.95
if __name__=='__main__':
    import parselmouth; de={}; out=[]
    for k,ls in L.items():
        de[k]=[]
        for n,t in enumerate(ls):
            for q in range(2):
                s,l=MEN[(n+q*2+len(k))%4]; sid=6 if k in('hurt','down') and q else 1; y=one(t,sid,s,l,.92 if k=="hurt" or len(t)<11 else 1.05); p=parselmouth.Sound(y.astype(float),24000).to_pitch_ac(pitch_floor=70,pitch_ceiling=500).selected_array['frequency']; p=p[p>0]
                de[k].append(base64.b64encode(run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-b:a','48k','-f','mp3','-'],y.astype('<f4').tobytes())).decode()); out+=[y*.7,np.zeros(9000)]; print(k,t,len(y)/24000,round(float(np.median(p))) if len(p) else 0)
    json.dump({'de':de},open('../site/art/german.json','w')); y=np.concatenate(out).astype('<f4'); run(['ffmpeg','-v','error','-y','-f','f32le','-ar','24000','-ac','1','-i','-','-b:a','80k','/tmp/german.mp3'],y.tobytes())
