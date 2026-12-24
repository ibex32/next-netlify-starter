import json,base64,subprocess,numpy as np
from voice import hear
for f,ks in(('say_two',['answer','d3_maple','d2_stay','d3_after']),('say_one',['you_halt','you_syrup','soundoff'])):
    j=json.load(open(f'../site/art/{f}.json'))
    for k in ks:
        for l in j[k]:
            y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ar','24000','-ac','1','-'],input=base64.b64decode(l[4]),stdout=subprocess.PIPE).stdout,'<f4'); print(k,l[0],l[2],'=>',hear(y),l[3],flush=True)
