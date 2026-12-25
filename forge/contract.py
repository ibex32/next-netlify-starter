"""Keeps the contract honest (CONTRACT.md): roles, cards and dials in contract.json, the family tree in families.json.   python3 forge.py contract
Fails when the agreement contradicts itself. Counts, but does not fail, what older assets still owe it."""
import os,json,glob,subprocess,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; J=lambda f:json.load(open(R+f))
def main():
    C,F,K=J('forge/contract.json'),J('forge/families.json'),J('kit.json'); M=K['matter']; bad=[]; say=bad.append; D=C['dials']; looks={f'{m}/{l}' for m in M for l in M[m]['looks']}
    if len(D)>28: say(f'{len(D)} dials: dials.js holds 28')
    for d,v in D.items():
        if v['group'] not in C['groups']: say(f'dial {d} is in no group')
        if not any(d in a for a in C['answers'].values()): say(f'no material answers to the dial {d}')
    for w in('answers','ages'):
        for m,L in C[w].items():
            if m!='every' and m not in M: say(f'{w}: no material called {m}')
            for d in L:
                if d not in D: say(f'{w}/{m}: no dial called {d}')
                if w=='ages' and m!='every' and d not in C['answers'].get(m,[])+C['answers']['every']: say(f'age turns {d} on {m}, which does not answer to it')
    for d in C['feel']:
        if d!='about' and d not in D: say(f'feel: no dial called {d}')
    for m in M:
        if m not in C['physical']: say(f'{m} has no weight or grip')
    for m in C['physical']:
        if m not in('about','glass') and m not in M and m not in looks: say(f'physical: no material called {m}')
    own={}
    for r,v in C['roles'].items():
        for p in v['owns']:
            if p in own: say(f'{p} has two owners: {own[p]} and {r}')
            own[p]=r
            if not os.path.exists(R+p) and p not in('stories/','scenes/'): say(f'{r} owns {p}, which is not there')
        for c in v['takes']+[v['gives']]:
            if c not in C['cards'] and r not in('engine','checker'): say(f'{r}: no card called {c}')
    def within(who,o):
        for d,v in o.get('dials',{}).items():
            if d not in D: say(f'{who}: no dial called {d}')
            elif not 0<=v<=1: say(f'{who}: {d} is {v}, outside 0 to 1')
        for s,v in o.get('shape',{}).items():
            if s not in F['shape']: say(f'{who}: no shape dial called {s}')
            elif s!='size' and not 0<=abs(float(v))<=1: say(f'{who}: {s} is {v}, outside 0 to 1')
    for i,f in F['families'].items():
        if '/' in i and i.rsplit('/',1)[0] not in F['families']: say(f'{i} has no parent')
        if 'matter' in f and f['matter'] not in looks: say(f"{i} is made of {f['matter']}, which the kit does not have")
        within(i,f)
    for i,c in F['conditions'].items(): within('@'+i,c)
    for i,c in C['causes'].items():
        if c['shape'] not in C['shapes']: say(f"cause {i}: no shape called {c['shape']}")
        for d in {**c['does'],**c.get('grows',{})}:
            if d not in D: say(f'cause {i}: no dial called {d}')
    for b in bad: print('BREAKS THE CONTRACT ',b)
    A=[json.load(open(f)) for f in glob.glob(R+'things/*/asset.json')]; S=[json.load(open(f)).get('state') for f in glob.glob(R+'cards/*/*.json')]
    print(f"contract: {len(C['roles'])} roles, {len(D)} dials, {len(F['families'])} families, {len(F['conditions'])} conditions, {len(C['causes'])} causes, {len(bad)} broken. Owed: {sum('family' not in a for a in A)} of {len(A)} assets have no family, {sum(s!='passed' for s in S)} of {len(S)} cards not passed")
    return bool(bad)|any([subprocess.call(['node',f'test/{t}.test.mjs'],cwd=R) for t in('family','scene')])
if __name__=='__main__': sys.exit(main())
