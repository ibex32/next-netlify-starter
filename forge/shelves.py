"""Reads the outside shelves: every free (CC0) material, model and sky on Poly Haven and ambientCG, as short cards. python3 forge/shelves.py"""
import json,urllib.request,re
UA={'User-Agent':'RuddlerKit/1.0 (personal project)'}; get=lambda u:json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)); out=[]
KIND={'textures':'matter','models':'part','hdris':'sky'}
for t,k in KIND.items():
    for i,v in get(f'https://api.polyhaven.com/assets?t={t}').items():
        d=v.get('dimensions') or []; out.append(dict(id=f'polyhaven/{i}',level=k,name=v['name'],tags=sorted(set(v.get('tags',[])+v.get('categories',[]))),says=(v.get('description') or '').strip()[:220],size=[round(x/1000,3) for x in d],**({'triangles':v['polycount']} if v.get('polycount') else {})))
off=0
while True:
    r=get(f'https://ambientcg.com/api/v2/full_json?limit=250&offset={off}&include=displayData,tagData,dimensionsData'); A=r.get('foundAssets',[])
    for a in A:
        ty=a.get('dataType'); k={'Material':'matter','Decal':'matter','Atlas':'matter','3DModel':'part','HDRI':'sky','Substance':None}.get(ty)
        if k: out.append(dict(id='ambientcg/'+a['assetId'],level=k,name=a.get('displayName') or a['assetId'],tags=a.get('tags',[]),says=ty.lower() if ty!='Material' else '',size=[round((a.get(q) or 0)/100,3) for q in('dimensionX','dimensionY')] if a.get('dimensionX') else []))
    off+=250
    if len(A)<250: break
json.dump(out,open('index/shelf-outside.json','w'),separators=(',',':'),ensure_ascii=False)
import collections; print(len(out),collections.Counter((x['id'].split('/')[0],x['level']) for x in out))
