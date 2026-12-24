"""Fetches the CC0 recordings the kit uses, trims them and saves small mono WAVs. python3 recipes/recordings.py <download folder>"""
import sys,os,subprocess,json,urllib.parse,numpy as np,soundfile as sf
D=sys.argv[1]; B='https://raw.githubusercontent.com/Robj1925/free-sfx-library/main/sounds/'; K='lavender-cc0-sounds/kenney_impactsounds/Audio/'; G='lavender-cc0-sounds/kenney_rpgaudio/Audio/'; P='stargate-sample-pack/karoryfer/percussion/'
five=lambda s:[f'{K}{s}_{i:03d}.ogg' for i in range(5)]
T={'timber':{'tap':five('impactWood_light'),'hit':five('impactPlank_medium'),'step':five('footstep_wood'),'creak':[f'{G}creak{i}.ogg' for i in(1,2,3)]},
 'stone':{'tap':five('impactGeneric_light'),'hit':five('impactMining'),'step':five('footstep_concrete')},
 'iron':{'tap':five('impactMetal_light'),'hit':five('impactPlate_heavy')+[P+'shoemakers_last.wav'],'rattle':[P+'chain_drop.wav']},
 'cloth':{'brush':[f'{G}cloth{i}.ogg' for i in(1,2,3,4)],'tap':five('impactSoft_medium'),'hit':five('impactSoft_heavy'),'step':five('footstep_carpet')[:0]+[f'{K}footstep_carpet_{i:03d}.ogg' for i in range(5)]},
 'snow':{'step':five('footstep_snow')},
 'bone':{'rattle':[P+'bones_down.wav',P+'bones_up.wav'],'hit':[P+'antlers_large_clash.wav']}}
LV=dict(tap=.45,hit=.9,step=.55,brush=.35,creak=.4,rattle=.6); out={}
for m,A in T.items():
    for a,L in A.items():
        n=0
        for p in L:
            f=os.path.join(D,p.replace('/','__'))
            if not os.path.exists(f) and subprocess.run(['curl','-sfL','-o',f,B+urllib.parse.quote(p)]).returncode: print('missing',p); continue
            x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','44100','-f','f32le','-']),np.float32).copy(); pk=np.abs(x).max(); w=np.where(np.abs(x)>pk*.02)[0]; x=x[max(0,w[0]-44):min(len(x),w[-1]+2200)][:int(44100*2)]; k=min(len(x)//4,1500); x[-k:]*=np.linspace(1,0,k)**2; x*=LV[a]/np.abs(x).max(); n+=1; sf.write(f'sounds/{m}-{a}-{n}.wav',x,44100,subtype='PCM_16')
        out.setdefault(m,{})[a]=n
json.dump(out,open('sounds/takes.json','w'),indent=1); print(out)
