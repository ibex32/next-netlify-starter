"""Sounds in bulk, without a person hearing each one.  python3 soundforge/batch.py village
 A person approves the kinds and the recipe (batches/<name>.py). The machine finds many real recordings, cuts, lowers, throws out the faulty, ranks what is left by how close it sits
 to other real recordings of the same thing, and ships the best. If a kind has too few good ones it says so; it never fills the gap with something worse.
 Then audition.py draws a random sample for a person. The critic's overall score is not used: against Matt's own verdicts it was a coin toss."""
import sys,os,fnmatch,json,csv,re,hashlib,importlib.util,time,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear,find,forge as K,critic as Q,space as S
from concurrent.futures import ThreadPoolExecutor
SR=48000; META=os.environ.get('FSD_META',K.TMP+'fsd/')
MODERN='Speech|Male speech|Female speech|Child speech|Conversation|Laughter|Music|Musical instrument|Vehicle|Car|Engine|Motor vehicle|Aircraft|Helicopter|Train|Rail|Siren|Alarm|Telephone|Radio|Television|Gunshot|Machine gun|Synthesizer|Beep|Traffic|Motorcycle|Truck|Bus|Lawn mower|Chainsaw|Power tool|Drill|Camera|Computer|Typing|Vacuum|Hair dryer|Microwave'.split('|')
TITLES=r'truck|lorry|\bcar\b|\bbus\b|train|\btram|engine|motor|traffic|\bcity\b|street|airport|subway|barbie|\btv\b|radio|phone|computer|electr|industrial|factory|machine|concrete|parking|supermarket|temple|synth|loop|remix|fx\b|effect'     # nothing of our century, by its owner's own words
GADGET=['Zipper','reflex camera','Typewriter','Toothbrush','Cash register','Bicycle bell','Scissors']      # judge two thinks it is one of these: a player might too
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
def about(i,I): k=i.split('/')[-1][:-4]; return (I[k]['title'],I[k]['uploader'],'CC BY' if '/by/' in I[k]['license'] else 'CC0') if i.startswith('fsd50k/') else (i.split('/')[-1],i.split('/')[2 if 'kenney' not in i else -3],'CC0')
def picked(d,I):       # read and chosen by name, one at a time, before any sound is made
    ALL=[c['id'] for c in find.shelf()[0]]; o=[]
    for p in d['pick']:
        for i in ([f'fsd50k/{p}.wav'] if p.isdigit() else sorted(q for q in ALL if q.startswith('sfxlib/') and fnmatch.fnmatch(q,p))):
            if i.startswith('sfxlib/') or p in I and re.search('/zero/|/by/',I[p]['license']): o.append(i)
    return list(dict.fromkeys(o))
def pool(d,I,most=int(os.environ.get('MOST','28'))):
    L=[]
    for k,v in I.items():
        lic='cc0' if '/zero/' in v['license'] else 'by' if '/by/' in v['license'] else None
        if lic and (not d['labels'] or any(l in v['labels'] for l in d['labels'].split('|'))) and re.search(d['must'],v['title'],re.I) and not(d['never'] and re.search(d['never'],v['title'],re.I)) and not re.search(K.NOT if d.get('era') else K.NOT+'|'+TITLES,v['title'].lower()): L.append((lic=='by',hashlib.md5(k.encode()).hexdigest(),k,lic))
    L.sort(); per={}; o=[]
    for _,_,k,lic in L:       # no more than three from one recordist, or the batch all sounds like one afternoon
        u=I[k]['uploader']; per[u]=per.get(u,0)+1
        if per[u]<=3: o.append((k,lic))
    return o[:most]
def make(x,i,d,like):
    if d['loop']: y=K.bed(x,int(20*SR),np.random.default_rng(int(hashlib.md5(i.encode()).hexdigest()[:6],16))); return y/np.abs(y).max()*.8
    a,e,_=K.cut(i,like,*d['secs']); n=K.env(x,10); fl=np.percentile(n,8)/n.max(); y=K.hush(x) if fl>10**(-58/20) else x; n=K.env(y,10); p=int(a*100); q=min(len(n),max(p+1,int(e*100))); pk=n[p:q].max(); m=min(len(n),int((a+d['secs'][1])*100))
    if e-a<1.2:        # a blow: let it ring until it has truly gone, unless something else starts. Its low end hanging on is what makes it real, and a tight cut throws exactly that away
        while q<m and n[q]>pk*10**(-52/20) and n[q]<max(n[max(p,q-8):q].min()*2.2,pk*10**(-40/20)): q+=1
    y=y[max(0,int((a-.004)*SR)):int(q*.01*SR)].copy(); k=min(96,len(y)); y[:k]*=np.linspace(0,1,k); y=K.pitch(y,d['pitch']); y=K.ends(y/max(1e-6,np.abs(y).max()),min(.12,len(y)/SR*.25)); c=int(np.argmax(np.abs(y)>.02)); y=y[max(0,c-120):]; return y/np.abs(y).max()*.88
