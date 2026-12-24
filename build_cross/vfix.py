"""Second go at the few takes that came out wrong: unclear, or far too long for what is said."""
import sys; sys.argv=['x','none']; exec(open('voice3.py').read().split("if __name__")[0])
E=eng(2); RF={w:dict(np.load(D+w+'.npz')) for w in VO if os.path.exists(D+w+'.npz')}; n=0
for i,(who,how,t) in enumerate(lines()):
    f=D+key(who,how,t)+'.npz'
    if not os.path.exists(f) or os.path.exists(f+'.ok'): continue
    open(f+'.ok','w').close()
    z=np.load(f); y=z['y']; sid,pace=VO[who]; tx=spoken(t); tx=tx.replace('.','!') if how=='s' else tx; k=trim(np.array(tts.generate(tx,sid=sid,speed=pace*{'q':.95,'t':1,'c':1.05,'s':1.12}[how]).samples,np.float32)); dur=len(k)/24000; W=lambda y:(lambda h,w:sum(q in h for q in w)/max(1,len(w)))(norm(hear(y)),[x for x in norm(t) if x not in('haney','kowalski','doc','syrup','sarge','halt')])
    r=len(y)/24000/dur; g=W(y)
    if g>=.7 and r<1.45: continue
    if len(norm(t))<3 and r<1.45 and g>0: continue
    base=RF[who]; b=dict(med=float(base['med']),mf=base['mf'],sd=base['sd']); best=(-99,None)
    for j in range(7):
        q=trim(say(E,base['loud'] if how in'cs' else base['calm'],tx,900+i*7+j,.6)); s,_=judge(q,t,how,b,dur); rr=len(q)/24000/dur; s-=max(0,rr-1.3)*3+max(0,.6-rr)*3
        if s>best[0]: best=(s,q,W(q),rr)
    if best[2]>g or (best[2]>=g-.01 and best[3]<r): np.savez(f,y=best[1],s=best[0]); n+=1; print(who,t[:40],'words',round(g,2),'->',round(best[2],2),'length',round(r,2),'->',round(best[3],2),flush=True)
print('fixed',n)
