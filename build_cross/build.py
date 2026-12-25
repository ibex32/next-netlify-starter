"""Builds ../cross.html. Shared parts come out of ../index.html by line markers, so the arcade game stays the one source for guns, hands, soldiers and sound."""
import re,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
I=open('../index.html',encoding='utf8').read().split('\n')
def find(start,after=0):
    for i in range(after,len(I)):
        if I[i].startswith(start): return i
    raise SystemExit('no line starts: '+start)
def cut(a,b): i=find(a); return '\n'.join(I[i:find(b,i+1)])
R=lambda f:open(f,encoding='utf8').read()
def rep(s,*pairs):
    for a,b in pairs:
        assert s.count(a)>=1,('missing',a[:90]); s=s.replace(a,b)
    return s
helpers=cut('// ================= helpers','// ================= scene')
stage=sys.argv[1] if len(sys.argv)>1 else 'all'
if stage=='view':
    code='\n'.join(['let game=null;',helpers,R('a_scene.js'),R('b_world.js'),R('q_props.js'),(R('c_forest.js')+'\n'+R('c_floor.js')).replace('/*RUINS*/',R('c_ruins.js')).replace('/*FIRS*/',R('c_fir.js')),R('d_holes.js'),R('view.js')])
else:
    exec(R('parts.py'))
h=R('shell.html').replace('/*CSS*/',R('page.css')).replace('<!--BODY-->',R('page.html')).replace('/*CODE*/',code)
if stage!='view' and not os.environ.get('NOSOUND'):
    import soundmap; h,left=soundmap.apply(h); open('/tmp/sound_names.txt','w').write(' '.join(left))
open('../cross.html','w',encoding='utf8').write(h); print('cross.html',len(h))
