"""Which layer is at fault?  python3 soundforge/blame.py gate-shut   Leaves out one layer at a time and asks both judges again."""
import sys,os,json,copy; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import forge as K,critic as Q,loop
n=sys.argv[1]; E=loop.events()[n]; P=json.load(open(K.plan_of(n)))['plan']; top=lambda x:list(Q.second(x).items())[:4]
print('all        ',round(Q.steer(K.build(n,E,P,0),n,E)[0],3),top(K.build(n,E,P,0)))
for k in E['layers']:
    p=copy.deepcopy(P); p[k]['off']=1; x=K.build(n,E,p,0); q={}; K.build(n,E,P,0,q); print(f'without {k:9}',round(Q.steer(x,n,E)[0],3),top(x),'| alone:',top(q[k])[:2],P[k].get('ids'),flush=True)
