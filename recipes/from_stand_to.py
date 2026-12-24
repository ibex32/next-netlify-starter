"""Brings Stand To's props, squad men and captured movement into the kit's plain formats. python3 recipes/from_stand_to.py <stand-to/art>"""
import sys,json,base64,struct,shutil,numpy as np,cv2
A=sys.argv[1]; b=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def glb(path,attrs,meshes):
    """attrs: name -> (array n×k, normalised). meshes: name -> index array. Every mesh shares the same points."""
    bv=[];ac=[];blob=b''
    def put(a,ct,ty,norm=False,target=None,mm=False):
        nonlocal blob; blob+=b'\0'*(-len(blob)%4); bv.append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes,**({'target':target} if target else {}))); blob+=a.tobytes(); d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        ac.append(d); return len(ac)-1
    CT={'int8':5120,'uint8':5121,'int16':5122,'uint16':5123,'float32':5126,'uint32':5125}; at={}
    for k,(a,n) in attrs.items():
        a=np.ascontiguousarray(a); 
        ty={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[a.shape[1]]; pad=a.dtype.itemsize*a.shape[1]%4
        if pad: a=np.ascontiguousarray(np.hstack([a,np.zeros((len(a),1),a.dtype)]))   # three bytes, then one spare, so every point starts on a four
        at[k]=put(a,CT[str(a.dtype)],ty,n,34962,k=='POSITION')
        if pad: bv[-1]['byteStride']=4
    ms=[];nd=[]
    for n,ix in meshes.items(): ms.append(dict(name=n,primitives=[dict(attributes=at,indices=put(ix,CT[str(ix.dtype)],'SCALAR',target=34963))])); nd.append(dict(name=n,mesh=len(ms)-1))
    blob+=b'\0'*(-len(blob)%4); j=json.dumps(dict(asset=dict(version='2.0',generator='Ruddler kit'),scene=0,scenes=[dict(nodes=list(range(len(nd))))],nodes=nd,meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(blob))])).encode(); j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(blob))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(blob),0x004E4942)+blob); print(path,round((28+len(j)+len(blob))/1e6,2),'MB',{k:len(v)//3 for k,v in list(meshes.items())[:9]})
P=json.load(open(A+'/props.json')); GEAR=['crate','spade','jerrycan','blanket','mess-tin','fir-bough','ammo-belt']
def tight(p,n,u,sets):   # keep only the points these faces use
    used=np.unique(np.concatenate(list(sets.values()))); m=np.zeros(len(p),np.int64); m[used]=np.arange(len(used)); t=np.uint16 if len(used)<65536 else np.uint32; return p[used],n[used],u[used],{k:m[v].astype(t) for k,v in sets.items()}
def prop(src,out,sets):
    g=P[src]; p=b(g['p'],np.int16).reshape(-1,3).astype(np.float32)/g['scale']; n=b(g['n'],np.int8).reshape(-1,3); u=b(g['u'],np.uint16).reshape(-1,2); p,n,u,s=tight(p,n,u,sets(g)); glb(f'things/{out}.glb',dict(POSITION=(p,0),NORMAL=(n,1),TEXCOORD_0=(u,1)),s)
I=lambda s:b(s,np.uint16)
prop('cross','wayside-cross',lambda g:dict(near=I(g['near'][0]),far=I(g['far'][0])))
for i,nm in enumerate(GEAR):
    if nm in('crate','spade','blanket','fir-bough'): prop('gear',nm,lambda g:dict(near=I(g['near'][i]),far=I(g['far'][i])))
for a,o in(('cross','wayside-cross'),('gear','gear')):
    for s,t in(('','c'),('_n','n'),('_o','orm')): shutil.copy(f'{A}/prop_{a}{s}.webp',f'things/{o}_{t}.webp')
# people: eight men, two levels of detail, cloth and skin apart
j=json.load(open(A+'/para.json')); p=b(j['p'],np.int16).reshape(-1,3).astype(np.float32)/16000; n=b(j['n'],np.int8).reshape(-1,3); u=b(j['u'],np.uint16).reshape(-1,2); B=b(j['b'],np.uint8).reshape(-1,4); W=b(j['w'],np.uint8).reshape(-1,4); sets={}
for m,L in j['men'].items():
    for q,l in(('near',0),('far',2)): ix=I(L[l]['i']); sets[f'{m.lower()}/{q}/cloth']=ix[:L[l]['b']]; sets[f'{m.lower()}/{q}/skin']=ix[L[l]['b']:L[l]['b']+L[l]['h']]
glb('people/squad.glb',dict(POSITION=(p,0),NORMAL=(n,1),TEXCOORD_0=(u,1),JOINTS_0=(B,0),WEIGHTS_0=(W,1)),sets)
for s,t in(('','cloth_c'),('_n','cloth_n'),('_o','cloth_orm'),('_h','skin_c'),('_hn','skin_n')): shutil.copy(f'{A}/para{s}.webp',f'people/squad_{t}.webp')
# movement: every frame of every move, three rows of a matrix per bone, half floats
s=json.load(open(A+'/soldier.json')); nb=s['nb']; T=[b(s['bones'],np.uint16).reshape(s['nf'],nb,12)]; clips={k:list(v) for k,v in s['clips'].items()}
def rows(q):
    x,y,z,w=(q[...,:4].astype(np.float32)/np.linalg.norm(q[...,:4].astype(np.float32),axis=-1,keepdims=True)).transpose(-1,*range(q.ndim-1)); t=q[...,4:7].astype(np.float32)/4000
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),t[...,0],2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),t[...,1],2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),t[...,2]],-1).astype(np.float16).view(np.uint16)
f=json.load(open(A+'/falls.json')); T.append(rows(b(f['d'],np.int16).reshape(f['n'],f['cols'],7))[:,f['col']]); o=s['nf']; clips.update({k:[o+v[0],v[1]] for k,v in f['clips'].items()}); o+=f['n']
k=json.load(open(A+'/poses.json')); T.append(rows(b(k['d'],np.int16).reshape(k['n'],nb,7))); clips.update({c:[o+v[0],v[1]] for c,v in k['clips'].items()}); T=np.concatenate(T); T.tofile('people/moves.bin')
json.dump(dict(bones=nb,frames=len(T),fps=24,stride=s['stride'],clips=clips),open('people/moves.json','w')); print('moves',T.shape,round(T.nbytes/1e6,2),'MB',{k:v[1] for k,v in clips.items()})
