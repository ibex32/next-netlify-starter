"""Writes every stage of every sound as small MP3s, with the verdicts, for the listening page.  python3 soundforge/export.py <out>"""
import sys,os,json,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import forge as K,space as S,loop,scene,find as FD
SR=48000; O=sys.argv[1].rstrip('/')+'/'; os.makedirs(O+'a',exist_ok=True); E=loop.events(); SAY={c['id']:c for c in FD.shelf()[0]}; D=[]
def out(name,y,level=True,kb=112):
    y=np.asarray(y,np.float32)
    if level: y=y/max(1e-6,np.abs(y).max())*.86
    ch=1 if y.ndim==1 else 2; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac',str(ch),'-i','-','-codec:a','libmp3lame','-b:a',f'{kb}k',O+f'a/{name}.mp3'],input=y.tobytes(),check=True)
    m=np.abs(y if ch==1 else y.mean(1)); k=90; h=max(1,len(m)//k); p=np.sqrt((m[:h*k].reshape(-1,h)**2).mean(1)) if len(m)>=k else m; return dict(f=f'a/{name}.mp3',s=round(len(y)/SR,2),p=[int(v) for v in np.clip(p/max(p.max(),1e-6),0,1)**.6*99])
for n,e in E.items():
    if n in('chain','gate-shut','step'): continue
    if not os.path.exists(K.plan_of(n)): continue
    J=json.load(open(K.plan_of(n))); P=J['plan']; V=J['verdict']; N=len(P.get('_takes',[0])); lays=e['layers']; bed=bool(e.get('loop')); d=dict(id=n,says=e['says'],spl=e['spl'],ok=V['ok'],score=V['score'],single=round(J.get('single',0),2),real=J.get('real'),faults=sorted({f for t in V['takes'] for f in t['faults']}|set(V['together'])))
    keep={}; first=K.build(n,e,P,P.get('_takes',[0])[0],keep); d['takes']=[out(f'{n}-take{t+1}',(first if t==0 else loop.final(n,e,P,t))[:SR*(20 if bed else 99)]) for t in range(N)]; d['reach']=S.reach(first,e['spl'],25.); d['reach40']=S.reach(first,e['spl'],40.)
    d['layers']=[]
    for k,l in lays.items():
        if P.get(k,{}).get('off'): continue
        r=dict(name=k,db=l['db']+P.get(k,{}).get('db',0),pitch=round(l.get('pitch',0)+P.get(k,{}).get('pitch',0),1)); ids=P.get(k,{}).get('ids')
        if ids:
            i=ids[0]; c=SAY[i]; r.update(src=i,title=(c.get('says','').split(' | ')[0] or os.path.basename(i)),by=c.get('by',''),find=l['find'].split(' | ')[0]); x=K.raw(i)
            if bed: r['found']=out(f'{n}-{k}-1',x[:SR*10]); r['clean']=out(f'{n}-{k}-2',K.raw_bed(i)[:SR*10])
            else: a,b,_=K.cut(i,l['find'],*l['len']); r['found']=out(f'{n}-{k}-1',x[int(max(0,a-1.)*SR):int((min(b,a+6)+1.)*SR)]); r['clean']=out(f'{n}-{k}-2',K.clean(i,l['find'],*l['len'])[0])
        else: r.update(title='worked out from the gate itself' if l.get('model') else '',made=l.get('model'))
        r['shaped']=out(f'{n}-{k}-3',keep[k][:SR*10]); d['layers'].append(r)
    if not bed:
        at=scene.AT.get(n,(0,0,3.95)); st='struck' if e.get('path')=='struck' and n!='lean' else None; y,L=scene.heard(first,e['spl'],at,shut=st); d['placed']=out(f'{n}-placed',y); d['near_db']=round(L)
        d['far']=[]
        for m in(10,40,120): y,L=scene.heard(first,e['spl'],(0,0,1.5),lis=(0,-m,1.65)); d['far'].append(dict(m=m,db=round(L),**out(f'{n}-{m}m',y*10**((-L+62+(L-62)*.6)/20)/10**(92/20),level=False)))
    if n=='gate-open': d['ear']='in the scene'
    D.append(d); print(n,d['ok'],d['reach'],d['reach40'],flush=True)
PARTS={'step':[('dock walk','fsd50k/275252.wav')],'gate-shut':[('swing','fsd50k/273466.wav'),('slam','fsd50k/110104.wav')],'chain-open':[('old chain','fsd50k/135448.wav'),('drop','fsd50k/386213.wav')],'chain-shut':[('rattle','fsd50k/189224.wav'),('links',json.load(open(K.HERE+'plans/chain.json'))['plan']['links']['ids'][0])]}
for n,says,fits in(('gate-shut','Both leaves swung to and meeting','in the scene'),('step','Boots on the boards overhead, ten steps of one real walk','for the patrol'),('chain-open','A chain hauled as the gate swings open','for a gate opening'),('chain-shut','A chain run through and let fall as the gate closes','for a gate closing')):
    T=[scene.dry(n,E,t) for t in range({'chain-shut':1,'step':10}.get(n,3))]; e=scene.KEPT[n]; d=dict(id=n,says=says,spl=e,ok=True,ear=fits,score=0,faults=[],takes=[out(f'{n}-take{i+1}',x) for i,x in enumerate(T)],reach=S.reach(T[0],e,25.),reach40=S.reach(T[0],e,40.),layers=[])
    y,L=scene.heard(T[0],e,scene.AT.get(n,(0,0,3.95))); d['placed']=out(f'{n}-placed',y); d['far']=[]
    for m in(10,40,120): y,L=scene.heard(T[0],e,(0,0,1.5),lis=(0,-m,1.65)); d['far'].append(dict(m=m,db=round(L),**out(f'{n}-{m}m',y*10**((-L+62+(L-62)*.6)/20)/10**(92/20),level=False)))
    for k,i in PARTS[n]: c=SAY[i]; x=K.raw(i)[:SR*6]; d['layers'].append(dict(name=k,src=i,title=c.get('says','').split(' | ')[0],by=c.get('by',''),find='a heavy chain' if 'chain' in n else 'boots on wood' if n=='step' else 'a massive wooden door',found=out(f'{n}-{k.replace(" ","")}-1',x),clean=out(f'{n}-{k.replace(" ","")}-2',K.filt(x,60)),shaped=out(f'{n}-{k.replace(" ","")}-3',K.pitch(K.filt(x,60),-2))))
    D.append(d)
M,C=scene.night(E); N=out('night',M,kb=160); json.dump(dict(sounds=D,night=dict(**N,cues=C)),open(O+'data.json','w'),ensure_ascii=False,separators=(',',':')); print('night',N['s'])
