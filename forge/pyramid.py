"""Keeps the pyramid honest (PYRAMID.md). Matt, 25 December 2026: he wants volume, and hybrids come from recipes that make their own version of something shared.
  python3 forge/pyramid.py                  what breaks it: run by forge.py check
  python3 forge/pyramid.py wall-field-a     one or more assets: which layers built them
  python3 forge/pyramid.py --parts [word]   everything on the bench, by the job it does
  python3 forge/pyramid.py --try            builds every part on its own, in every version
  python3 forge/pyramid.py --fill [recipe]  works out what each asset uses again, without touching its shape. Do this after renaming or moving a part
Three rules. A recipe never borrows from another recipe: what two need goes on the bench. A recipe never makes its own version of something on the bench.
And most of what somebody made (stone, timber, roof, iron, plaster, clay, rope, cloth, by area) comes from forms and parts."""
import sys,os,ast,json,glob,re; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path[:0]=[R,R+'forge']
F=R+'forge/pyramid.json'; LAW=json.load(open(F)) if os.path.exists(F) else dict(shared_least=60,not_parts={},owed={})
STOP={'a','an','the','of','with','and','to','in','on','or','any','that','it','one','some','from','under','over','for','at','by','up','down'}
toks=lambda t:{re.sub(r'(?<=[a-z]{3})s$','',w) for w in re.findall(r'[a-z]+',t.lower())}-STOP
def recipes():
    """breaks in how recipes are written: (key, what is wrong)"""
    from forge.bench import everything
    P=everything(); W={}
    for p in P.values():
        for w in toks(p['fn'])|toks(p['id'].split('-')[0])|{x for a in p['aka'] if ' ' not in a for x in toks(a)}: W.setdefault(w,[]).append(p['id'])
    for f in sorted(glob.glob(R+'forge/assets/*.py')):
        n=os.path.basename(f)[:-3]
        if n in('__init__','field_car'): continue      # the field car has its own older bench: parts.py
        T=ast.parse(open(f).read())
        for x in ast.walk(T):
            if isinstance(x,ast.ImportFrom) and (x.module or '').startswith('forge.assets.'): yield f"{n} <- {x.module.split('.')[-1]}",'borrows from another recipe. Move what it needs to forge/bench/'
        for x in T.body:
            if isinstance(x,ast.FunctionDef) and not x.name.startswith('_') and x.name not in('life','build'):
                h=sorted({i for w in toks(x.name.replace('_',' ')) for i in W.get(w,[])})
                if h: yield f'{n}.{x.name}',f"looks like its own version of {' or '.join('part/'+i for i in h[:4])}. Use that, or improve it"
def judge(A):
    """what is wrong with one built asset"""
    if A.get('kind')!='structure' or A.get('soft'): return None      # what bends and grows is let off
    if 'uses' not in A: return 'does not say what it uses: build it again, or run --fill'
    if A.get('shared') is not None and A['shared']<LAW['shared_least']: return f"only {A['shared']}% of what is made in it comes from forms and parts, at least {LAW['shared_least']}%"
def main(a):
    owe='--owe' in a; ids=[x for x in a if x[:2]!='--']; things={json.load(open(f))['id']:json.load(open(f)) for f in sorted(glob.glob(R+'things/*/asset.json'))}
    if ids:
        for i in ids: A=things[i]; print(i,'shared',A.get('shared'),'%'); print('   matter ',', '.join(A['matter']) if isinstance(A['matter'],list) else A['matter']); [print(f'   {l:7}',', '.join(u.split('/',1)[1] for u in A.get('uses',[]) if u.startswith(l+'/')) or '-') for l in('finish','form','part')]; judge(A) and print('   ->',judge(A))
        return 0
    B=[(k,w) for k,w in recipes() if k not in LAW['not_parts']]+[(i,judge(A)) for i,A in things.items() if judge(A)]; O=LAW['owed']
    if owe: LAW['owed']=dict(sorted(B)); json.dump(LAW,open(F,'w'),indent=1,ensure_ascii=False); print(len(B),'written down as owed'); return 0
    new=[b for b in B if b[0] not in O]; paid=[k for k in O if k not in {b[0] for b in B}]
    for k in paid: O.pop(k)
    if paid: json.dump(LAW,open(F,'w'),indent=1,ensure_ascii=False); print('paid off:',', '.join(paid))      # a debt that has been paid cannot be run up again
    for k,w in new: print(f'BREAKS THE PYRAMID  {k}: {w}')
    S=[A['shared'] for A in things.values() if A.get('shared') is not None]; print(f'pyramid: {len(S)} built things, half of them {sorted(S)[len(S)//2] if S else 0}% shared or more; {len(O)} owed, {len(new)} new'); return 1 if new else 0
def try_all():
    """builds every part on its own in every version. A part must not lean on anything its first recipe did"""
    from forge.bench import everything; from forge.bench.samples import SAMPLES; from forge.structure import S,fresh,nearest
    P=everything(); bad=0
    for i in P:
        if i not in SAMPLES: print(f'CANNOT BE TRIED  part/{i}: add an example to forge/bench/samples.py'); bad+=1; continue
        n={}
        for t in('pc','headset','far','hit'):
            fresh(); s=S(t,7)
            try:
                SAMPLES[i](s); odd=nearest(s); n[t]=sum(len(f)-2 for g in s.g.values() for f in g['F'])
                if odd: raise ValueError('wears a surface the kit does not have: '+', '.join(odd))
            except Exception as e: print(f'DOES NOT STAND ALONE  part/{i} ({t}): {type(e).__name__} {str(e)[:120]}'); bad+=1; break
        else:
            if not n['pc'] or f'part/{i}' not in s.used: print(f'MAKES NOTHING  part/{i}: {n}'); bad+=1
    print(f'parts: {len(P)} on the bench, {len(P)-bad} stand on their own'); return bad
