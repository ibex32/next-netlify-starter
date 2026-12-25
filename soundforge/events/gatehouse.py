"""What a gatehouse at night has to be able to say. Sizes are from forge/assets/gatehouse.py: a gap of 3.7 m, two leaves of 1.85 by 3.6 m, 8 cm oak, about 370 kg each.
spl: how loud it really is at one metre (estimates, from what like things measure). at/hits: seconds. db: against the loudest layer. pitch: semitones; big slow things sit lower."""
NO=' | people talking | music | birds singing | a car'
def ev(says,spl,secs,like,unlike,layers,**k): return dict(says=says,spl=spl,secs=secs,like=like,unlike=unlike,layers=layers,**k)
def L(find=None,**k): return dict(find=find,**k)
EVENTS={
'gate-shut':ev('Both leaves swung to and meeting',100,5.6,['a huge heavy wooden gate creaking and slamming shut','a big old wooden barn door closing with a deep boom'],['a small cupboard door closing','a plastic box closing','a drum being hit','a car door closing'],{
  'groan':L('an old heavy wooden gate creaking slowly on rusty hinges'+NO,len=(1.2,4.),at=.0,fit=3.62,pitch=-3,db=-11,lp=5200,ends=.06,swell=1,must=r'creak|squeak|groan|hinge|gate'),
  'drag':L('something heavy dragged over gravel and earth'+NO,len=(1.5,4.),at=.35,fit=3.2,pitch=-3,db=-21,hp=90,lp=5000,ends=.3),
  'slam':L('a huge heavy wooden door slamming shut in a castle'+NO+' | a car door',len=(.25,.95),at=3.62,tight=1,pitch=-3,db=0,ends=.3,must=r'door|gate|barn|slam',never=r'car\b|toilet|cupboard|cabinet'),
  'slam2':L('a heavy barn door banging closed'+NO+' | a car door',len=(.25,.8),at=3.655,tight=1,must=r'door|gate|barn|slam|wood',never=r'car\b|cupboard|cabinet',pitch=-5,db=-5,lp=3500,ends=.25),
  'body':L(model='boom',at=3.62,tight=1,db=-3,lp=900),
  'iron':L('a heavy iron latch and bolt clanking on a wooden door'+NO,len=(.15,.9),at=3.70,must=r'latch|bolt|lock|iron|metal|gate',pitch=-2,db=-13,hp=250,ends=.2)}),
'gate-open':ev('One leaf dragged open',84,5.,['a huge old wooden gate creaking open slowly','an old barn door opening on rusty hinges'],['a small cupboard door opening','a cat','a violin','a car door'],{
  'unstick':L('a heavy wooden door knocked loose, a dull wooden thud'+NO,len=(.15,1.),at=.05,pitch=-4,db=-5,ends=.15),
  'groan':L('an old heavy wooden gate creaking slowly on rusty hinges'+NO,len=(1.4,5.),at=.3,fit=4.1,must=r'creak|squeak|groan|hinge|gate',pitch=-3,db=0,lp=6000,ends=.5),
  'groan2':L('a long low wooden creak, timber under strain'+NO,len=(.8,4.),at=.7,fit=3.3,must=r'creak|squeak|groan|hinge|gate|wood',pitch=-7,db=-8,lp=3000,ends=.5),
  'drag':L('something heavy dragged over gravel and earth'+NO,len=(1.5,4.),at=.5,fit=3.8,pitch=-3,db=-12,hp=80,lp=5000,ends=.5)}),
'bar-drop':ev('The oak bar let down into its iron brackets',92,2.2,['a heavy wooden beam dropped into iron brackets, barring a door','a heavy wooden bar locking a castle gate'],['a drum being hit','a plastic object dropped','glass breaking','a pencil dropped'],{
  'slide':L('a heavy wooden plank sliding against wood'+NO,len=(.3,1.5),at=.0,fit=.75,must=r'wood|plank|timber|log|lumber|beam|board|door|gate|crate|pallet|slid|drag',pitch=-3,db=-15,ends=.15),
  'end1':L('a heavy wooden plank dropped with a dull thud'+NO,len=(.12,.6),at=.72,tight=1,must=r'wood|plank|timber|log|lumber|beam|board|door|gate|crate|pallet',pitch=-4,db=0,ends=.2),
  'end2':L('a heavy wooden plank dropped with a dull thud'+NO,len=(.12,.5),at=1.04,must=r'wood|plank|timber|log|lumber|beam|board|door|gate|crate|pallet',pitch=-2,db=-4,ends=.2,other=1),
  'body':L(model='boom',at=.725,db=-7,v=.6,lp=700),
  'iron':L('a heavy iron clank, blacksmith metal hitting metal'+NO+' | a bell',len=(.1,.6),at=.735,must=r'metal|iron|anvil|clank|clang|latch|bolt|hammer|steel',pitch=-3,db=-10,hp=300,lp=8000,ends=.2),
  'iron2':L('a heavy iron clank, blacksmith metal hitting metal'+NO+' | a bell',len=(.1,.5),at=1.055,must=r'metal|iron|anvil|clank|clang|latch|bolt|hammer|steel',pitch=-1,db=-13,hp=300,lp=8000,ends=.2,other=1)}),
'chain':ev('A chain pulled through its iron ring and let fall',82,2.9,['a heavy iron chain rattling and being dragged','a big rusty chain pulled through a metal ring'],['coins','keys jangling','a tambourine','glass clinking','a bicycle'],{
  'links':L('a single dull clink of iron on iron'+NO+' | coins | glass | a bell',len=(.04,.22),hits='links',pitch=-3,db=0,hp=180,lp=11000,ends=.05,must=r'metal|iron|steel|anvil|chain|clink|clank',never=r'coin|glass|bell|cymbal|key'),
  'run':L('a heavy iron chain rattling'+NO+' | keys jangling | a bicycle',len=(.6,3.),at=0,fit=2.05,must=r'\bchain|shackle|rattl.*metal|metal.*rattl',never=r'saw|key|necklace|bik|bicycl|whistle|lamp',pitch=-2,db=-3,hp=120,ends=.3),
  'heap':L('a heavy chain dropped in a heap'+NO+' | coins',len=(.15,.9),at=1.98,must=r'\bchain|shackle|steel.*drop|metal.*(drop|fall)',never=r'saw|key|bik|bicycl|coin|necklace',pitch=-3,db=-3,hp=80,ends=.3)}),
'step':ev('One boot on the boards of the guard walk',70,.75,['a single slow footstep of a heavy boot on wooden floorboards','a man in boots walking on a wooden platform'],['high heels clicking','running on gravel','a drum being hit','typing on a keyboard'],{
  'boot':L('one slow heavy boot footstep on a hollow wooden floor'+NO+' | high heels',len=(.12,.5),at=0,must=r'(foot|step|boot|walk|stair).*(wood|floorboard|deck|plank)|wood.*(foot|step|boot|walk)',never=r'tile|carpet|heel|sneaker|snow',pitch=-1,db=0,ends=.12),
  'board':L('a floorboard creaking under a foot'+NO,len=(.2,.8),at=.09,pitch=-3,db=-17,ends=.2),
  'body':L(model='thump',at=.004,db=-9)},takes=6),
'touch':ev('Finger bones drawn slowly down the outside of the planks',58,3.2,['fingernails scratching slowly down a wooden door','something scraping along rough wood'],['writing with a pencil','a dog scratching itself','a zip','paper crumpling'],{
  'nails':L('fingernails scratching slowly on rough wood'+NO+' | paper | writing',len=(.3,2.),at=.0,fit=2.6,must=r'scratch|scrap|claw|nail|drag|rub|rasp|\bsaw|stick',never=r'pencil|writing|paper|pen\b|record|vinyl|dj|turntable|drawing',pitch=-2,db=0,hp=140,ends=.4),
  'grain':L('a dry stick scraping over wooden boards'+NO+' | paper',len=(.3,2.),at=.2,fit=2.4,must=r'scratch|scrap|claw|nail|drag|rub|rasp|\bsaw|stick',never=r'pencil|writing|paper|pen\b|record|vinyl|dj|turntable|drawing',pitch=-5,db=-6,hp=100,ends=.4),
  'ticks':L('a dry bone or stick tapping on wood'+NO,len=(.04,.3),hits='ticks',pitch=0,db=-9,hp=200,ends=.05)},path='struck'),
'taps':ev('It tries the boards: a few uneven knocks, listening between them',64,4.2,['slow uneven knocking on a thick wooden door','a few dull knocks on a heavy wooden gate at night'],['cheerful knocking on a door','a drum rhythm','hammering nails','typing'],{
  'knock':L('a single dull knock on a thick heavy wooden door'+NO+' | drum',len=(.06,.4),hits='taps',must=r'knock|door|wood|tap|thud',pitch=-4,db=0,lp=5000,ends=.12),
  'body':L(model='thump',hits='taps',db=-7),
  'bone':L('a dry bone or stick tapping on wood'+NO,len=(.04,.3),hits='taps',pitch=-1,db=-11,hp=300,ends=.05)},path='struck'),
'lean':ev('Its weight comes onto the gate, stays, and goes',74,5.6,['heavy timber creaking and groaning under great strain','an old wooden ship hull creaking slowly'],['a cat','a door bell','a violin','a squeaky toy','a person farting','a frog croaking'],{
  'strain':L('a slow deep creak of heavy old timber, wooden ship'+NO+' | water | a person farting',len=(.35,1.7),hits='strains',pitch=-3,db=0,lp=5200,ends=.3,must=r'creak|groan|crack|wood|ship|boat|timber',never=r'knock|bird|frog'),
  'onset':L('a heavy wooden door knocked loose, a dull wooden thud'+NO,len=(.1,.6),at=.0,pitch=-6,db=-7,lp=2200,ends=.2,must=r'wood|door|gate|thud'),
  'body':L(model='thump',hits='strains',db=-12),
  'iron':L('a small iron latch rattling on a door'+NO,len=(.1,.7),at=1.3,pitch=-3,db=-17,hp=250,ends=.2,must=r'latch|lock|metal|bolt|chain'),
  'crack':L('a sharp crack of splitting wood'+NO,len=(.05,.4),at=3.1,pitch=-2,db=-8,ends=.1,must=r'crack|snap|break|split|wood')},path='struck'),
'wind':ev('Wind over the wall, in the pines and through the gaps',46,40.,['cold wind blowing through trees at night','wind howling around an old wooden building'],['traffic noise','the sea','a vacuum cleaner','static noise','an aeroplane'],{
  'real':L('cold winter wind blowing in the trees outside'+NO+' | the sea | rain | microphone noise',len=(9,60),bed=1,db=0,hp=60,lp=2400,must=r'winter|gale|storm|wind',never=r'arctic|chime|whistl|howl|helado'),
  'howl':L('wind whistling and howling through the gaps of an old house'+NO+' | rain | a flute',len=(6,60),bed=1,db=-11,hp=90,lp=2200,never=r'arctic|chime|kitchen'),
  'pines':L(model='wind:pines',bed=1,db=-10),'slits':L(model='wind:slits',bed=1,db=-15)},takes=1,loop=1),
}

