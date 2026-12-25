#!/usr/bin/env python3
"""The Ruddler forge: one front door for every tool.   python3 forge.py            lists them
python3 forge.py <tool> ...        runs one. Add a tool: put it in forge/, add it to forge/tools.json and to RUN below."""
import sys,os,json,subprocess as sp
R=os.path.dirname(os.path.abspath(__file__)); os.chdir(R); T=os.environ.get('FORGE_TMP','/tmp/forge'); os.environ.setdefault('KIT_DL',T+'/dl/'); os.environ.setdefault('KIT_SCANS',T+'/scan/'); [os.makedirs(os.environ[k],exist_ok=True) for k in('KIT_DL','KIT_SCANS')]
py=lambda f,*a:sp.call([sys.executable,'forge/'+f,*a])
def plan(*a): p=T+'/needs.json'; json.dump(list(a),open(p,'w')); return py('find.py','--plan',p)
def make(*a): return py('structure.py',*a) or py('picture.py',a[1])
def check(*a):
    py('cards.py'); py('props.py'); py('small.py'); sp.call(['node','forge/fast.mjs']); py('find.py','--build','ours'); bad=sp.call([sys.executable,'soundforge/voices.py'])
    for t in('solid','sound','voice','mechanics','dress','fit'): bad|=sp.call(['node',f'test/{t}.test.mjs'])
    return bad|sp.call([sys.executable,'forge/floor.py'])|sp.call([sys.executable,'forge/daylight.py','--changed'])|sp.call([sys.executable,'forge/pyramid.py'])|sp.call([sys.executable,'forge/pyramid.py','--try'])|sp.call([sys.executable,'forge/contract.py'])
def save(*a):
    g=lambda *x,**k:sp.run(['git',*x],text=True,capture_output=True,**k)
    if g('branch','--show-current').stdout.strip()!='kit': print('not on the kit branch: nothing pushed'); return 1
    who=[] if g('config','user.email').stdout.strip() else ['-c','user.name='+g('log','-1','--format=%an').stdout.strip(),'-c','user.email='+g('log','-1','--format=%ae').stdout.strip()]
    g('add','-A'); g(*who,'commit','-qm',a[0] if a else 'Forge work'); r=g(*who,'pull','--rebase','origin','kit')
    GEN=('assets.json','props.json','index/','sounds/voices.json')      # made by check, so never worth arguing over: take theirs and make them again
    while r.returncode:
        U=g('diff','--name-only','--diff-filter=U').stdout.split()
        if not U or not all(u.startswith(GEN) for u in U): break
        g('checkout','--ours',*U); g('add','-A'); r=g(*who,'-c','core.editor=true','rebase','--continue')
        if not r.returncode: check(); g('add','-A'); g(*who,'commit','-qm','Rebuild the lists')
    if r.returncode: print('Someone else changed the same files. Sort these out, then: git rebase --continue, and save again\n',g('diff','--name-only','--diff-filter=U').stdout); return 1
    r=g('push','origin','kit'); print(r.stderr[-300:] if r.returncode else 'pushed '+g('rev-parse','HEAD').stdout.strip()); return r.returncode
RUN=dict(contract=lambda *a:py('contract.py',*a),pyramid=lambda *a:py('pyramid.py',*a),parts=lambda *a:py('pyramid.py','--parts',*a),airlight=lambda *a:py('airlight.py',*a),compare=lambda *a:py('picture.py',*a,'--compare'),daylight=lambda *a:py('daylight.py',*a),light=lambda *a:py('light.py',*a),pack=lambda *a:py('pack.py',*a),floor=lambda *a:py('floor.py',*a),find=lambda *a:py('find.py',*a),plan=plan,family=lambda *a:py('variety.py','family',*a),alike=lambda *a:py('variety.py','alike',*a),make=make,bring=lambda *a:py('bring.py',*a),matter=lambda *a:py('matter.py',*a),master=lambda i,*a:py('make.py',i,'master',*a),night=lambda *a:py('night.py',*a),stills=lambda *a:py('stills.py',*a),weigh=lambda *a:py('weigh.py',*a),check=check,save=save,sound=lambda f='',*a:sp.call([sys.executable,f'soundforge/{f}.py',*a]) if f in('find','loop','look','blame','calibrate','recut','scene','export','shelf','batch','audition','voices') else print(open('soundforge/README.md').read()))
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0] not in RUN: [print(f"{t['id']:8}{t['does']}\n        forge.py {t['use']}") for t in json.load(open('forge/tools.json'))]; print('\nIn a page: kit.js (materials, sound, people), world.js (places), land.js (ground), settle.js (villages), solid.js (touch), mechanics/. GUIDE.md shows how.'); sys.exit(bool(a))
    sys.exit(RUN[a[0]](*a[1:]) or 0)
