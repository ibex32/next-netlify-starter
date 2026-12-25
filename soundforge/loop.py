"""Make, judge, mend, again.  python3 soundforge/loop.py [names] [--rounds 6]
Judge one steers the search. The verdict needs judge two and the measurements as well. Every rejection is written to log.jsonl with its reason."""
import sys,os,json,time,copy,importlib.util,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear,forge as K,critic as Q,space as S
def events(f='gatehouse'): s=importlib.util.spec_from_file_location('ev',K.HERE+f'events/{f}.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.EVENTS
def used(P): return tuple(i for v in P.values() if isinstance(v,dict) and not v.get('off') for i in v.get('ids',[]))
def log(**k): open(K.WORK+f'log-{os.getpid()}.jsonl','a').write(json.dumps(k,ensure_ascii=False)+'\n')
def mark(name,E,P,takes=(0,1)): return float(np.mean([Q.steer(K.build(name,E,P,t),name,E)[0] for t in takes]))
WIDE={}
def search(name,E,P,pools,deep=10):
    """Start from the best real recording of the heart of the thing. Then add: another layer stays only if judge one hears it help."""
    T=(0,) if E.get('loop') else (0,1); L=E['layers']; M=pools.setdefault('_m',{}); n=0; core=[k for k in L if k in E['core']]
    for k in L:
        if k not in core: P[k]['off']=1
        elif 'pitch' in L[k] and not L[k].get('bed'): P[k]['pitch']=P[k].get('pitch',0)-L[k]['pitch']      # begin at its natural pitch
    best=mark(name,E,P,T)
    def pick(k,deep,need=.003):
        nonlocal best,P,n
        for a in pools[k][:deep]:
            tr=copy.deepcopy(P); tr[k]['ids']=[a]; tr[k].pop('off',None); m=mark(name,E,tr,T); n+=1; M[(k,a)]=m
            if m>best+need: best,P=m,tr
    for k in sorted(core,key=lambda k:-L[k]['db']):
        if pools.get(k): pick(k,deep+4)
    for k in core:                 # a gate is bigger than a door: go lower while it costs next to nothing
        if not pools.get(k) or L[k].get('bed'): continue
        for d in(-1.5,-3,-4.5):
            tr=copy.deepcopy(P); tr[k]['pitch']=-L[k]['pitch']+d; m=mark(name,E,tr,T); n+=1
            if m>best-.012: P=tr; best=max(best,m) if m>best else m
            else: break
    for k in sorted((k for k in L if k not in core),key=lambda k:-L[k]['db']):
        if pools.get(k): pick(k,5,.0)
        else:
            for d in(0,-5):
                tr=copy.deepcopy(P); tr[k].pop('off',None); tr[k]['db']=d; m=mark(name,E,tr,T); n+=1
                if m>best-.004: best,P=m,tr; break
    for k in L:
        if P[k].get('off') or k in core[:1]: continue
        for d in(-4,3):
            tr=copy.deepcopy(P); tr[k]['db']=tr[k].get('db',0)+d; m=mark(name,E,tr,T); n+=1
            if m>best+.004: best,P=m,tr
    if not E.get('loop'):
        for k in L:
            if not pools.get(k) or P[k].get('off'): continue
            z=sorted(((m,a) for (kk,a),m in M.items() if kk==k and a not in P[k]['ids']),reverse=True); top=max([m for m,_ in z]+[M.get((k,P[k]['ids'][0]),0)])
            P[k]['ids']=[P[k]['ids'][0]]+[a for m,a in z if m>top-.03-.04*WIDE.get(name,0)][:2]
    return P,best,n
def curate(name,E,P,N,u,tries=16):
    """Sixteen takes; the editor keeps the best few that have nothing wrong with them and do not resemble one another."""
    if N==1: return [K.build(name,E,P,0)]
    z=[]
    for t in range(tries):
        x=K.build(name,E,P,t); v=Q.judge([x],name,E,u)['takes'][0]; z.append((len(v['faults']),-v['score'],t,x,np.maximum(Q.shapeof(x),-60).ravel()))
    z.sort(key=lambda a:a[:3]); keep=[z[0]]; lim=.94 if E['secs']<1 else .88
    for a in z[1:]:
        if len(keep)<N and all(np.corrcoef(a[4],b[4])[0,1]<lim for b in keep): keep.append(a)
    good=[a for a in keep if a[0]==0]
    if len(good)>=(2 if E['secs']>2 else 3): keep=good           # fewer that differ beat four with a twin
    for a in z:
        if len(keep)<(N if len(good)<(2 if E['secs']>2 else 3) else 0) and a[2] not in [b[2] for b in keep]: keep.append(a)
    P['_takes']=[a[2] for a in keep]; print(f"           {sum(a[0]==0 for a in z)} of {tries} takes clean",flush=True); return [a[3] for a in keep]
def final(name,E,P,t=0): return K.build(name,E,P,P['_takes'][t] if '_takes' in P else t)
def mend(name,E,P,V,ban,pools):
    """turn each complaint into one change"""
    did=[]; F=' ; '.join([f for t in V['takes'] for f in t['faults']]+V['together']); eq=P.setdefault('_eq',{}); main=[k for k,l in E['layers'].items() if l['db']>=-6 and pools.get(k)]
    for w,b,g in(('boomy','low',-3.5),('muddy','mud',-3),('boxy','box',-3),('harsh','harsh',-3),('hissy','air',-4),('thin','mud',3),('dull','harsh',2.5),('no air','air',3)):
        if w+' (' in F or w+' ' in F and w in('thin','dull','no air'): eq[b]=float(np.clip(eq.get(b,0)+g,-10,8)); did.append(f'{b} {g:+}')
    alone=lambda k,i: K.pitch(K.clean(i,E['layers'][k]['find'],*E['layers'][k]['len'])[0],E['layers'][k].get('pitch',0)+P[k].get('pitch',0))
    every=[(k,i) for k in E['layers'] if pools.get(k) and not E['layers'][k].get('bed') and not P[k].get('off') for i in P[k]['ids']]
    if 'second judge' in F:     # it may veto an ingredient, never choose one
        z=[]
        for k,i in every: t=Q.second(alone(k,i)); z.append((sum(q for w,q in t.items() if any(w.startswith(v) for v in Q.WRONG))*(1 if 'hears' in F else .5)*K.db(E['layers'][k]['db']/2)-Q.expect(t,name)*(.3 if E['layers'][k]['db']>=-6 else 0),k,i))
        if z: s,k,i=max(z); ban.add(i); did.append(f'second judge vetoes {i} in {k}')
    if 'weaker than' in F or 'wrong thing' in F or 'real recordings' in F or 'worse than its best' in F:
        z=[(Q.steer(alone(k,i),name,E)[0],k,i) for k,i in every if k in main and i not in ban]
        if z: s,k,i=min(z); ban.add(i); did.append(f'banned {i} from {k}: least like it')
    if 'sings' in F:
        z=[(Q.sing(K.pitch(K.clean(i,E['layers'][k]['find'],*E['layers'][k]['len'])[0],E['layers'][k].get('pitch',0))),k,i) for k in E['layers'] if pools.get(k) and not E['layers'][k].get('bed') for i in P[k]['ids']]
        if z: s,k,i=max(z); ban.add(i); did.append(f'banned {i} from {k}: it sings ({s:.2f})')
    if 'worse than its best' in F:
        for k,l in E['layers'].items():
            if l['db']<-6: P[k]['db']=P[k].get('db',0)-0
        did.append('small layers 3 dB lower')
    if 'nearly the same' in F: WIDE[name]=WIDE.get(name,0)+1; did.append('wider choice of recordings')
    if 'clicks' in F or 'cut off' in F or 'loop shows' in F: P['_seed']=P.get('_seed',0)+1; did.append('new dice')
    return P,ban,did or ['new dice']
def run(name,E,rounds=6):
    t0=time.time(); W=K.WORK+name+'/'; os.makedirs(W,exist_ok=True); ban=set(); best=None; hist=[]; eq={}; sd=0
    st=W+'plan.json'
    if os.path.exists(st): old=json.load(open(st)); ban=set(old.get('ban',[])[-6:]); best=(old['key'],old['plan'],old['verdict']) if 'key' in old else None; sd=old.get('seed',0)+10
    for r in range(rounds):
        taken=set(); pools={}
        for k,l in E['layers'].items():
            if 'find' in l and l['find'] and not l.get('model'):
                pools[k]=K.choose(l,(),14,ban)[:12]
                
        P={k:dict(ids=pools[k][:1]) if k in pools else {} for k in E['layers']}; P['_eq']=dict(eq); P['_seed']=sd+r
        P,m,n=search(name,E,P,pools); N=1 if E.get('loop') else E.get('takes',4); u=used(P); Q._r.pop(name,None); xs=curate(name,E,P,N,u)
        single=max(Q.steer(K.clean(i,E['layers'][k]['find'],*E['layers'][k]['len'])[0] if not E['layers'][k].get('bed') else K.raw_bed(i)[:K.SR*10],name,E,u)[0] for k in pools if k[0]!='_' and E['layers'][k]['db']>=-6 for i in P[k]['ids'])
        V=Q.judge(xs,name,E,u,single); key=[-V['n_faults']/len(xs),V['score']]; why=sorted({f.split(' (')[0] for t in V['takes'] for f in t['faults']}|{f.split(' (')[0] for f in V['together']})
        log(name=name,round=r,ok=V['ok'],score=V['score'],best_single=round(single,3),faults=[t['faults'] for t in V['takes']],together=V['together'],sources={k:P[k]['ids'] for k in pools if k[0]!='_'},tries=n)
        print(f"{name:10} round {r}: {'PASS' if V['ok'] else 'rejected'}  score {V['score']}  single {single:.3f}  faults {V['n_faults']} in {len(xs)} takes  {why}  [{round(time.time()-t0)} s]",flush=True)
        if best is None or key>best[0]: best=(key,copy.deepcopy(P),V); json.dump(dict(plan=P,verdict=V,key=key,real=round(float(np.median(Q.refs(name,E,u)['S'])),2),ban=sorted(ban),seed=sd+r,single=single),open(st,'w'),indent=1,ensure_ascii=False)
        if V['ok']: break
        P,ban,did=mend(name,E,P,V,ban,pools); eq=P['_eq']; print('           mend:',did,flush=True); log(name=name,round=r,mend=did); Q._r.pop(name,None)
    return best
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--') and not x.isdigit()]; R=int(sys.argv[sys.argv.index('--rounds')+1]) if '--rounds' in sys.argv else 6; EV=events(); os.makedirs(K.WORK,exist_ok=True)
    for go in range(int(os.environ.get('PASSES','1'))):
        for n in a or EV:
            p=K.WORK+n+'/plan.json'
            if os.path.exists(p) and json.load(open(p))['verdict']['ok']: continue
            try: run(n,EV[n],R)
            except Exception as e: import traceback; traceback.print_exc(); print(n,'broke:',e,flush=True)
    print('finished',flush=True)
