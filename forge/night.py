"""Works through the scans and variants in forge/queue.json with nobody watching. Each job runs on its own, so one bad one cannot stop the rest.
python3 forge/night.py [--minutes 60] [--only scans|variants] [--max 20]"""
import sys,os,json,subprocess,time,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; os.chdir(R); a=sys.argv[1:]; o=lambda k,d:a[a.index(k)+1] if k in a else d; end=time.time()+60*float(o('--minutes',60)); mx=int(o('--max',999)); only=o('--only',None); n=0; log=[]
def sh(c,t):
    p=subprocess.run(['timeout',str(t)]+c,capture_output=True,text=True); L=[l for l in (p.stdout+p.stderr).split('\n') if l.strip() and 'INFO' not in l and 'Warn' not in l]; return p.returncode,L
for part in('scans','variants'):
    if only and only!=part: continue
    k=0
    while time.time()<end and n<mx:
        Q=json.load(open('forge/queue.json')); J=next((j for j in Q[part] if j['state']=='waiting'),None)
        if not J: break
        t=time.time(); had=set(glob.glob('things/*/asset.json'))
        if J['do']=='bring': c=['python3','forge/bring.py',J['asset'],J['id'],'--pc',str(J.get('pc',9000)),'--matter',J.get('matter','timber')]+(['--split'] if J.get('split') else [])+(['--soft'] if J.get('soft') else [])
        else: c=['python3','forge/structure.py',J['recipe'],J['id'],str(J['seed'])]+[f'{x}={y}' for x,y in J['options'].items()]
        rc,L=sh(c,900); new=sorted(x.split('/')[1] for x in set(glob.glob('things/*/asset.json'))-had); 
        if rc==0 and not new and os.path.exists(f"things/{J['id']}/asset.json"): new=[J['id']]      # built before, but never finished off
        ok=rc==0 and new
        if ok:
            rc2,L2=sh(['python3','forge/picture.py']+new,900); bad=[f"{i}: {json.load(open(f'things/{i}/asset.json')).get('faults')}" for i in new if json.load(open(f'things/{i}/asset.json')).get('faults')]; nop=[i for i in new if not os.path.exists(f'cards/pics/asset-{i}.jpg')]; J['state']='done'; J['made']=new; J['note']='; '.join(bad+[f'no picture of {i}' for i in nop])
        else: J['state']='failed'; J['note']=(L or ['nothing said'])[-1][:200]
        json.dump(Q,open('forge/queue.json','w'),indent=1,ensure_ascii=False); n+=1; s=f"{J['state']:6} {J['id']:22} {len(new)} made in {round(time.time()-t)} s  {J.get('note','')}"; log.append(s); print(s,flush=True)
subprocess.run(['python3','forge/cards.py']); subprocess.run(['python3','forge/find.py','--build','ours'],stderr=subprocess.DEVNULL); Q=json.load(open('forge/queue.json')); print(n,'jobs. Left:',{k:sum(j['state']=='waiting' for j in Q[k]) for k in('recipes','scans','variants')})
