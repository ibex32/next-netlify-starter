"""Gives every asset its voice.  python3 soundforge/voices.py          writes sounds/voices.json and says who is still silent
 An asset does not get its own recordings: it gets a card saying what it does (tap, drop, open, burn...) and which shared sound does it, pitched by its size. A jug and a crock are one voice, two sizes.
 "a|b" means a is what it needs and b stands in until a exists; the stand-in is counted as missing. New families: add a line. With no line, the matter and tags decide and the card is marked guessed."""
import json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__))+'/../'
WOOD='tap=wood-light hit=timber-hit drop=wood-light'; HEAVY='tap=timber-tap hit=wood-heavy drop=wood-heavy drag=timber-drag'; TIN='tap=tin-knock hit=tin-knock drop=tin-knock'
HOUSE='knock=wood-heavy latch=latch open=door-open shut=door-shut shutter=shutter step=timber-step creak=board-creak'; TREE='tap=timber-tap hit=wood-heavy chop=axe snap=branch-snap creak=tree-creak'
FIRST=[      # the first line that matches wins
('ww2-(barn|farmhouse)',HOUSE+' drip=drip'),('ww2-village','bell=bell-far'),('ww2-pigsty','tap=stone-tap hit=stone-knock step=straw'),('ww2-privy','knock=wood-heavy open=door-open shut=door-shut creak=board-creak'),
('ww2-basin','tap=tin-knock crack=ice-crack|stone-tap drop=tin-knock'),('ww2-(board|sign)-.*','tap=wood-light hit=timber-hit creak=iron-squeak'),('ww2-boots','drop=leather tap=cloth-tap step=snow-step'),
('ww2-canister','drop=sack-drop tap=cloth-tap drag=cloth-brush open=case-latch'),('ww2-cards','deal=cards tap=page'),('ww2-chair',HEAVY+' sit=seat-creak'),('ww2-churn.*','tap=drum-boom hit=drum-boom drop=drum-boom slosh=jerrycan'),
('ww2-crate.*',HEAVY+' open=case-latch'),('ww2-food-tin',TIN),('ww2-gate-hanging','creak=gate-field tap=wood-light hit=wood-heavy swing=gate-field'),('ww2-gate','open=gate-field shut=gate-field tap=wood-light hit=wood-heavy latch=latch'),
('ww2-grave.*','tap=wood-light dig=earth-dig|earth-fall wind=wire'),('ww2-heap','brush=straw step=straw'),('ww2-(helmet|steelhelm)',TIN),('ww2-jeep','tap=tin-knock hit=big-iron creak=iron-squeak'),('ww2-jerrycan',TIN.replace('hit=tin-knock','hit=drum-boom')+' slosh=jerrycan'),
('ww2-kilometre-stone','tap=stone-tap hit=stone-hit'),('ww2-ladder',WOOD+' creak=board-creak climb=timber-step'),('ww2-letters','turn=page tap=page'),('ww2-log-cover.*','tap=timber-tap hit=wood-heavy fall=earth-fall'),
('ww2-pack','drop=sack-drop brush=cloth-brush buckle=leather'),('ww2-parachute.*','flap=cloth-flap brush=cloth-brush'),('ww2-plasma','tap=glass-set break=glass-break'),('ww2-plough','tap=iron-tap hit=big-iron creak=iron-squeak drag=iron-drag'),
('ww2-pram','tap=tin-knock roll=iron-squeak'),('ww2-pump','pump=pump|iron-squeak pour=bucket tap=wood-heavy'),('ww2-ration-box','drop=card-box open=card-box tap=card-box'),('ww2-reel','tap=tin-knock unwind=iron-squeak twang=wire'),
('ww2-rifle-.*','bolt=rifle-bolt drop=wood-heavy tap=iron-tap'),('ww2-sandbags','tap=sack-drop hit=sack-drop'),('ww2-shell-tubes','tap=card-box drop=card-box'),('ww2-shelter','flap=cloth-flap brush=cloth-brush'),
('ww2-sherman','tap=big-iron hit=big-iron creak=iron-squeak drip=drip'),('ww2-stove','tap=tin-knock burn=fire bubble=pot-bubble'),('ww2-stretcher','tap=cloth-tap drop=wood-light creak=leather'),('ww2-suitcase','open=case-latch drop=card-box brush=cloth-brush'),
('ww2-tele','ring=phone-bell crank=iron-squeak drop=leather'),('ww2-tin.*',TIN+' open=case-latch'),('ww2-waggon',HEAVY+' roll=wheel-wood'),('ww2-water-butt',HEAVY+' splash=water-stir'),('ww2-wicker','tap=basket|wood-light drop=basket|wood-light'),('ww2-wire','pluck=wire shake=wire'),
('field-car','run=engine tap=tin-knock hit=big-iron'),
('apple|onion|pears','tap=soft-thud drop=soft-thud cut=cut'),('cheese|loaf|rolls','tap=soft-thud drop=soft-thud cut=cut'),('hams','tap=soft-thud drop=sack-drop cut=cut sway=rope-creak'),('onions-string|herbs-hanging','brush=leaves sway=leaves'),
('axe','tap=wood-light hit=iron-hit drop=wood-light chop=axe'),('pickaxe','tap=iron-tap hit=stone-hit drop=iron-hit dig=earth-dig|earth-fall'),('spade-rusted','tap=iron-tap drop=iron-hit scrape=iron-drag dig=earth-dig|earth-fall'),('hammer','tap=iron-tap hit=anvil drop=iron-hit'),
('sword|dagger','draw=blade-draw clash=blade-clash tap=iron-tap drop=iron-hit scrape=iron-drag'),('knife','draw=blade-draw cut=cut tap=iron-tap drop=iron-tap'),('shield','block=shield tap=wood-light drop=wood-heavy'),
('fire-irons','tap=iron-tap rattle=iron-rattle scrape=iron-drag'),
('bank-(lip|bank)|roots-(bank|broken|pine)|root-single','brush=grass step=grass fall=earth-fall snap=branch-snap'),('wall-field|stones-fallen','tap=stone-tap hit=stone-knock scrape=stone-drag fall=earth-fall'),('midden','brush=straw step=straw dig=earth-dig'),
('bank-steps','step=stone-step tap=stone-tap scrape=stone-drag'),('bank-wall','tap=stone-tap hit=stone-knock scrape=stone-drag fall=earth-fall'),
('barrel',HEAVY+' splash=water-stir'),('basket.*','tap=basket|wood-light drop=basket|wood-light'),('bed-.*','sit=seat-creak brush=cloth-brush rustle=straw tap=timber-tap'),('bench.*|settle-.*|stool.*|chair-.*',HEAVY+' sit=seat-creak'),('cradle','rock=seat-creak tap=wood-light brush=cloth-brush'),
('besom','sweep=sweep|straw tap=wood-light drop=wood-light'),('board-cutting|spoon|toy|bowl.*|candlestick',WOOD),('book','turn=page drop=book-shut shut=book-shut'),('boots','drop=leather creak=leather step=timber-step'),
('boulder|rock-moss.*','tap=stone-tap hit=stone-hit step=stone-step brush=cloth-brush'),('rock-(dark|flat)','tap=stone-tap drop=stone-knock hit=stone-knock'),('statue-.*','tap=stone-tap hit=stone-hit scrape=stone-drag'),
('branch-.*','snap=branch-snap step=branch-snap drop=wood-light'),('fallen-trunk.*|stump-mossy|root-arch','tap=timber-tap hit=wood-heavy step=timber-step chop=axe creak=tree-creak'),
('bucket.*',WOOD+' splash=bucket stir=water-stir'),('trough','tap=timber-tap stir=water-stir drip=drip'),('well','wind=winch splash=bucket creak=rope-creak tap=stone-tap drip=drip'),
('candle','tap=soft-thud drop=soft-thud'),('candle-holder|goblets','tap=copper-knock drop=copper-knock'),('caravan-wagon|handcart','roll=wheel-wood creak=board-creak tap=timber-tap hit=wood-heavy'),
('cauldron','bubble=pot-bubble tap=copper-knock hit=copper-knock chain=chain-shut'),('pan-copper|pot-copper|jug-copper','tap=copper-knock hit=copper-knock drop=copper-knock'),('crock|jar|jug|cup|platter','tap=pot-set drop=pot-set break=pot-break'),
('chest','open=chest-lid shut=chest-lid latch=latch tap=timber-tap hit=wood-heavy drag=timber-drag'),('press-carved|cupboard-.*','open=cupboard shut=cupboard-shut tap=timber-tap hit=wood-heavy drag=timber-drag'),
('cloth-left','brush=cloth-brush drop=cloth-tap'),('mat','brush=cloth-brush step=cloth-step rustle=straw'),('pegs','brush=cloth-brush tap=wood-light'),('sack','drop=sack-drop tap=cloth-tap drag=cloth-brush'),('washing-line','flap=cloth-flap creak=rope-creak brush=cloth-brush'),
('crate-plain',HEAVY),('table.*',HEAVY+' creak=board-creak'),('shelf-.*','tap=timber-tap drop=wood-light creak=board-creak'),
('door-great','open=gate-open shut=gate-shut bar=bar|wood-heavy knock=timber-hit latch=latch'),('door-leaf','open=door-open shut=door-shut latch=latch knock=wood-heavy'),('gatehouse','open=gate-open shut=gate-shut chain=chain-open slack=chain-shut bar=bar|wood-heavy knock=timber-hit step=timber-step creak=tree-creak'),
('jetty','tap=timber-tap hit=wood-heavy step=timber-step creak=board-creak'),('sward','brush=grass step=grass'),('boat-shed','tap=timber-tap hit=wood-heavy creak=board-creak|rope-creak step=timber-step'),('garden-bed|verge','brush=leaves step=grass dig=earth-dig|earth-fall'),('straw-strewn','brush=straw step=straw'),('home|room|house-(fen|forest)',HOUSE),('palisade','tap=timber-tap hit=wood-heavy creak=tree-creak'),('fence-(rail|wattle)','tap=wood-light hit=timber-hit creak=board-creak snap=branch-snap'),
('wallside','tap=wood-light hit=timber-hit drop=wood-heavy fall=stack|wood-heavy break=pot-break'),('fish-rack','tap=wood-light creak=rope-creak brush=cloth-brush'),('fern|weed|nettle|shrub-thin','brush=leaves step=leaves'),('grass-dry','brush=grass step=grass'),('rushes','brush=straw step=straw'),('reed-bed','sway=reeds brush=grass'),('moss-hanging','brush=leaves'),
('fire-pit','burn=fire tap=stone-tap'),('pyre','burn=fire tap=wood-light fall=stack|wood-heavy'),('firewood|log-pile','tap=wood-light drop=wood-heavy fall=stack|wood-heavy'),('peat-stack','tap=soft-thud drop=sack-drop'),
('lamp-post|lantern-wood','creak=iron-squeak tap=wood-light'),('lantern|oil-lamp','creak=iron-squeak tap=glass-set drop=copper-knock break=glass-break'),
('loom','weave=loom tap=wood-light creak=board-creak'),('spinning-wheel','spin=wheel-wood tap=wood-light creak=seat-creak'),('spindle','spin=cloth-brush drop=wood-light'),
('pier','step=timber-step creak=board-creak water=water-lap'),('rat','scuttle=rat'),
('tree-oak-green|tree-fir','sway=tree-wind brush=leaves '+TREE),('tree-oak-brown|willow-pollard','sway=tree-wind '+TREE),('tree-.*',TREE)]
BY={'timber':WOOD,'stone':'tap=stone-tap hit=stone-hit drop=stone-knock','iron':'tap=iron-tap hit=iron-hit drop=iron-hit','cloth':'brush=cloth-brush drop=cloth-tap','ground':'brush=leaves step=grass','rope':'tap=cloth-tap creak=rope-creak'}
def shelf():
    S={}
    for m,A in json.load(open(H+'sounds/takes.json')).items():
        for a,n in A.items(): S[f'{m}-{a}']=dict(files=[f'{m}-{a}-{i+1}.wav' for i in range(n)],db=dict(tap=60,hit=80,step=62,brush=50,creak=66,rattle=70)[a],at=2,matt='in use')
    for a in json.load(open(H+'sounds/gatehouse/sounds.json')):
        if a['id'] in('gate-open','gate-shut','chain-open','chain-shut'): S[a['id']]=dict(files=['gatehouse/'+f for f in a['files']],db=a['db_at_1m'],at=6,matt=a.get('matt','not heard'))
    for b in('village','things'):
        p=H+f'sounds/{b}/sounds.json'
        for a in (json.load(open(p))['sounds'] if os.path.exists(p) else []):
            s=S.setdefault(a['kind'],dict(files=[],db=a['db_at_1m'],at=a['heard_at'],matt=a['matt'])); s['files'].append(f"{b}/{a['file']}")
            if a['loop']: s['loop']=1
            if a.get('era'): s['era']=1
    return S
