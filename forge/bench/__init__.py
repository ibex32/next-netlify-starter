"""The bench: the part layer of the pyramid (see PYRAMID.md). Anything two recipes need is made here, once, and every recipe borrows it.
A part is a function whose first argument is the piece being built:   from forge.bench.wright import wheel;  wheel(s,(x,y,R),R,(1,0,0))
To add one: write it in the module it belongs to, put @part(...) above it, give it a `job` nothing else does, and add a line to samples.py so it can be tried on its own.
Directions (out, X, Y, Z) are Vectors: V3((0,-1,0)). A wall is a function P(x,z,d) giving a point x along, z up and d out. python3 forge.py parts lists them.
job is what it is for. If the job is already taken, improve that part or give it an option: do not make a second."""
import functools,inspect
from forge.structure import *
PARTS={}
nz=lambda *p:noise.noise(V3(p)); pick=lambda r,a:a[int(r.random()*len(a))%len(a)]; u=lambda r,a,b,q=2:round(float(a+(b-a)*r.random()),q)
near=lambda s:s.full and getattr(s,'lod',1)<=1.01      # close enough to count the stones: PC, and what a headset shows when you walk up
fine=lambda s,k:max(5,round(k*(1.9 if s.pc else 1.3 if s.full and getattr(s,'lod',1)<1.3 else 1 if s.full else .5)))      # how many sides a round thing gets
ALIAS={'stone/rubble':'stone/hewn','stone/rubble-dark':'stone/face','iron/tin':'iron/steel','iron/burnt':'iron/rust','iron/wire':'iron/rust','iron/feld':'iron/forged','stone/granite':'stone/hewn','iron/gun':'iron/forged','iron/hat':'iron/olive','cloth/oil':'cloth/waxed','cloth/chute':'cloth/sail','cloth/cord':'cloth/sack','cloth/belt':'cloth/sack','cloth/blood':'cloth/wool','paper/card':'cloth/sack','paper/white':'cloth/sail','rubber/tyre':'mud/trench','leather/boot':'timber/walnut','glow/ember':'glass/lit','glass/plasma':'glass/lit','glass/ice':'snow/fresh'}
def shelve(s,only=None):
    """a game that tints one sheet can tell tin from steel. The shelf gives each its nearest surface"""
    if getattr(s,'game',0): return
    for a in [m for m in s.g if m in ALIAS and (only is None or m in only)]:
        G=s.g.pop(a); H=s.g.setdefault(ALIAS[a],dict(V=[],F=[],U=[],R=[],M=[],D=[],A=[],N=[])); b=len(H['V']); H['F']+=[tuple(b+i for i in f) for f in G['F']]; [H[k].extend(G[k]) for k in 'VURMDAN']
def part(id,job,name,says,aka=(),tags=(),second=''):
    """puts a function on the bench. second: why there is another part for the same job, if there really must be"""
    def on(f):
        took=[p['id'] for p in PARTS.values() if p['job']==job and p['id']!=id]
        if took and not second: raise ValueError(f'part {id}: {took[0]} already does "{job}". Improve that one, or say why there must be a second')
        PARTS[id]=dict(id=id,job=job,name=name,says=says,aka=list(aka),tags=list(tags),second=second,fn=f.__name__,module=f.__module__,call=f"from {f.__module__} import {f.__name__};  {f.__name__}{inspect.signature(f)}"); return mark('part/'+id,f)
    return on
def everything():
    """every part there is"""
    import importlib,glob,os
    for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/*.py')):
        n=os.path.basename(f)[:-3]; n!='__init__' and importlib.import_module('forge.bench.'+n)
    return PARTS
