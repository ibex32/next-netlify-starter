import struct,json,numpy as np
def glb(path,M):
    bv=[];ac=[];blob=bytearray(); CT={'int8':5120,'uint8':5121,'int16':5122,'uint16':5123,'float32':5126,'uint32':5125}
    def put(a,ty,norm=False,target=None,mm=False):
        a=np.ascontiguousarray(a); pad=a.ndim>1 and a.dtype.itemsize*a.shape[1]%4
        if pad: a=np.ascontiguousarray(np.hstack([a,np.zeros((len(a),1),a.dtype)]))
        while len(blob)%4: blob.append(0)
        bv.append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes,**({'target':target} if target else {}),**({'byteStride':4} if pad else {}))); blob.extend(a.tobytes()); d=dict(bufferView=len(bv)-1,componentType=CT[str(a.dtype)],count=len(a),type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        ac.append(d); return len(ac)-1
    ms=[];nd=[]
    for k,m in M.items():
        at=dict(POSITION=put(m['p'],'VEC3',target=34962,mm=True),NORMAL=put(m['n'],'VEC3',True,34962),TEXCOORD_0=put(m['u'],'VEC2',target=34962)); 
        if 'w' in m: at['COLOR_0']=put(m['w'],'VEC4',True,34962)
        ms.append(dict(name=k,primitives=[dict(attributes=at,indices=put(m['i'].astype(np.uint16 if len(m['p'])<65536 else np.uint32),'SCALAR',target=34963))])); nd.append(dict(name=k,mesh=len(ms)-1))
    while len(blob)%4: blob.append(0)
    j=json.dumps(dict(asset=dict(version='2.0',generator='Ruddler kit'),scene=0,scenes=[dict(nodes=list(range(len(nd))))],nodes=nd,meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(blob))])).encode(); j+=b' '*(-len(j)%4); b=struct.pack('<III',0x46546C67,2,28+len(j)+len(blob))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(blob),0x004E4942)+bytes(blob); open(path,'wb').write(b); return round(len(b)/1e6,2)
