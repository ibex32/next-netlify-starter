"""python3 wound4.py work <part> <of> | pack : the wounded men's lines, with the new cast"""
import sys; import pack4; from voice4 import *; import script4 as W, voice4
L=[(w,k,i,W.HOW[k],t) for w in W.WOUND for k in W.WOUND[w] for i,t in enumerate(W.WOUND[w][k])]; voice4.modes_=voice4.modes
def md(who,how,t): return {'q':['sad','calm'],'t':['live','calm'],'s':['fea','ang']}[how]
voice4.modes=md
if ARG[1]=='work':
    E=eng8(1); p,of=int(ARG[2]),int(ARG[3])
    for n,(w,k,i,h,t) in enumerate(L):
        f=T4+key4(w,h,t)+'.npz'
        if n%of!=p or os.path.exists(f): continue
        s,y,d=perform(E,w,h,t,5); np.savez(f,y=y,s=s); print(n,len(L),w,k,round(s,2),t[:34],d,flush=True)
else:
    j={}; miss=0
    for w,k,i,h,t in L:
        r=pack4.done(w,h,t); miss+=not r
        if r: j.setdefault(w,{}).setdefault(k,[]).append([t,r[1],r[0]])
    json.dump(j,open('../site/art/say_wound.json','w')); print('missing',miss,os.path.getsize('../site/art/say_wound.json')>>10,'KB')
