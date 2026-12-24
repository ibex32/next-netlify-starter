"""python3 voice5.py work <part> <of> | pack    the new lines, performed the same way as the rest"""
import sys; A5=sys.argv; sys.argv=['x','none']; from voice4 import *; sys.argv=A5
import voice4 as V; V.CAST['Weaver']='1014'
from script5 import NEW,WB,MORE; V.CAST.update(MORE); import re as _re
bk=BARK; L5=[l for v in NEW.values() for l in v]+[(w,bk[k][0],t) for w in ('Weaver',*MORE) for k,t in WB.items()]
def miss(): return [l for l in L5 if not os.path.exists(T4+key4(*l)+'.npz')]
if A5[1]=='work':
    p,of=int(A5[2]),int(A5[3]); E=eng8(1)
    for i,(w,h,t) in enumerate(L5):
        f=T4+key4(w,h,t)+'.npz'
        if i%of!=p or os.path.exists(f): continue
        s,y,d=perform(E,w,h,t)
        if y is not None: np.savez(f,y=y,s=s); print(i,len(L5),w,h,round(s,2),t[:40],d.get('words'),flush=True)
if A5[1]=='pack':
    sys.argv=['x','none']; from pack4 import done
    J={'scenes':{},'barks':{w:{} for w in ('Weaver',*MORE)}}; no=0
    for k,v in NEW.items():
        J['scenes'][k]=[]
        for w,h,t in v:
            r=done(w,h,t)
            if not r: no+=1; r=('',round(syl(t)/4.2+.4,2))
            J['scenes'][k].append([w,h,t,r[1],r[0]])
    for w in J['barks']:
        for k,t in WB.items():
            r=done(w,bk[k][0],t)
            if r: J['barks'][w][k]=[r[0]]
            else: no+=1
    json.dump(J,open('../site/art/say_late.json','w')); print('not yet recorded',no,'size',os.path.getsize('../site/art/say_late.json')>>10,'KB')
