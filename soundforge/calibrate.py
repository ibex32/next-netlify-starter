"""Is the critic any good? Real recordings it should respect, ruined and wrong ones it must reject. Run it before believing the critic."""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear,forge as K,critic as Q,loop,find as FD
E=loop.events(); r=np.random.default_rng(3)
for n in E:
    e=E[n]; Q._r.clear(); R=Q.refs(n,e); o=np.argsort(-R['S']); print(f"\n# {n}: {len(R['ids'])} real ones, score median {np.median(R['S']):.2f} best {R['S'].max():.2f}, second judge median {np.median(R['two']):.2f}")
    top=[R['X'][i] for i in o[:4]]; ps=[]
    for x in top: ps.append(Q.judge([x*.9],n,e)['takes'][0]['faults'])
    g=top[0]; t=np.arange(len(g))/K.SR; oth=[k for k in E if k!=n][(list(E).index(n)+3)%8]; W=Q.refs(oth,E[oth])['X'][0]
    bad={'muffled':K.filt(g,None,500),'hissy':g+r.standard_normal(len(g))*.05,'clipped':np.clip(g*8,-1,1),'telephone':K.filt(g,900,2600,4),'beeps':np.sin(2*np.pi*440*t)*(np.sin(t*9)>0)*.6,'a '+oth:W}
    print('  best four real ones:',['pass' if not p else p for p in ps])
    for k,x in bad.items(): V=Q.judge([x/np.abs(x).max()*.9],n,e)['takes'][0]; print(f"  {k:12} {'PASSED, which is wrong' if not V['faults'] else 'rejected'} {V['score']:.2f}  {'; '.join(V['faults'])[:150]}",flush=True)
