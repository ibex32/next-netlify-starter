"""Writes props.json: one light file with everything the set designer and the anvil need to know about each asset. python3 forge/props.py"""
import json,glob,struct,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; L={a['id']:a for a in json.load(open(R+'assets.json'))}; O={}
def box(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); P=[j['accessors'][p['attributes']['POSITION']] for m in j['meshes'] for p in m['primitives']]; return [round(min(a['min'][i] for a in P),3) for i in range(3)]+[round(max(a['max'][i] for a in P),3) for i in range(3)]
for f in sorted(glob.glob(R+'things/*/asset.json')):
    A=json.load(open(f)); i=A['id']
    if i not in L: continue
    o=dict(kind=A['kind'],box=box(R+f'things/{i}/pc.glb'),name=L[i]['name'],tags=L[i]['tags'],says=L[i]['says'],t={k:v['triangles'] for k,v in A['tiers'].items()})
    for k in('matter','materials','grit','pictures','soft','tops','hooks','flames','room','hit_strays_mm','recipe','seed','options','faults','smoke','lit','uses','shared'):
        if A.get(k): o[k]=A[k]
    O[i]=o
json.dump(O,open(R+'props.json','w'),separators=(',',':'),ensure_ascii=False); print(len(O),'props',os.path.getsize(R+'props.json')//1024,'KB')
