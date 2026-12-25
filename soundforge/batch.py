"""Sounds in bulk, without a person hearing each one.  python3 soundforge/batch.py village
 A person approves the kinds and the recipe (batches/<name>.py). The machine finds many real recordings, cuts, lowers, throws out the faulty, ranks what is left by how close it sits
 to other real recordings of the same thing, and ships the best. If a kind has too few good ones it says so; it never fills the gap with something worse.
 Then audition.py draws a random sample for a person. The critic's overall score is not used: against Matt's own verdicts it was a coin toss."""
import sys,os,json,csv,re,hashlib,importlib.util,time,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear,forge as K,critic as Q,space as S
from concurrent.futures import ThreadPoolExecutor
SR=48000; META=os.environ.get('FSD_META',K.TMP+'fsd/')
MODERN='Speech|Male speech|Female speech|Child speech|Conversation|Laughter|Music|Musical instrument|Vehicle|Car|Engine|Motor vehicle|Aircraft|Helicopter|Train|Rail|Siren|Alarm|Telephone|Radio|Television|Gunshot|Machine gun|Synthesizer|Beep|Traffic|Motorcycle|Truck|Bus|Lawn mower|Chainsaw|Power tool|Drill|Camera|Computer|Typing|Vacuum|Hair dryer|Microwave'.split('|')
TITLES=r'truck|lorry|\bcar\b|\bbus\b|train|\btram|engine|motor|traffic|\bcity\b|street|airport|subway|barbie|\btv\b|radio|phone|computer|electr|industrial|factory|machine|concrete|parking|supermarket|temple|synth|loop|remix|fx\b|effect'     # nothing of our century, by its owner's own words
def meta():
    if not os.path.exists(META+'FSD50K.metadata'):
        os.makedirs(META,exist_ok=True)
        for z in('metadata','ground_truth'): subprocess.run(['curl','-sfL','-o',f'{META}{z}.zip',f'https://zenodo.org/records/4060432/files/FSD50K.{z}.zip?download=1'],check=True); subprocess.run(['unzip','-qo',f'{META}{z}.zip','-d',META],check=True)
    I={}
    for s in('dev','eval'):
        J=json.load(open(f'{META}FSD50K.metadata/{s}_clips_info_FSD50K.json'))
        for r in csv.DictReader(open(f'{META}FSD50K.ground_truth/{s}.csv')): I[r['fname']]=dict(J[r['fname']],labels=r['labels'])
    return I
def safe(i):
    try: return K.fetch(i)
    except Exception: return None
def pool(d,I,most=28):
    L=[]
    for k,v in I.items():
        lic='cc0' if '/zero/' in v['license'] else 'by' if '/by/' in v['license'] else None
        if lic and any(l in v['labels'] for l in d['labels'].split('|')) and re.search(d['must'],v['title'],re.I) and not(d['never'] and re.search(d['never'],v['title'],re.I)) and not re.search(K.NOT+'|'+TITLES,v['title'].lower()): L.append((lic=='by',hashlib.md5(k.encode()).hexdigest(),k,lic))
    L.sort(); per={}; o=[]
    for _,_,k,lic in L:       # no more than three from one recordist, or the batch all sounds like one afternoon
        u=I[k]['uploader']; per[u]=per.get(u,0)+1
        if per[u]<=3: o.append((k,lic))
    return o[:most]
def make(x,i,k,d,like):
    if d['loop']: y=K.bed(x,int(20*SR),np.random.default_rng(int(k)%9999)); return y/np.abs(y).max()*.8
    y=K.ends(K.pitch(K.clean(i,like,*d['secs'])[0],d['pitch']),.12); a=int(np.argmax(np.abs(y)>np.abs(y).max()*.02)); y=y[max(0,a-120):]; return y/np.abs(y).max()*.88