def build():
    P=json.load(open(H+'props.json')); S=shelf(); A={}; bad=[]
    for i,p in P.items():
        f=re.sub(r'-[a-z]$','',i); r=next((v for k,v in FIRST if re.fullmatch(k,f) or re.fullmatch(k,i)),None); g=r is None
        if g: t=' '.join(p.get('tags',[])); m=p.get('matter'); m=[q.split('/')[0] for q in m] if isinstance(m,list) else [m] if m else []; r=BY.get(next((q for q in m if q in BY),None) or ('timber' if 'wood' in p.get('says','')+t else 'stone' if 'stone' in p.get('says','')+t else 'timber'),WOOD)
        c={}; miss=[]
        for w in r.split():
            a,k=w.split('='); need,*rest=k.split('|'); use=next((q for q in [need,*rest] if q in S),None)
            if need not in S: miss.append(f'{a}: {need}')
            if use: c[a]=use
            if use and S[use].get('era') and not re.match('ww2-|field-car',i): bad.append(f'{i} would use {use}, a 1940s sound')
        b=p['box']; s=max(.05,((b[3]-b[0])*(b[4]-b[1])*(b[5]-b[2]))**(1/3)); A[i]=dict(does=c,rate=round(min(1.25,max(.8,(.45/s)**.14)),2))      # bigger things speak lower, gently: the recording already has a size of its own
        if miss: A[i]['missing']=miss
        if g: A[i]['guessed']=1
    return S,A,bad
