import json
from voice import *
from script import *
j=json.load(open('../site/art/say_two.json')); t="Syrup! Syrup! We're over here!"; j['answer']=[]
for who in (H,T,B,A,D,K,Y,P): g,m,s=take(who,'c',t); j['answer'].append([who,'c',t,s,m]); print(who,g,s,flush=True)
json.dump(j,open('../site/art/say_two.json','w'))
o=json.load(open('../site/art/say_one.json')); t="Syrup! It's me, it's Petrov! Syrup!"; g,m,s=take(P,'c',t); print(g); o['you_syrup'][1]=[P,'c',t,s,m]; json.dump(o,open('../site/art/say_one.json','w'))