def mixed(d,I):        # real parts laid together, for what nobody has recorded. Take n: the nth of each ingredient
    o=[]
    for t in range(6):
        L=[]; ids=[]
        for q,(pick,like,lo,hi,at,db,st) in enumerate(d['mix']):
            P=picked(dict(pick=pick.split()),I); i=P[(t*(q+1))%len(P)]
            if not safe(i): break
            try: y=K.ends(K.pitch(K.clean(i,like,lo,hi)[0],st),.06)
            except Exception: break
            L.append((int(at*SR),y/np.abs(y).max()*10**(db/20))); ids.append(i)
        if len(L)<len(d['mix']): continue
        x=np.zeros(max(a+len(y) for a,y in L)+1200)
        for a,y in L: x[a:a+len(y)]+=y
        A=[about(i,I) for i in ids]; o.append(dict(i=' + '.join(ids),lic='CC BY' if any(a[2]=='CC BY' for a in A) else 'CC0',y=(x/np.abs(x).max()*.88).astype(np.float32),title='remix: '+' + '.join(a[0] for a in A),by=' + '.join(dict.fromkeys(a[1] for a in A))))
    return o
def run(name,only=()):
    t0=time.time(); sp=importlib.util.spec_from_file_location('b',K.HERE+f'batches/{name}.py'); B=importlib.util.module_from_spec(sp); sp.loader.exec_module(B); I=meta(); O=K.HERE+f'../sounds/{name}/'; part=os.environ.get('PART'); LIST=O+(f'part-{part}.json' if part else 'sounds.json'); os.makedirs(O,exist_ok=True); old=json.load(open(LIST)) if os.path.exists(LIST) else {}; done=set() if not old else {a['kind'] for a in old['sounds']}-set(only); ship=[a for a in old.get('sounds',[]) if a['kind'] in done]; why=dict(old.get('binned',{})); tried=old.get('tried',0); short={k:v for k,v in old.get('short',{}).items() if k in done}
    for q,(n,d) in enumerate(B.KINDS.items()):
        if n in done or part and q%2!=int(part): continue
        P=ids=picked(d,I) if 'pick' in d else [f'fsd50k/{k}.wav' for k,_ in pool(d,I)]
        with ThreadPoolExecutor(6) as ex: got=list(ex.map(safe,ids)) if ids else []
        X=[]; like=d['says']+' | people talking | music | traffic'
        for i,g in zip(ids,got):
            if not g: why['could not fetch']=why.get('could not fetch',0)+1; continue
            x=K.filt(K.raw(i),38); tried+=1
            if len(x)<SR*(d['secs'][0] if not d['loop'] else 4)*.9 or np.abs(x).max()<1e-3: why['too short']=why.get('too short',0)+1; continue
            try: y=make(x,i,d,like)
            except Exception as e: why['could not be cut']=why.get('could not be cut',0)+1; continue
            t,by,lic=about(i,I); X.append(dict(i=i,lic=lic,y=y.astype(np.float32),title=t,by=by))
        if 'mix' in d: X=mixed(d,I); P=X; tried+=len(X)
        if not X: short[n]=d['want']; print(f'{n:8} nothing usable'); continue
        V=np.concatenate([ear.hear([z['y'] for z in X[i:i+6]]) for i in range(0,len(X),6)]); G=V@V.T; W=ear.words(['the sound of '+d['says'],'people talking','music','traffic and engines','a synthetic computer sound'])
        E=dict(secs=d['secs'][1],loop=d['loop'],gaps_ok=1); sing=[Q.sing(z['y']) for z in X] if len(X)>4 else [0]*len(X)
        for i,z in enumerate(X):
            m,f=Q.faults(z['y'],E); f=[q for q in f if 'starts late' not in q]; two=Q.second(z['y']); oth=[j for j in range(len(X)) if j!=i and X[j]['by']!=z['by']] or [j for j in range(len(X)) if j!=i]; near=float(np.sort(G[i,oth])[-5:].mean()) if oth else 0; T=V[i]@W.T
            hit=sum(q for l,q in two.items() if any(w.lower() in l.lower() for w in d['hear'].split())); bad=[l for l,q in two.items() if q>.12 and l.split(',')[0] in (MODERN[:9] if d.get('era') else MODERN) and not any(w.lower() in l.lower() for w in d['hear'].split())]
            fool=[l for l,q in two.items() if (q>.12 and any(s in l for s in Q.SILLY+['Baby cry','Heart','Quack']) or q>.25 and any(s in l for s in GADGET)) and not any(w.lower() in l.lower() for w in d['hear'].split())]
            if fool: f.append('would raise a laugh, or is a gadget: '+fool[0])
            if bad: f.append('modern or human: '+bad[0])
            if 'Engine' in d['hear']: T[3]=-1
            if T[0]<T[1:].max(): f.append('sounds more like '+['talk','music','traffic','a computer'][int(T[1:].argmax())])
            if d['hear']!='*' and hit<.05: f.append('judge two hears no '+n+': '+next(iter(two)))
            if m.get('floor_db',-99)>-14 and not d['loop']: f.append('buried in noise')
            z.update(near=near,hit=hit,faults=f,text=float(T[0]),sing=sing[i],m=m)
        nr=np.array([z['near'] for z in X]); lo=np.percentile(nr,25)
        for z in X:
            if z['near']<lo and not z['faults']: z['faults'].append('least like the other real ones')
            for q in z['faults'][:1]: w=q.split(' (')[0].split(':')[0]; why[w]=why.get(w,0)+1
        ok=sorted([z for z in X if not z['faults']],key=lambda z:-(z['near']+.15*min(1,z['hit'])+.3*z['text']-(.02 if z['lic']=='CC BY' else 0))); keep=[]
        for z in ok:
            if len(keep)<d['want'] and z['by'] not in [q['by'] for q in keep]: keep.append(z)
        for z in ok:       # a second from the same hand only if we must, and only if it differs
            if len(keep)<d['want'] and all(z is not q for q in keep): keep.append(z)
        if len(keep)<d['want']: short[n]=d['want']-len(keep)
        for j,z in enumerate(keep):
            f=f'{n}-{j+1}.mp3'; sf.write(f'/tmp/b{os.getpid()}.wav',z['y'],SR); subprocess.run(['ffmpeg','-y','-v','error','-i',f'/tmp/b{os.getpid()}.wav','-b:a','128k',O+f],check=True); ship.append(dict(id=f'{n}-{j+1}',kind=n,says=d['says'],file=f,loop=bool(d['loop']),seconds=round(len(z['y'])/SR,1),db_at_1m=d['db'],heard_at=d['at'],semitones=0 if d['loop'] else d['pitch'],near=round(z['near'],3),judge_two=round(z['hit'],2),made_from=z['i'],title=z['title'],by=z['by'],licence=z['lic'],matt='not heard'))
        print(f"{n:8} {len(P):3} found {len(X):3} usable {len(ok):3} clean -> {len(keep)} of {d['want']}: "+'; '.join(z['title'][:34] for z in keep)+f'  [{round(time.time()-t0)} s]',flush=True)
        if len(keep)<d['want']: print('         lost: '+'; '.join(z['title'][:24]+' ('+z['faults'][0][:44]+')' for z in X if z['faults'])[:700],flush=True)
        json.dump(dict(batch=name,status='waiting for the sample to be heard',tried=tried,shipped=len(ship),short=short,binned=dict(sorted(why.items(),key=lambda a:-a[1])),sounds=ship),open(LIST,'w'),indent=1,ensure_ascii=False)
    if not part: [os.remove(O+f) for f in os.listdir(O) if f.endswith('.mp3') and f not in {a['file'] for a in ship}]      # nothing unlisted is left lying about
    print('\ntried',tried,'shipped',len(ship),'short',short,'\nbinned for',why)
def join(name):
    O=K.HERE+f'../sounds/{name}/'; L=[O+f for f in('sounds.json','part-0.json','part-1.json') if os.path.exists(O+f)]; D=[json.load(open(p)) for p in L]; S={}
    for d in D:
        for a in d['sounds']: S[a['id']]=a
    b={}; [b.__setitem__(k,b.get(k,0)+v) for d in D for k,v in d['binned'].items()]; json.dump(dict(D[0],tried=sum(d['tried'] for d in D),shipped=len(S),short={k:v for d in D for k,v in d['short'].items()},binned=dict(sorted(b.items(),key=lambda a:-a[1])),sounds=list(S.values())),open(O+'sounds.json','w'),indent=1,ensure_ascii=False); [os.remove(p) for p in L if 'part-' in p]
if __name__=='__main__': join(sys.argv[2]) if sys.argv[1]=='join' else run(sys.argv[1],sys.argv[2:])
