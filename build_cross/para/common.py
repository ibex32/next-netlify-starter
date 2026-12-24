import sys,os; sys.path.insert(0,'/home/claude/trench/sol')
from body import *      # V (metres, y up), W, HEAD, BN ...
import numpy as np
OUT='/home/claude/trench/para/w/'; os.makedirs(OUT,exist_ok=True)
QUADS={}; QT={}; g_=None; TC=[]
for l in open(MH+'3dobjs/base.obj'):
    s=l.split()
    if not s: continue
    if s[0]=='g': g_=s[1]
    elif s[0]=='vt': TC.append((float(s[1]),float(s[2])))
    elif s[0]=='f': QUADS.setdefault(g_,[]).append([int(w.split('/')[0])-1 for w in s[1:]]); QT.setdefault(g_,[]).append([int(w.split('/')[1])-1 for w in s[1:]])
TC=np.array(TC); QUADS={k:np.array(v) for k,v in QUADS.items()}; QT={k:np.array(v) for k,v in QT.items()}
_z=np.load('/home/claude/dl/mhw/makehuman/data/targets.npz')
def target(name):
    k='targets/'+name; f=[x for x in (k,'data/'+k) if x+'.index' in _z.files]
    if not f: raise KeyError(name)
    return _z[f[0]+'.index'],_z[f[0]+'.vector']*(1e-3 if np.abs(_z[f[0]+'.vector']).max()>50 else 1)*.1
def shape(**kw): pass
def sub(P,Q):
    u,i=np.unique(Q,return_inverse=True); return P[u],i.reshape(Q.shape),u
