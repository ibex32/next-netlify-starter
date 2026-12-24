import json,os,sys
from voice import *
from script2 import *
allt=[t for d in(DAY2,DAY3) for s in d.values() for _,_,t in s]+['Syrup!']; print('unknown',{w for t in allt for w in oov(t)},len(allt),flush=True)
if len(sys.argv)>1: sys.exit()
sc={}; low=[]
for d in(DAY2,DAY3,{'answer':ANS}):
    for k,L in d.items():
        sc[k]=[]
        for who,how,t in L: g,m,s=take(who,how,t); sc[k].append([who,how,t,s,m]); low+=[(who,t,round(g,2))] if g<.6 else []
    json.dump(sc,open('../site/art/say_two.json','w')); print('part',flush=True)
print('DONE',len(low),low)
