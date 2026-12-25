"""When something low in the pyramid changes, everything above it is built again from its own recipe, seed and options.
python3 forge/again.py room furniture        those recipes        python3 forge/again.py all
python3 forge/again.py --id chair-house-a      python3 forge/again.py --uses part/wheel-spoked"""
import sys,os,json,glob,subprocess; from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; a=sys.argv[1:]; J=[]
for f in sorted(glob.glob(R+'things/*/asset.json')):
    d=json.load(open(f))
    if d.get('kind')=='structure' and d.get('recipe') and ((a[0]=='--id' and d['id'] in a[1:]) or (a[0]=='--uses' and set(a[1:])&set(d.get('uses',[]))) or a[0]=='all' or d['recipe'] in a): J.append((f,d))
def one(j):
    f,d=j; r=subprocess.run([sys.executable,R+'forge/structure.py',d['recipe'],d['id'],str(d['seed'])]+[f'{k}={v}' for k,v in d['options'].items()],capture_output=True,text=True,cwd=R); n=json.load(open(f)); bad=r.returncode or n['faults']
    for k,v in d.items():
        if k not in n and k!='hooks': n[k]=v
    if not bad and d.get('state','needs a look')!='needs a look': n['state']=d['state']
    json.dump(n,open(f,'w'),indent=1); return d['id'],d['tiers']['pc']['triangles'],n['tiers']['pc']['triangles'],n['tiers']['headset']['triangles'],n.get('hit_strays_mm'),n['faults'],r.stderr[-400:] if r.returncode else ''
B=[]
for i,o,n,h,s,bad,e in ThreadPoolExecutor(os.cpu_count()).map(one,J):
    if bad or e: B.append(i)
    print(f'{i:22} {o:>7} -> {n:>7} pc {h:>6} headset  strays {(s or {}).get("most")}',bad or '',e,flush=True)
print(len(J),'built again.',('Need a look: '+', '.join(B)) if B else 'All sound.')