def parts(q=''):
    from forge.bench import everything
    for l,L in(('form',FORMS),('part',everything().values())):
        for p in sorted(L,key=lambda p:p['id']):
            if not q or q.lower() in json.dumps(p).lower(): print(f"{l}/{p['id']:22}{p['says']}\n{'':8}{p['call']}")
FORMS=[dict(id='beam',name='Beam',says='a timber somebody squared by hand: waney corners, tool marks, a slight bow. Any board, post, rail or stick',aka=['timber','plank','post','board'],call='s.beam(a,b,width,height,matter,up=...)'),
 dict(id='stonework',name='Laid stonework',says='a mortared wall laid stone by stone along any plan, round corners, with holes left for windows',aka=['masonry','stone wall','mortared wall'],call='s.masonry(P,length,height,matter,holes=...)  with P,L,T=s.path(points)'),
 dict(id='slab',name='Slab',says='one thick stone with its edges gone and its top worn hollow: a step, a sill, a hearthstone',aka=['step','sill'],call='s.slab(centre,dx,dy,dz)'),
 dict(id='flagstones',name='Flagstones',says='a floor of stone slabs laid by eye',aka=['paving','floor'],call='s.flags(x0,x1,y0,y1)'),
 dict(id='cloth',name='Fallen cloth',says='real cloth dropped, filled or hung by simulation: sacks, pillows, blankets, cloaks',aka=['fabric','sack','blanket'],call='K=soft.sack(...) or soft.sheet(...); s.cloth(matter,K,at)'),
 dict(id='turned',name='Thrown or turned',says='a round thing from its outline, thrown on a wheel or turned on a lathe: jars, bowls, cups, candles',aka=['pot','bowl','lathe'],call='s.lathe(matter,[(radius,height)...],centre)'),
 dict(id='strap',name='Bent strap',says='a bent strap or handle in one skin',aka=['handle'],call='s.tube(matter,path,width,thickness)'),
 dict(id='leaf-spray',name='Leaf spray',says='a cut-out spray of leaves, needles or moss growing from a twig',aka=['foliage'],call='s.spray(matter,at,direction,up,length,cell)')]
def cards():
    """cards for forms, parts and finishes, so search and plan can find them"""
    from forge.bench import everything
    L=[dict(id='form/'+p['id'],level='form',name=p['name'],aka=p['aka'],says=p['says'],tags=['form'],call=p['call'],recipe='forge/form.py',state='new',licence='ours',**{'from':'made'}) for p in FORMS]
    L+=[dict(id='part/'+p['id'],level='part',name=p['name'],aka=p['aka'],says=p['says'],tags=p['tags'],job=p['job'],call=p['call'],recipe=p['module'].replace('.','/')+'.py',state='new',licence='ours',**{'from':'made'}) for p in everything().values()]
    L+=[dict(id='finish/'+i,level='finish',name=n,aka=[],says=w,tags=['wear'],call=c,recipe='forge/structure.py' if i!='soot' else 'forge/bench/finish.py',state='new',licence='ours',**{'from':'made'}) for i,n,w,c in(('moss','Moss','moss growing where it is damp and faces the sky','moss=0 to 1 on anything laid'),('damp','Damp','damp and dirt rising from the ground or running off an edge','damp=0 to 1 on anything laid'),('soot','Soot','smoke and scorching round given points','from forge.bench.finish import soot'),('grime','Grime','dirt splashed up from the ground and run down below sills and eaves','laid on every building by itself. GRIME=0 at the top of a recipe turns it off'))]
    return L
def _fill(j):
    import importlib; from forge.structure import S,layers,fresh
    f,A=j; fresh(); s=S('pc',A['seed'])
    try: importlib.import_module('forge.assets.'+A['recipe'].replace('-','_')).build(s,**A['options'])
    except Exception as e: return A['id'],repr(e)[:200]
    g=[u for u in A.get('uses',[]) if u=='finish/grime']; A.update(layers(s)); A['uses']+=g; json.dump(A,open(f,'w'),indent=1); return A['id'],None
def fill(only=()):
    from multiprocessing import get_context
    J=[(f,json.load(open(f))) for f in sorted(glob.glob(R+'things/*/asset.json'))]; J=[j for j in J if j[1].get('recipe') and (not only or j[1]['recipe'] in only or j[1]['id'] in only)]
    with get_context('spawn').Pool(os.cpu_count()) as p: L=p.map(_fill,J,chunksize=8)
    [print('COULD NOT BUILD',i,e) for i,e in L if e]; print(len(L),'assets say what they use'); return any(e for _,e in L)
if __name__=='__main__':
    a=sys.argv[1:]
    sys.exit(parts(' '.join(x for x in a if x!='--parts')) if '--parts' in a else try_all() if '--try' in a else fill([x for x in a if x!='--fill']) if '--fill' in a else main(a))
