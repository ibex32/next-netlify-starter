"""Give an earlier plan back to the editor: python3 soundforge/recut.py <plan.json> <name>"""
import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import loop,forge as K,critic as Q
J=json.load(open(sys.argv[1])); n=sys.argv[2]; E=loop.events()[n]; P=J['plan']; u=loop.used(P); xs=loop.curate(n,E,P,E.get('takes',4),u,24); V=Q.judge(xs,n,E,u,J.get('single')); print(n,V['ok'],V['n_faults'],P.get('_takes'),[t['faults'] for t in V['takes']],V['together'])
if V['ok'] or '--force' in sys.argv: J.update(plan=P,verdict=V,key=[-V['n_faults']/len(xs),V['score']],real=round(float(__import__('numpy').median(Q.refs(n,E,u)['S'])),2)); os.makedirs(K.WORK+n,exist_ok=True); json.dump(J,open(K.WORK+n+'/plan.json','w'),indent=1,ensure_ascii=False)