def main():
    S,A,bad=build(); used={k for a in A.values() for k in a['does'].values()}; dumb=[i for i,a in A.items() if not a['does']]; miss={}
    for i,a in A.items():
        for m in a.get('missing',[]): miss.setdefault(m.split(': ')[1],[]).append(i)
    json.dump(dict(about='Made by soundforge/voices.py. Do not edit.',sounds={k:v for k,v in S.items() if k in used},assets=A),open(H+'sounds/voices.json','w'),separators=(',',':'),ensure_ascii=False)
    n=sum(len(a['does']) for a in A.values()); full=sum(1 for a in A.values() if a['does'] and 'missing' not in a)
    print(f"voices: {len(A)-len(dumb)} of {len(A)} assets speak, {full} with every sound they need. {n} jobs done by {len(used)} shared sounds ({sum(len(S[k]['files']) for k in used)} takes)")
    if miss: print('still missing: '+'; '.join(f"{k} ({len(v)}: {', '.join(v[:3])}{'...' if len(v)>3 else ''})" for k,v in sorted(miss.items(),key=lambda a:-len(a[1]))))
    g=[i for i,a in A.items() if a.get('guessed')]
    if g: print('guessed from their matter, give them a line in soundforge/voices.py: '+', '.join(g))
    gone=[f for s in S.values() for f in s['files'] if not os.path.exists(H+'sounds/'+f)]
    for t,L in(('silent',dumb),('files not there',gone),('wrong century',bad)):
        if L: print(t+':',', '.join(L)); 
    return 1 if dumb or gone or bad else 0
if __name__=='__main__': sys.exit(main())