# recordings of the real thing, picked by what their owners called them (not by the machine ear), so the critic has something honest to compare with
REAL={
'gate-shut':r'(slam|shut|clos|bang).*(gate|barn|heavy|castle|wood)|(gate|barn|heavy|castle|wood\w*) .*(slam|shut|clos|bang)',
'gate-open':r'(creak|squeak|squeal).*(gate|door|hinge)|(gate|door|hinge).*(creak|squeak|squeal)',
'bar-drop':r'(plank|timber|\blog\b|beam|lumber|wood\w*).*(drop|fall|thud|impact|hit)|(drop|fall|thud|impact|hit).*(plank|timber|\blog\b|beam|lumber|wood)',
'chain':r'\bchains?\b(?!saw)','step':r'(foot|boot|step).*wood|wood.*(foot|boot|step)',
'touch':r'(scratch|scrap).*(wood|door|wall|nail|board|stone|concrete|metal)|(wood|door|nail|board).*(scratch|scrap)',
'taps':r'knock.*(door|wood)|(door|wood).*knock','lean':r'(wood|timber|ship|floor|tree|bed|chair|boat|beam|stair).*(creak|groan)|(creak|groan).*(wood|timber|ship|floor|tree|bed|chair|boat|beam|stair)',
'wind':r'\bwind(y)?\b(?!.*(chime|instrument|up|turbine))'}
for k,v in REAL.items(): EVENTS[k]['real']=v
for k in('step','bar-drop'): EVENTS[k]['blow']=1
EVENTS['taps']['gaps_ok']=EVENTS['lean']['gaps_ok']=1

# what each sound cannot do without. Everything else has to earn its place.
CORE={'gate-shut':('groan','slam'),'gate-open':('groan',),'bar-drop':('end1','end2'),'chain':('run',),'step':('boot',),'touch':('nails',),'taps':('knock',),'lean':('strain',),'wind':('real','howl','pines','slits')}
for k,v in CORE.items(): EVENTS[k]['core']=v
EVENTS['chain']['layers']['run'].update(db=0,len=(.9,3.)); EVENTS['chain']['layers']['links']['db']=-7; EVENTS['chain']['layers']['heap']['db']=-2
