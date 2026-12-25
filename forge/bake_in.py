"""Shelves a thing painted by coat.py: one mesh with its own pictures, wheels and links put in place, and the close-up mask. Give it a .json of parts and placings.
python3 forge/bake_in.py ww2-sherman /tmp/sherman.json /tmp/places.json <pictures path up to the name> <metres across the picture>
places: {"1":[[x,y,z,rx,ry],...], "2":[...]} for the parts after the first"""
import sys,json,base64,shutil; from forge_boot import *; from forge.structure import stray; from forge.bring import mesh,data; from recipes_glb import glb
def run(id_,mj,pj,pic,span,matter='iron',pc=60000):
    G=json.load(open(mj)); D=lambda k,t:np.frombuffer(base64.b64decode(k),t); P=D(G['p'],'<i2').reshape(-1,3)/G['scale']; U=D(G['u'],'<u2').reshape(-1,2)/65535; parts=[D(k,'<u4').reshape(-1,3) for k in G['parts']]; L=json.load(open(pj)); V=[];F=[];T=[];c=0
    for n,f in enumerate(parts):
        ix,inv=np.unique(f,return_inverse=True); inv=inv.reshape(-1,3)
        for x,y,z,rx,ry in(L[str(n)] if n else [[0]*5]):
            a,b,s,t=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry); R=np.array([[s,0,t],[0,1,0],[-t,0,s]])@np.array([[1,0,0],[0,a,-b],[0,b,a]]); V.append(P[ix]@R.T+[x,y,z]); T.append(U[ix]); F.append(inv+c); c+=len(ix)
    V,F,T=np.vstack(V),np.vstack(F),np.vstack(T); V[:,1]-=V[:,1].min(); fresh(); m=bpy.data.meshes.new('m'); m.from_pydata([(p[0],-p[2],p[1]) for p in V],[],F.tolist()); u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',T[F.ravel()].astype(np.float32).ravel()); o=bpy.data.objects.new('m0',m); bpy.context.collection.objects.link(o)
    import bmesh; b=bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004); b.to_mesh(m); b.free(); m.shade_smooth(); m.set_sharp_from_angle(angle=.61); bpy.context.view_layer.update()
    N=len(m.polygons); O=ROOT+f'things/{id_}/'; H={}; tiers={}
    for k,n in(('pc',pc),('headset',30000),('far',3000),('hit',9000 if N<40000 else 26000)): q=mesh(o,min(1,n/N)); H[k]={'m0':bpy.data.objects.new('x',q)}; x=data(q,np.zeros(3)); tiers[k]=dict(triangles=len(x['i'])//3,pieces=1,mb=glb(O+k+'.glb',dict(m0=x)))
    hs=stray(H['pc'],H['hit'],5000)
    for a,b in(('','c'),('_n','n'),('_o','orm'),('_m','m')): shutil.copy(pic+a+'.webp',f'{O}m0_{b}.webp')
    json.dump(dict(id=id_,kind='scan',state='needs a look' if hs['most']>40 else 'new',faults=[],matter=matter,soft=False,pictures='',grit=float(span),materials=dict(m0=dict(cut=False,n=True,orm=True,two=True)),size=[round(float(v),2) for v in np.ptp(V,axis=0)],tiers=tiers,hit_strays_mm=hs,source='made'),open(O+'asset.json','w'),indent=1); print(id_,{k:v['triangles'] for k,v in tiers.items()},hs)
if __name__=='__main__': run(*sys.argv[1:])
