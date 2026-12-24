import json,os,shutil
N=['colt','garand','thompson','bar','m1919','m1903']; NM=dict(m1919='browning',m1903='springfield'); A='/home/claude/trench/site/art/'; out={}; last=None
for n in N:
    if os.path.exists(f'{n}.json'): last=json.load(open(f'{n}.json'))
    d=dict(last); d.pop('info'); out[NM.get(n,n)]=d
_n=json.load(open('nade.json')); _n.pop('info'); out['nade']=_n; out['hand']=json.load(open('hand.json'))
for q in('kit','car'): d=json.load(open(q+'.json')); d.pop('info'); out[q]=d
for a,b in NM.items():
    for k in('','_n','_o'):
        if os.path.exists(A+f'gun_{a}{k}.webp'): shutil.move(A+f'gun_{a}{k}.webp',A+f'gun_{b}{k}.webp')
for k in('','_n','_o'):
    if os.path.exists(A+f'gun_mg{k}.webp'): os.remove(A+f'gun_mg{k}.webp')
import base64,numpy as np
def widen(n,y0,z0,r0,r1,o0,o1):   # peep sights you can see through at arm's length from the lens
    g=out[n]; P=np.frombuffer(base64.b64decode(g['p']),'<i2').reshape(-1,3).astype(float)/20000; x=P[:,0]; y=P[:,1]-y0; r=np.hypot(x,y); near=abs(P[:,2]-z0)<.0016
    for a,b in((r0,r1),(o0,o1)): k=near&(abs(r-a)<.00045); P[k,0]*=b/r[k]; P[k,1]=y0+y[k]*b/r[k]; print(n,'ring',k.sum())
    g['p']=base64.b64encode(np.round(P*20000).astype('<i2').tobytes()).decode()
widen('garand',.0855,.0010,.0024,.0048,.0068,.0078); widen('thompson',.0905,.0120,.0021,.0046,.0072,.0078); widen('bar',.0960,-.0080,.0022,.0048,.0078,.0084)
json.dump(out,open(A+'guns.json','w')); print('KB',os.path.getsize(A+'guns.json')//1024)
