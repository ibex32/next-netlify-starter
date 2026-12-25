"""The quality floor. Measures what makes a surface read as real, or as plastic, and fails what falls short. Matt, 25 December 2026: a tank passed every check we had and still looked like cheap plastic.
  python3 forge/floor.py                 every material and every thing with pictures of its own
  python3 forge/floor.py iron/olive      one or more, with its numbers
What it measures, on the real size of the thing:
  dot    millimetres to one dot of the picture. Above the limit it blurs in the hand
  fine   light and dark within 6 mm, what you see at arm's length
  broad  light and dark across 5 to 20 cm, what you see from three metres. Without it a surface looks sprayed
  bump   how much the surface tilts
  gloss  how far the shine varies between its dullest and shiniest parts. One even shine is what plastic looks like
  metal  for bare metal only: some of it has to be metal"""
import os; os.environ['OPENCV_LOG_LEVEL']='ERROR'
import sys,json,glob,struct,numpy as np,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
FLOOR=json.load(open(R+'forge/floor.json')) if os.path.exists(R+'forge/floor.json') else {}
def look(p,mm,mask=None):
    """p: path up to _c.webp. mm: millimetres to a dot of the colour picture"""
    c=cv2.imread(p+'c.webp',cv2.IMREAD_UNCHANGED); n=cv2.imread(p+'n.webp'); o=cv2.imread(p+'orm.webp')
    if c is None: return None
    W=c.shape[1]; a=c[...,3]>128 if c.ndim==3 and c.shape[2]==4 else np.ones(c.shape[:2],bool); c=c[...,:3]; q=max(1,int(round(1.5/mm))); s=(max(64,W//q),max(64,c.shape[0]//q)); d=mm*W/s[0]        # everything on one scale: about 1.5 mm to a dot
    l=cv2.resize(c,s,interpolation=cv2.INTER_AREA).astype(np.float32)/255; l=(np.where(l<=.04045,l/12.92,((l+.055)/1.055)**2.4)@np.array([.11,.59,.30])).astype(np.float32); m=cv2.resize(a.astype(np.uint8),s,interpolation=cv2.INTER_NEAREST)>0; m=cv2.erode(m.astype(np.uint8),np.ones((5,5)))>0
    if m.sum()<500: m[:]=True
    g=lambda k:cv2.GaussianBlur(l,(0,0),max(.6,k/d)); e=l[m].mean()+1e-4; r=dict(dot=round(mm,2),fine=float((l-g(6))[m].std()/e),broad=float((g(12)-g(90))[m].std()/e))
    if n is not None: k=cv2.resize(n,s,interpolation=cv2.INTER_AREA).astype(np.float32)/255-.5; r['bump']=float(np.hypot(k[...,1],k[...,2])[m].mean()*2)
    if o is not None: k=cv2.resize(o,s,interpolation=cv2.INTER_AREA).astype(np.float32)/255; t=k[...,1][m]; r['gloss']=float(np.percentile(t,96)-np.percentile(t,4))
    if o is not None: r['metal']=float((k[...,0][m]>.5).mean())
    return {a_:round(v,3) for a_,v in r.items()}
def judge(r,lim,metal=None,plain=()):
    bad=[]
    for k in('dot','fine','broad','bump','gloss'):
        if k in plain or k not in r: continue
        v=r[k]; hi,lo=lim.get(k+'_most'),lim.get(k+'_least')
        if hi and v>hi*1.02: bad.append(f'{k} {v:g}, at most {hi:g}')
        if lo and v<lo: bad.append(f'{k} {v:g}, at least {lo:g}')
    if metal and not metal[0]<=r.get('metal',0)<=metal[1]: bad.append(f"metal {r.get('metal',0):g}, wants {metal[0]:g} to {metal[1]:g}")
    return bad
def matters(only=()):
    K=json.load(open(R+'kit.json'))
    for m,v in K['matter'].items():
        for l,L in v['looks'].items():
            i=f'{m}/{l}'; p=f'{R}materials/{m}-{l}_'
            if (only and i not in only) or not os.path.exists(p+'c.webp'): continue
            r=look(p,L['size'][0]*1000/cv2.imread(p+'c.webp').shape[1])
            if m!='iron': r.pop('metal',None)          # blue holds depth on everything but iron
            yield i,r,judge(r,{**FLOOR['all'],**FLOOR['matter'].get(m,{})},FLOOR['metal'].get(i),FLOOR['plain'].get(i,()))
def glb(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); B=d[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5120:'i1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; z=np.dtype(t).itemsize*k; st=v.get('byteStride') or z; o=v.get('byteOffset',0)+a.get('byteOffset',0); q=np.ndarray((a['count'],k),t,B,o,(st,np.dtype(t).itemsize)).astype(np.float64); return q/65535 if a.get('normalized') and t=='<u2' else q
    for m in J['meshes']:
        for p in m['primitives']:
            if 'TEXCOORD_0' in p['attributes'] and 'indices' in p: yield m.get('name'),acc(p['attributes']['POSITION']),acc(p['attributes']['TEXCOORD_0']),acc(p['indices'])[:,0].astype(int).reshape(-1,3)
def dot(f,name,W):
    """millimetres to a dot, from how much of the picture each triangle was given"""
    for n,P,U,I in glb(f):
        if n!=name: continue
        a=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1); q,w=U[I[:,1]]-U[I[:,0]],U[I[:,2]]-U[I[:,0]]; u=np.abs(q[:,0]*w[:,1]-q[:,1]*w[:,0]); k=u>1e-12
        if k.any(): return float(np.sqrt(a[k].sum()/u[k].sum())*1000/W)
def things(only=()):
    T=FLOOR['things']
    for f in sorted(glob.glob(R+'things/*/m*_c.webp')):
        i=f.split('/')[-2]; h=os.path.dirname(f)
        if (only and i not in only) or not os.path.exists(h+'/pc.glb') or not os.path.exists(h+'/asset.json'): continue
        A=json.load(open(h+'/asset.json'))
        n=os.path.basename(f)[:-7]; d=dot(os.path.dirname(f)+'/pc.glb',n,cv2.imread(f).shape[1])
        if d is None: continue
        r=look(f[:-6],d); r.pop('metal',None); r['dot']=round(d,2); lim={**FLOOR['all'],**FLOOR['matter'].get(A.get('matter') if isinstance(A.get('matter'),str) else '',{})}; lim['dot_most']=T['dot_most_grit'] if A.get('grit') else T['dot_most_big'] if max(A['size'])>T['big'] else T['dot_most']
        yield f'thing/{i}'+('' if n=='m0' else '/'+n),r,judge(r,lim,None,FLOOR['plain'].get('thing/'+i,()))
def weights(only=()):
    """headset versions that are too heavy to have several of about"""
    B=json.load(open(R+'forge/budget.json'))
    for f in sorted(glob.glob(R+'things/*/asset.json')):
        i=f.split('/')[-2]; A=json.load(open(f)); t=(A.get('tiers') or {}).get('headset')
        if (only and i not in only) or not t: continue
        n=t['triangles']; m=next(q for s,q in B['headset'] if max(abs(v) for v in A['size'])<=s); yield 'weight/'+i,dict(triangles=n),([f'{n:,} triangles for a headset, at most {m:,}'] if n>m else [])
def main(a):
    only=[x for x in a if not x.startswith('--')]; owed=FLOOR['owed']; new=0; ok=0; old=[]
    for i,r,bad in [*matters(only),*(things([x.replace('thing/','') for x in only])),*weights([x.split('/')[-1] for x in only])]:
        if only: print(i,' '.join(f'{k} {v:g}' for k,v in r.items()),'| BELOW: '+'; '.join(bad) if bad else '| passes')
        if not bad: ok+=1; (print(f'{i} is on the owed list but passes now: take it off') if i in owed else 0); continue
        if '--owe' in a: owed[i]='; '.join(bad); continue
        if i in owed: old.append(i); continue
        new+=1; (0 if only else print(f'BELOW THE FLOOR  {i}: '+'; '.join(bad)))
    if '--owe' in a: json.dump(FLOOR,open(R+'forge/floor.json','w'),indent=1,ensure_ascii=False)
    print(f'floor: {ok} pass, {len(old)} known and owed, {new} newly below'); return 1 if new else 0
if __name__=='__main__': sys.exit(main(sys.argv[1:]))
