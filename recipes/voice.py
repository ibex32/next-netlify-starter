"""Records lines in one of the kit's voices. Needs kokoro-onnx, soundfile, ffmpeg and the two Kokoro model files.
python3 recipes/voice.py <model folder> <cast name> <out folder> lines.json      lines.json: {"id": "words to say", ...}
Writes one MP3 per line, and lengths.json for mechanics/cues.js."""
import sys,json,subprocess,os,soundfile as sf
from kokoro_onnx import Kokoro
M,who,out,src=sys.argv[1:5]; c=json.load(open('kit.json'))['voices']['cast'][who]; k=Kokoro(f'{M}/kokoro-v1.0.fp16.onnx',f'{M}/voices-v1.0.bin'); os.makedirs(out,exist_ok=True); D={}
for i,t in json.load(open(src)).items():
    a,sr=k.create(t,voice=c['voice'],speed=c['speed'],lang='en-gb'); sf.write('/tmp/a.wav',a,sr); f=f'{out}/{i}.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/a.wav','-af',f"asetrate={int(sr*c['pitch'])},aresample=24000,highpass=f=75,loudnorm=I=-18:TP=-2:LRA=9,aresample=24000",'-ac','1','-b:a','56k',f],check=True)
    D[i]=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f])); print(i,D[i])
json.dump(D,open(f'{out}/lengths.json','w'))
