"""Put the performed lines into the game: light outdoor tone, and each kind of line as loud as the one it replaces."""
import sys; from voice4 import *
SA='../site/art/'; OLD='/home/claude/next-netlify-starter/art/'
dec=lambda b:np.frombuffer(run(['ffmpeg','-v','error','-i','-','-ar','24000','-ac','1','-f','f32le','-'],base64.b64decode(b)),'<f4')
FX={'q':'highpass=f=75,acompressor=threshold=-24dB:ratio=2:attack=8:release=160:makeup=2','t':'highpass=f=85,equalizer=f=3000:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2:attack=8:release=140:makeup=2'}
FX['c']=FX['s']='highpass=f=110,equalizer=f=2800:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=2.5:attack=5:release=110:makeup=2'
def loud(y): h=y[:len(y)//480*480].reshape(-1,480); e=np.sqrt((h**2).mean(1)); return float(np.sqrt((e[e>e.max()*.12]**2).mean()))
def levels():
    f='/tmp/lv4.json'
    if os.path.exists(f): return json.load(open(f))
    o={}; j=json.load(open(OLD+'say_one.json'))
    for v in j.values():
        for l in v: o.setdefault(l[1],[]).append(loud(dec(l[4])))
    r={k:float(np.median(v)) for k,v in o.items()}; json.dump(r,open(f,'w')); return r
LV=levels()
def done(w,h,t):
    f=T4+key4(w,h,t)+'.npz'
    if not os.path.exists(f): return None
    y=np.load(f)['y'].astype('<f4'); y=y/(abs(y).max()+1e-6)*.7; y=np.frombuffer(run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',FX[h],'-ar','24000','-f','f32le','-'],y.tobytes()),'<f4').copy()
    y*=LV[h]/loud(y); y=np.where(abs(y)>.7,np.sign(y)*(.7+.27*np.tanh((abs(y)-.7)/.27)),y); mp=run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af','apad=pad_dur=0.05','-b:a','56k','-f','mp3','-'],y.astype('<f4').tobytes()); return base64.b64encode(mp).decode(),round(len(y)/24000,2)
if __name__=='__main__':
    miss=[]; 
    def get(w,h,t):
        r=done(w,h,t)
        if not r: miss.append((w,h,t))
        return r
    bk=json.load(open(OLD+'say_barks.json'))
    for who in bk:
        for k,(how,*ls) in BARK.items():
            for i,t in enumerate(ls):
                r=get(who,how,t)
                if r: bk[who][k][i]=r[0]
    json.dump(bk,open(SA+'say_barks.json','w'))
    for f in('say_one','say_two','say_new'):
        j=json.load(open(OLD+f+'.json'))
        for v in j.values():
            for l in v:
                r=get(l[0],l[1],l[2])
                if r: l[4],l[3]=r
        json.dump(j,open(SA+f+'.json','w'))
    import script3 as Z; cj=json.load(open(OLD+'say_calls.json'))
    for w in cj:
        for k in cj[w]:
            for l in cj[w][k]:
                r=get(w,Z.CALL[k][0],l[0])
                if r: l[1],l[2]=r[1],r[0]
    json.dump(cj,open(SA+'say_calls.json','w')); print('missing',len(miss),miss[:12],LV,[os.path.getsize(SA+f'{f}.json')>>10 for f in('say_barks','say_one','say_two','say_new','say_calls')])
