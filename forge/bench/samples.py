"""One example of every part, made on its own. forge.py pyramid --try builds them all in every version, so a part that leans on something its old recipe did is caught here and not in the night."""
from forge.bench import *; from forge.bench.bent import *; from forge.bench.growth import *; from forge.bench.roof import *; from forge.bench.stone import *; from forge.bench.wall import *; from forge.bench import wright as W
X,Y,Z=V3((1,0,0)),V3((0,1,0)),V3((0,0,1)); OUT=-Y; P=lambda x,z,d=0:V3((x,-d,z)); FLAT=lambda x,z,d=0:V3((x,0,z)); yes=lambda u,v:True; SLOPE=lambda u,v:V3((u,v*.8,1+v*.6)); RING=lambda y,r:[V3((r*math.cos(a),y,.5+r*math.sin(a))) for a in[i*6.2832/8 for i in range(8)]]
LIMB=[[(V3((0,0,z)),.22-.03*z) for z in(0,.8,1.6,2.4,3.2,3.6)],[(V3((.05+.45*i,.05*i,2.2+.12*i)),.10-.012*i) for i in range(6)]]; KIND=dict(r=.22,flute=.1,moss=.5,twigs=3); WANT=dict(master=9000,pc=9000,headset=2500,far=500,hit=3000); D=lambda n:np.random.default_rng(n)
SAMPLES={
'cushion':lambda s:soft(s,(0,0,.2),.4,.2,.4,'cloth/burlap',.05,.02,.01),
'cord':lambda s:pipe(s,[(0,0,0),(.2,.1,.3),(.5,0,.1)],.01,'rope/hemp'),
'webbing':lambda s:strap(s,[(0,0,.1),(.3,.1,.1),(.6,0,.1)],.04),
'carved-length':lambda s:loft(s,[(0,.2,.04,.06,.9),(.4,.2,.05,.08,.9),(.8,.2,.03,.04,.9)],'timber/walnut'),
'rod':lambda s:rod(s,(0,0,0),(0,0,1),.03),
'turned-metal':lambda s:lathed(s,[(0,0),(.1,0),(.12,.2),(.05,.3)]),
'turned-smooth':lambda s:spun(s,[(.13,0),(.12,.05),(.08,.12),(0,.15)],'iron/forged',14),
'wheel-tyred':lambda s:tyre(s,(0,0,.36),.36,.17),
'moss-curtain':lambda s:curtain(s,[(V3((-1+.3*i,0,2)),.05) for i in range(8)],D(3)),
'limbs-fused':lambda s:fuse(s,LIMB,KIND,5,.03,WANT),
'twigs':lambda s:twigs(s,LIMB,[[(V3((.5+.1*i,.1*i,2.6+.1*i)),.02) for i in range(6)]],KIND,'oak',5,'oak'),
'leaves':lambda s:leaves(s,[[(V3((math.cos(a)*(.5+.1*i),math.sin(a)*(.5+.1*i),2.6+.1*i)),.02) for i in range(6)] for a in(0,2,4)],5,'leaf/oak',1.),
'moss-on-limbs':lambda s:bearded(s,LIMB[1:]+[[(V3((-.3*i,0,2.4+.05*i)),.08) for i in range(6)]],KIND,5,1.),
'turf':lambda s:turf(s,(0,0,.1),X,Y,Z),
'straw-loose':lambda s:straws(s,lambda x,y:0.,1,1,60),
'greens':lambda s:[greens(s,(.5*i,0,0),k) for i,k in enumerate(('cabbage','kale','leek','stump'))],'hurdle':lambda s:hurdle(s,[(0,0),(1.2,0),(1.5,.8)],.3),
'log':lambda s:log(s,(0,0,.1),(1,0,.1),.1,0,8),
'roof':lambda s:roof(s,0,-2,2,1.6,2.,1.6),'roof-shingles':lambda s:roof(s,0,-2,2,1.6,2.,1.6,cover='shingle'),'roof-slates-house':lambda s:roof(s,0,-2,2,1.6,2.,1.6,cover='slate'),'roof-thatch':lambda s:roof(s,0,-2,2,1.6,2.,1.6,cover='thatch'),
'roof-slates':lambda s:slated(s,SLOPE,0,2,0,1.5,yes),'roof-slates-broken':lambda s:slates(s,SLOPE,0,2,0,1.5,.4,.4,yes),
'stone':lambda s:stone(s,(0,0,.1),X,Y,Z,.4,.3,.2,'stone/hewn'),'stone-wall-dry':lambda s:lay(s,2.,lambda x:.9),'stones-fallen':lambda s:loose(s,10,0,0,.8,.6),
'stone-facing':lambda s:coursed(s,FLAT,OUT,2.,lambda x:1.6),'wall-broken-top':lambda s:heads(s,FLAT,X,OUT,2.,lambda x:.8+.1*x,.5,1.6),
'stone-squared':lambda s:squared(s,(0,0,.2),X,.5,.3,.3,'stone/hewn'),'quoins':lambda s:quoins(s,0,0,1.6,-1,-1),'stone-dressed':lambda s:dressed(s,(0,0,.2),X,Y,Z,.5,.3,.3),'opening-surround':lambda s:surround(s,FLAT,0,.8,.6,1.6,OUT),'chimney':lambda s:chimney(s,0,0,0,2.4),
'wall-timber':lambda s:wall(s,(0,0,0),X,OUT,3.,2.3,[(.6,1.2,.9,1.5,'lit'),(1.8,2.6,0,1.85,'door')]),'reveal':lambda s:reveal(s,P,0,1,0,1,0,-.1,'timber/weathered'),'window':lambda s:window(s,P,OUT,0,.7,.9,1.6,'dark'),'lead-strip':lambda s:lead(s,V3((0,0,0)),V3((0,0,.5)),OUT),
'door':lambda s:door(s,P,OUT,0,.8,0,1.9,'door'),'iron-strap':lambda s:iron(s,V3((0,0,1)),V3((.6,0,1)),OUT,.05,.01),'iron-ring':lambda s:ring(s,V3((0,0,1)),OUT,.06),'gable':lambda s:gable(s,0,0,-1,1.6,2.,1.8),'boards-battened':lambda s:planks(s,(0,0,0),(1,0,0),1.2,OUT),'window-farm':lambda s:farmwin(s,FLAT,0,.8,.8,1.7,OUT,X,'open'),
'swept-rings':lambda s:W.sweep(s,'timber/oak',[RING(0,.2),RING(.4,.25),RING(.9,.15)]),'bent-length':lambda s:W.tube(s,'timber/weathered',[(math.cos(a),0,math.sin(a)) for a in(0,.5,1,1.5,2,2.6,3.14)],W.box(.05,.03)),
'turned':lambda s:W.turned(s,'timber/weathered',(0,0,0),Z,[(0,.1),(.3,.14),(.6,.08)],10),'wheel-spoked':lambda s:W.wheel(s,(0,0,.6),.6,X),'fish-dried':lambda s:[fish(s,(.4*i,0,1),.5,k) for i,k in enumerate(('round','split','eel'))],'lashing':lambda s:lash(s,(0,0,.5),(1,0,1),(-1,0,1),.05),'trunk-post':lambda s:W.trunk(s,(0,0,-.4),(.1,0,2.2),.14,point=.4),'windlass-ground':lambda s:W.windlass(s,(0,0,0)),'crock-broken':lambda s:W.crock(s,(0,0,0)),'barrel':lambda s:W.barrel(s,(0,0,0)),'sack-lying':lambda s:W.sack(s,(0,0,0)),'crate':lambda s:W.crate(s,(0,0,0)),'bale':lambda s:W.bale(s,(0,0,0)),'rock':lambda s:W.rock(s,(0,0,.2),.3)}
