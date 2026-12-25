"""Adds a folder of recordings to the shelf, by ear.  python3 soundforge/shelf.py <name> <folder> [about.json]
about.json: {file stem: {title, tags, uploader}} where the source has them. Only ever point this at CC0 recordings."""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ear
from scipy.signal import butter,sosfiltfilt
H=os.path.dirname(os.path.abspath(__file__))+'/index/'; HP=butter(2,45,'high',fs=ear.SR,output='sos')
def main(name,D,about=None):
    D=D.rstrip('/')+'/'; A=json.load(open(about)) if about else {}
    C=json.load(open(H+'shelf.json')) if os.path.exists(H+'shelf.json') else []; V=[np.fromfile(H+'shelf.vec',np.int8).reshape(len(C),-1)] if C else []; done={c['id'] for c in C}; B=[];P=[]
    F=sorted(os.path.relpath(os.path.join(a,f),D) for a,_,fs in os.walk(D) for f in fs if f.lower().endswith(('.wav','.ogg','.mp3','.flac','.m4a')))
    def save(): np.concatenate(V).tofile(H+'shelf.vec.new'); json.dump(C,open(H+'shelf.json.new','w'),separators=(',',':'),ensure_ascii=False); [os.replace(H+n+'.new',H+n) for n in('shelf.vec','shelf.json')]
    def flush():
        if B: V.append((ear.hear(B)*127).round().astype(np.int8)); C.extend(P); B.clear(); P.clear()
    for i,f in enumerate(F):
        k=f'{name}/{f}'
        if k in done: continue
        x=ear.load(D+f)
        if len(x)<1500 or np.abs(x).max()<1e-3: continue
        x=sosfiltfilt(HP,x).astype(np.float32); a=int(np.argmax(np.abs(x)>np.abs(x).max()*.03)); m=A.get(os.path.splitext(os.path.basename(f))[0],{})
        P.append(dict(id=k,**({'says':(m['title']+' | '+' '.join(m['tags']))[:160],'by':m.get('uploader',''),**({'lic':'by'} if '/by/' in m.get('license','') else {})} if m else {}),**ear.measure(x))); B.append(x[a:a+ear.SR*10])
        if len(B)==8: flush()
        if i%400==0: save() if V and not B else None; print(i,len(F),flush=True)
    flush(); save(); print('shelf holds',len(C))
if __name__=='__main__': main(*sys.argv[1:])