def run(name,only=()):
    t0=time.time(); sp=importlib.util.spec_from_file_location('b',K.HERE+f'batches/{name}.py'); B=importlib.util.module_from_spec(sp); sp.loader.exec_module(B); I=meta(); O=K.HERE+f'../sounds/{name}/'; os.makedirs(O,exist_ok=True); old=json.load(open(O+'sounds.json')) if os.path.exists(O+'sounds.json') else {}; done=set() if not old else {a['kind'] for a in old['sounds']}-set(only); ship=[a for a in old.get('sounds',[]) if a['kind'] in done]; why=dict(old.get('binned',{})); tried=old.get('tried',0); short={k:v for k,v in old.get('short',{}).items() if k in done}
    for n,d in B.KINDS.items():
        if n in done: continue
        P=pool(d,I); ids=[f'fsd50k/{k}.wav' for k,_ in P]
        with ThreadPoolExecutor(6) as ex: got=list(ex.map(safe,ids)) if ids else []
        X=[]; like=d['says']+' | people talking | music | traffic'
        for (k,lic),i,g in zip(P,ids,got):
            if not g: why['could not fetch']=why.get('could not fetch',0)+1; continue
            x=K.filt(K.raw(i),38); tried+=1
            if len(x)<SR*d['secs'][0]*.9 or np.abs(x).max()<1e-3: why['too short']=why.get('too short',0)+1; continue
            try: y=make(x,i,k,d,like)
            except Exception as e: why['could not be cut']=why.get('could not be cut',0)+1; continue
            X.append(dict(k=k,lic=lic,y=y.astype(np.float32),title=I[k]['title'],by=I[k]['uploader']))
        if not X: short[n]=d['want']; print(f'{n:8} nothing usable'); continue
        V=np.concatenate([ear.hear([z['y'] for z in X[i:i+6]]) for i in range(0,len(X),6)]); G=V@V.T; W=ear.words(['the sound of '+d['says'],'people talking','music','traffic and engines','a synthetic computer sound'])
        E=dict(secs=d['secs'][1],loop=d['loop'],gaps_ok=1); sing=[Q.sing(z['y']) for z in X] if len(X)>4 else [0]*len(X)
        for i,z in enumerate(X):
            m,f=Q.faults(z['y'],E); f=[q for q in f if 'starts late' not in q]; two=Q.second(z['y']); oth=[j for j in range(len(X)) if j!=i and X[j]['by']!=z['by']]; near=float(np.sort(G[i,oth])[-5:].mean()) if oth else 0; T=V[i]@W.T
            hit=sum(q for l,q in two.items() if any(w.lower() in l.lower() for w in d['hear'].split())); bad=[l for l,q in two.items() if q>.12 and l.split(',')[0] in MODERN and not any(w.lower() in l.lower() for w in d['hear'].split())]
            if bad: f.append('modern or human: '+bad[0])
            if T[0]<T[1:].max(): f.append('sounds more like '+['talk','music','traffic','a computer'][int(T[1:].argmax())])
            if hit<.05: f.append('judge two hears no '+n+': '+next(iter(two)))
            if m.get('floor_db',-99)>-14 and not d['loop']: f.append('buried in noise')
            z.update(near=near,hit=hit,faults=f,text=float(T[0]),sing=sing[i],m=m)
        nr=np.array([z['near'] for z in X]); lo=np.percentile(nr,25)
        for z in X:
            if z['near']<lo and not z['faults']: z['faults'].append('least like the other real ones')
            for q in z['faults'][:1]: w=q.split(' (')[0].split(':')[0]; why[w]=why.get(w,0)+1
        ok=sorted([z for z in X if not z['faults']],key=lambda z:-(z['near']+.15*min(1,z['hit'])+.3*z['text']-(.02 if z['lic']=='by' else 0))); keep=[]
        for z in ok:
            if len(keep)<d['want'] and z['by'] not in [q['by'] for q in keep]: keep.append(z)
        for z in ok:       # a second from the same hand only if we must, and only if it differs
            if len(keep)<d['want'] and all(z is not q for q in keep): keep.append(z)
        if len(keep)<d['want']: short[n]=d['want']-len(keep)
        for j,z in enumerate(keep):
            f=f'{n}-{j+1}.mp3'; sf.write('/tmp/b.wav',z['y'],SR); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/b.wav','-b:a','128k',O+f],check=True); ship.append(dict(id=f'{n}-{j+1}',kind=n,says=d['says'],file=f,loop=bool(d['loop']),seconds=round(len(z['y'])/SR,1),db_at_1m=d['db'],heard_at=d['at'],semitones=0 if d['loop'] else d['pitch'],near=round(z['near'],3),judge_two=round(z['hit'],2),made_from=f"fsd50k/{z['k']}.wav",title=z['title'],by=z['by'],licence='CC BY' if z['lic']=='by' else 'CC0',matt='not heard'))
        print(f"{n:8} {len(P):3} found {len(X):3} usable {len(ok):3} clean -> {len(keep)} of {d['want']}: "+'; '.join(z['title'][:34] for z in keep)+f'  [{round(time.time()-t0)} s]',flush=True)
        json.dump(dict(batch=name,status='waiting for the sample to be heard',tried=sum(len(pool(q,I)) for q in B.KINDS.values()),shipped=len(ship),short=short,binned=dict(sorted(why.items(),key=lambda a:-a[1])),sounds=ship),open(O+'sounds.json','w'),indent=1,ensure_ascii=False)
    [os.remove(O+f) for f in os.listdir(O) if f.endswith('.mp3') and f not in {a['file'] for a in ship}]      # nothing unlisted is left lying about
    print('\ntried',tried,'shipped',len(ship),'short',short,'\nbinned for',why)
if __name__=='__main__': run(sys.argv[1],sys.argv[2:])
