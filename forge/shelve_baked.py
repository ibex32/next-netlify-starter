"""Puts a thing with its own pictures (from forge/step.py) on the shelf in the same form as everything else. python3 forge/shelve_baked.py field-car game timber"""
import sys,json,shutil; from forge_boot import *; from forge.structure import stray; from forge.bring import mesh,data; from recipes_glb import glb
def run(id_,t='game',matter='iron'):
    fresh(); W=ROOT+'things/'; bpy.ops.import_scene.gltf(filepath=f'{W}{id_}.{t}.glb'); O=[o for o in bpy.data.objects if o.type=='MESH' and 'glass' not in o.name]; D=W+id_+'/'; os.makedirs(D,exist_ok=True); H={}; tiers={}
    for q in bpy.context.selected_objects: q.select_set(False)
    for o in O: o.data=o.data.copy(); o.select_set(True)
    bpy.context.view_layer.objects.active=O[0]; bpy.ops.object.join(); o=O[0]; T=sum(len(p.vertices)-2 for p in o.data.polygons)
    for k,n in(('pc',T),('headset',T*.45),('far',1400),('hit',9000)):
        m=mesh(o,min(1,n/T)); H[k]={'m0':bpy.data.objects.new('x',m)}; x=data(m,np.zeros(3)); tiers[k]=dict(triangles=len(x['i'])//3,pieces=1,mb=glb(D+k+'.glb',dict(m0=x)))
    hs=stray(H['pc'],H['hit'],5000); P=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
    for s in('c','n','orm'): shutil.move(f'{W}{id_}.{t}_{s}.webp',f'{D}m0_{s}.webp')
    os.remove(f'{W}{id_}.{t}.glb'); json.dump(dict(id=id_,kind='scan',state='new',faults=[],matter=matter,soft=False,pictures='',materials=dict(m0=dict(cut=False,n=True,orm=True)),size=[round(float(v),2) for v in np.ptp(P,axis=0)[[0,2,1]]],tiers=tiers,hit_strays_mm=hs,source='made'),open(D+'asset.json','w'),indent=1); print(id_,{k:v['triangles'] for k,v in tiers.items()},hs)
if __name__=='__main__': run(*sys.argv[1:])
