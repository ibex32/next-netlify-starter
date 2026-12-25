"""Finds recordings by meaning.  python3 soundforge/find.py "phrase" [n]   Score is how far above the crowd it stands: 3 or more is a real match."""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear
H=os.path.dirname(os.path.abspath(__file__))+'/index/'; _s=None
def shelf():
    global _s
    if _s is None: C=json.load(open(H+'shelf.json')); v=np.fromfile(H+'shelf.vec',np.int8).reshape(len(C),-1).astype(np.float32); _s=(C,v/np.linalg.norm(v,axis=1,keepdims=True))
    return _s
def find(q,n=8,secs=(0,99)):
    """q: a phrase, or 'phrase | not this | nor this'"""
    C,V=shelf(); p=[t.strip() for t in q.split('|')]; W=ear.words(['the sound of '+t for t in p]); S=V@W.T; S=(S-S.mean(0))/S.std(0); s=S[:,0]-.35*(np.clip(S[:,1:],0,9).max(1) if len(p)>1 else 0)
    STOP=set('a an the of on in and or its it by with against old heavy big huge slow slowly single one sound dull thick'.split()); w=[t[:5] for t in __import__('re').findall('[a-z]+',p[0].lower()) if t not in STOP]
    s=s+np.array([min(1.6,.55*sum(t in (c.get('says','')+' '+c['id']).lower() for t in w)) for c in C])     # what its owner called it counts too
    return [(round(float(s[i]),2),C[i]) for i in np.argsort(-s) if secs[0]<=C[i]['seconds']<=secs[1]][:n]
if __name__=='__main__':
    for q in sys.argv[1:]:
        print('\n#',q)
        for s,c in find(q,9): print(f"  {s:5.2f} {c['seconds']:6.2f}s  {c['low']:>5}-{c['mid']}-{c['high']:<6} floor {c['floor_db']:<6} {c['id']}")
