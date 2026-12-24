import sys,numpy as np; sys.argv=['voice3.py','none']; src=open('voice3.py').read().split("if __name__")[0]; exec(src)
bad=[]; n=0
for who,how,t in lines():
    f=D+key(who,how,t)+'.npz'
    if not os.path.exists(f): continue
    n+=1; z=np.load(f); y=z['y']; w=[x for x in norm(t) if x not in('haney','kowalski','doc','syrup','sarge','maple')]; h=norm(hear(y)); g=sum(q in h for q in w)/max(1,len(w)); pk=abs(y).max()
    if g<.7 or len(y)<4000: bad.append((who,how,round(g,2),round(len(y)/24000,1),t[:60],' '.join(h)[:60]))
print(n,len(bad)); [print(b) for b in bad]
