import sys; from models import *
which=sys.argv[1:] or list(GUNS)
for g in which:
    reset(); OBJ.clear(); TEXT.clear(); info=GUNS[g](); tri=0; parts={}
    for o in OBJ: solidify(o); n=sum(len(p.vertices)-2 for p in o.data.polygons); tri+=n; parts[o['part']]=parts.get(o['part'],0)+n
    print(g,'objects',len(OBJ),'tris',tri,parts,flush=True)
