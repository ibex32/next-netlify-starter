"""The lines that scored worst get another go with fresh takes; the better one is kept."""
import sys; MY_=sys.argv[:]; sys.argv=['x','none']; from voice4 import *
LIM=float(MY_[1]); E=eng8(1); L=[]
for w,h,t in every():
    f=T4+key4(w,h,t)+'.npz'; s=float(np.load(f)['s'])
    if s<LIM: L.append((s,w,h,t,f))
L.sort(key=lambda x:x[0]); print(len(L),'to redo',flush=True)
for s0,w,h,t,f in L:
    s,y,d=perform(E,w,h,t,n=9,seed=1900)
    if y is not None and s>s0+.05: np.savez(f,y=y,s=s)
    print(w,h,t[:34],round(s0,2),'->',round(s,2),d.get('words'),flush=True)
print('FINISHED',flush=True)
