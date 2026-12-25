"""The voices the asset inventory needs and the kit did not have. Shared: a jug, a jar and a crock all speak pot-set, pitched by size.
labels is '' where the owner's title is all there is to go on. era=1: 1940s things only, so modern titles are allowed. hear='*': judge two has no word for it."""
def v(says,labels,must,never='',secs=(.15,3),hear='*',pitch=0,want=3,db=66,at=3,loop=0,era=0): return dict(says=says,want=want,labels=labels,must=must,never=never,secs=secs,hear=hear,pitch=pitch,db=db,at=at,loop=loop,era=era)
KINDS={
# ---- struck, dragged, put down
'timber-drag':v('Heavy furniture dragged over boards','',r'(chair|table|stool|bench|furniture|crate|wood\w*).*(drag|scrap|slid|mov|push)|(drag|scrap|slid|mov|push)\w*.*(chair|table|stool|bench|furniture|crate|wood)','office|wheel|metal|door|plastic|sword',(.4,3),pitch=-2,db=72),
'stone-drag':v('Stone grinding on stone','',r'(stone|rock|brick|slab|tomb|gravestone).*(drag|scrap|slid|grind|mov|rub)|(drag|scrap|slid|grind|rub)\w*.*(stone|rock|brick|slab)','rolling|guitar|paper',(.4,3),pitch=-3,db=74),
'stone-knock':v('Two stones knocked together','',r'(stone|rock|pebble|brick).*(hit|drop|knock|fall|impact|throw|tap|clack)|(hit|drop|knock|fall|impact|throw)\w*.*(stone|rock|pebble|brick)','water|band|guitar|metal|drum|river',(.1,1.5),pitch=-2,db=78),
'iron-drag':v('Iron dragged over stone','',r'(metal|iron|steel).*(drag|scrap|scratch|slid)|(drag|scrap|scratch|slid)\w*.*(metal|iron|steel)','door|guitar|chair|string',(.3,3),pitch=-2,db=74),
'pot-set':v('A clay pot put down','',r'ceramic|pottery|clay|crock|flower ?pot|\bpot\b|jug|\bmug\b|\bbowl\b|\bplate\b','sing|tibet|dog|cat|metal|steel|cooking|boil|copper|toilet|bowling|break|smash|water|glass|potato|record|pan',(.08,1.2),pitch=-2),
'pot-break':v('Pottery smashing','',r'(ceramic|plate|pot|mug|vase|dish|tile|crockery|porcelain).*(break|smash|crash|shatter)|(break|smash|crash|shatter)\w*.*(ceramic|plate|pot|mug|vase|dish|tile|crockery|porcelain)','window|car',(.3,2.5),'Shatter Glass Breaking Smash Dishes Clatter Crash',pitch=-1,db=84),
'glass-set':v('A bottle or lamp glass set down','Glass',r'bottle|glass|jar','break|smash|shatter|crash|crush|wine glass sing|rub|water|pour|recycl|crunch',(.08,1.2),'Glass Clink Chink',db=64),
'copper-knock':v('A copper pan or pot knocked','',r'copper|\bpan\b|saucepan|cauldron|kettle|brass|cooking pot|metal bowl|metal pot','flute|pan pipe|steel ?pan|boil|whistl|fry|sizzl|band|section|instrument|sing',(.15,2.5),pitch=-2,db=74),
'tin-knock':v('A tin or steel helmet knocked','',r'\btin\b|\bcan\b|canister|helmet|metal box|tin can','trash|garbage|bin|soda|beer|open|coke|spray|water|whistle|recycl|crush|litter',(.08,1.5),pitch=0,db=72,era=1),
'drum-boom':v('A churn or big hollow vessel knocked','',r'barrel|oil ?drum|metal drum|churn|keg|metal tank|bin\b|dumpster','roll|drum ?kit|loop|gun|water|cabin|robin|lid',(.15,2.5),pitch=-2,db=80,era=1),
'big-iron':v('Heavy iron plate struck','',r'(metal|iron|steel).*(heavy|big|large|plate|sheet|hit|bang|impact|slam)|(heavy|big|large|hit|bang|impact|slam)\w*.*(metal|iron|steel)','door|gate|guitar|music|band|drum|small|light|trash',(.2,2.5),pitch=-3,db=88),
'soft-thud':v('Fruit, bread or cheese dropped on a board','',r'(apple|fruit|potato|vegetable|bread|onion|orange|meat|body|bag|cabbage|melon).*(drop|fall|thud|hit|impact|throw)|(drop|fall|thud|throw)\w*.*(apple|fruit|potato|vegetable|bread|onion|orange|meat|cabbage|bag|melon)','plastic|bite|crunch|water|splat|scream|coin',(.06,.9),pitch=0,db=60),
'sack-drop':v('A full sack put down','',r'sack|(bag|sand).*(drop|fall|thud|hit|throw)|sandbag|body ?fall|(drop|throw)\w*.*(bag|sack)','plastic|paper|bagpipe|zip|tea|crisp|chip|punch',(.12,1.4),pitch=-2,db=70),
'basket':v('Wicker creaking in the hand','',r'wicker|basket|cane|bamboo|rattan','ball|flute|curtain|chime|forest|hurricane|cocaine|court',(.2,2.5),pitch=0,db=58),
'straw':v('Straw or rushes underfoot','',r'straw|\bhay\b|dry grass|\brush(es)?\b','berry|hour|drink|suck|river|horse|traffic|water|stream|plastic|brook|mill|street',(.3,3),pitch=0,db=56),
# ---- growing things
'leaves':v('A hand or body through leaves','Rustle|Leaves|Wind|Walk',r'leaves|leaf|foliage|bush|shrub','blower|blowing|rake|vacuum|wind|rain|drum|book|kate',(.4,3.5),db=58),
'grass':v('Walking through long grass','Walk|Rustle|Leaves',r'grass|field|meadow|weeds|undergrowth','mow|cricket|horse|air|frog|bird|insect|glass|cut',(.8,5),'Walk Rustl Footstep Grass Crunch',db=58),
'reeds':v('Reeds moving in the wind','',r'reeds?\b|rushes|bulrush|corn ?field|tall grass|bamboo.*wind|wind.*(grass|reed|corn)','organ|instrument|clarinet|warbler|bird|sax|drum|frog|breed',(9,30),want=1,db=48,at=4,loop=1),
'branch-snap':v('A dry branch snapping','',r'(branch|twig|stick|wood).*(break|snap|crack)|(break|snap|crack)\w*.*(branch|twig|stick|wood)','fire|door|ice|bone|knuckle|glue|drum',(.05,1.2),pitch=-1,db=78),
'tree-creak':v('A big tree groaning in wind','',r'tree.*(creak|groan|crack|squeak|sway)|(creak|groan|squeak)\w*.*(tree|branch|trunk|bamboo)','bird|street|door|floor',(1,6),pitch=-3,db=66,at=10),
'tree-wind':v('Wind through a big tree in leaf','Wind|Rustl',r'(tree|forest|wood|leaves|pine|poplar|oak).*wind|wind.*(tree|forest|wood|leaves|pine|poplar|oak|bush)','chime|bird|window|rain|howl|mill|storm|water|sea|whistl',(9,30),'Wind Rustl',want=2,db=56,at=8,loop=1),
'earth-dig':v('A spade going into earth','',r'shovel|\bspade|digg?ing|\bdig\b|\bhoe\b|dirt','snow|coal|digital|drill|excavat|bike|horse|car\b|gravel road|ace',(.3,3),pitch=-1,db=72),
'earth-fall':v('Earth and small stones falling','',r'(dirt|earth|soil|gravel|sand|debris|rubble|stones|pebbles|rocks).*(fall|drop|pour|throw|slid)|landslide|rockslide|(pour|throw|fall|drop)\w*.*(dirt|earth|soil|gravel|sand|debris|rubble|pebbles)','quake|water|glass|coin|storm',(.4,3.5),pitch=-2,db=70),
# ---- water
'water-stir':v('A hand in a trough or pail of water','Water|Splash|Liquid|Slosh',r'splash|slosh|stir|hand.*water|water.*(hand|move|slosh|splash)|trough|basin','sea|ocean|wave|toilet|boat|pool|swim|car|rain|bath|shower|fall|big|jump|stone|fountain',(.4,4),'Water Splash Slosh Liquid',db=62),
'water-lap':v('Still water lapping at wooden posts','Water|Ocean|Waves|Stream',r'lapping|lap\b|(pier|dock|jetty|harbou?r|boat|lake).*(water|wave|lap)|(water|wave)\w*.*(pier|dock|jetty|harbou?r|boat|lake)','motor|engine|people|bird|gull|rain|ferry|horn|speed|laptop|storm',(9,30),'Water Wave Lap Slosh Gurgl Splash',want=2,db=54,at=4,loop=1),
'pot-bubble':v('Broth bubbling in an iron pot','Boiling|Water|Liquid|Gurgl|Bubble',r'boil|bubbl|simmer|cauldron','kettle|whistle|bong|gum|bath|synth|pipe|hookah|microwave|aquarium|under ?water|wrap|electric',(9,30),'Boil Bubbl Gurgl Liquid Water Sizzl',pitch=0,want=2,db=54,at=2,loop=1),
# ---- opening, sitting, working
'chest-lid':v('An iron-bound chest opened and shut','',r'chest|trunk|coffer|coffin|(wood\w*|old) box','treasure.*music|cough|breath|heart|tree|car|elephant|music|orchestra|chestnut|juke',(.3,3),pitch=-3,db=74),
'cupboard':v('A plank cupboard door','Cupboard_open_or_close|Door|Drawer|Wood|Squeak|Slam',r'cupboard|cabinet|wardrobe|closet|dresser|drawer','metal|filing|kitchen drawer cutlery|office|medicine|plastic|ikea|glass|desk',(.25,2.5),pitch=-2,db=70),
'latch':v('An iron door latch lifted','',r'latch|(old|iron|rusty|gate|barn|shed|church).*(lock|bolt|handle)|(lock|bolt)\w*.*(old|iron|rusty|gate|barn|shed|church)','car|bike|suit|seat|toilet|padlock combination|belt|electr|gun|rifle',(.12,1.6),pitch=-2,db=70),
'gate-field':v('A light wooden or iron-hung gate swinging','',r'\bgate\b','way|garage|electr|noise|gated|metro|airport|drum|car\b|synth|music|flood|effect|train',(.5,4),pitch=-1,db=74,at=8),
'seat-creak':v('A wooden chair or bench taking weight','',r'(chair|bench|stool|seat|bed|cradle|cot).*(creak|squeak|sit|rock|groan)|(creak|squeak|sit|rock)\w*.*(chair|bench|stool|seat|bed|cradle)|rocking chair','office|car|swivel|spring|leather|love|sex|metal',(.3,3),pitch=-2,db=62),
'board-creak':v('A floorboard giving underfoot','',r'(floor|stair|board|step|deck|wood).*(creak|squeak|groan)|(creak|squeak|groan)\w*.*(floor|stair|board|step|deck)','door|chair|tree|bird|gate|shoe|gym|boat',(.2,2),pitch=-2,db=66),
'rope-creak':v('Rope taking a load','',r'\brope|rigging|\bcord\b|hawser|mooring','jump|skip|record|chord|slope|europe|accord|telephone',(.3,3.5),pitch=-1,db=62),
'winch':v('A well windlass turning','',r'winch|windlass|\bwell\b.*(bucket|crank|water|wheel)|crank|pulley|water ?wheel|capstan','car|motor|electr|engine|start|drill|boat|phone|truck|prank|sail|music box|generator',(.6,5),pitch=-2,db=70),
'pump':v('A hand pump over a trough','',r'(hand|water|well|old|manual).*pump|pump.*(hand|water|well|old|manual)|\bpumping','heart|gas|petrol|electr|motor|air|bike|bicycle|tyre|tire|house|kin|station|engine|shotgun|foot|music|soap',(.5,5),want=2,db=74,era=1),
'loom':v('A loom beating: wood on wood, thread between','',r'\bloom\b|weav|shuttle|wooden (mechanism|machine|gear)|spinning ?wheel|treadle','space|bus|bloom|gloom|heir|power|factory',(.4,5),pitch=0,want=2,db=68),
'wheel-wood':v('A wooden wheel or barrow turning on its axle','',r'wheelbarrow|barrow|(wood\w*|old|squeak\w*|rusty).*(wheel|cart|axle)|(wheel|cart|axle)\w*.*(wood|squeak|creak|rusty)|hand ?cart|wagon','steering|ferris|train|shopping|car\b|roulette|skate|bicycle|spinner|office|cartoon|luggage|engine|passenger',(.8,6),pitch=-3,want=3,db=72,at=6),
'page':v('An old page turned','',r'\bpages?\b|(book|parchment).*(turn|flip|open)|(turn|flip)\w*.*(page|book)|parchment','facebook|web|mac|note|magazine|phone|synth|homepage',(.2,2),db=50,at=1),
'book-shut':v('A heavy book shut or put down','',r'\bbook\w*.*(clos|shut|slam|drop|thud|put|fall|open)|(clos|shut|slam|drop|thud|put|fall)\w*.*\bbook','facebook|mac|note|check|phone|scrap',(.08,1.2),pitch=-2,db=64,at=1),
'cloth-flap':v('Washing or canvas flapping','',r'(flag|cloth|canvas|sheet|tarp|sail|tent|fabric|washing|laundry|curtain|parachute|blanket).*(flap|wind|wave|shak|flutter|snap)|(flap|flutter|shak)\w*.*(flag|cloth|canvas|sheet|tarp|sail|tent|fabric|blanket|towel|clothes)','bird|wing|machine|metal|paper|sheet metal|sailing',(.5,5),pitch=-1,db=62,at=5),
'leather':v('Leather creaking and handled','',r'leather|\bboots?\b.*(put|drop|pull|creak|squeak)|saddle|\bbelt\b','jacket zip|car|conveyor|seat ?belt|whip|sofa|machine|fan|computer|reboot|football|cricket',(.2,2.5),db=56,at=2),
'sweep':v('A birch broom on a stone floor','',r'\bbroom|sweeping (the|floor|leaves|street|up)|floor sweep|\bbrush(ing)?\b.*(floor|stone|ground|yard)|besom','synth|frequency|filter|jazz|drum|snare|mine|curling|tooth|teeth|hair|machine|car|paint',(.6,4),db=60),
'cut':v('A knife through bread or onion on a board','Knife|Chop|Kitchen|Cutlery|Food|Scrape|Slice',r'(cut|chop|slic|knife)\w*.*(bread|onion|carrot|vegetable|potato|board|cabbage|apple|cucumber|celery|food)|(bread|onion|carrot|vegetable|potato|cabbage|apple)\w*.*(cut|chop|slic|knife)','electric|wood chop|paper|hair|plastic',(.2,2.5),db=60,at=2),
# ---- arms
'blade-draw':v('A blade leaving its sheath','',r'(sword|knife|blade|dagger|katana|machete).*(draw|sheath|scrap|slid|unsheath|pull|sharpen|grind|ring)|(draw|unsheath|sheath|sharpen)\w*.*(sword|knife|blade|dagger|katana)|scabbard','electric|draw(er|ing)|cartoon|synth|cook|kitchen|light ?sab|board',(.2,2),db=70,at=2),
'blade-clash':v('Sword on sword','',r'(sword|blade|saber|sabre|knife|knives|fencing).*(hit|clash|fight|clang|impact|strike|block)|swordfight|sword ?fight|(clash|clang)\w*.*(sword|blade|steel|metal)','light|laser|synth|cymbal|drum|kitchen',(.12,2),'Clang Sword Metal Ding Clink Chink Scrape Hammer Knife Cutlery',db=90,at=4),
'shield':v('A blow taken on a wooden shield','',r'shield|(wood\w*|plank|board).*(hit|strike|impact|smack|punch|blow|bash)|(hit|strike|smack|punch|bash)\w*.*(wood|plank|board)','wind ?shield|door|key|foot|step|glass|skate|snow|surf|guitar|block|metal|floor|drum',(.08,1.2),pitch=-3,db=86,at=3),
# ---- alive
'rat':v('A rat squeaking and scuttling','',r'\brats?\b|mouse|mice|rodent|guinea pig|hamster|gerbil','click|wheel|computer|scroll|trap|pad|cage|ratchet|optical|button|toy',(.2,3),'Mouse Squeak Rodent Animal Scrape Scratch Patter Rat Chirp',db=54,at=3),
# ---- 1940s only
'rifle-bolt':v('A rifle bolt worked','',r'(rifle|gun|bolt|weapon|shotgun|pistol|mauser|garand|m1|k98).*(bolt|cock|load|reload|rack|action|handl|clip|magazine|slide)|(cock|reload|rack|load)\w*.*(rifle|gun|bolt|shotgun|weapon|pistol)','nail|shot\b|shoot|fire|firing|laser|toy|water|staple|glue|lightning|door',(.15,2.5),db=72,at=2,era=1),
'engine':v('An old petrol engine turning over','',r'(old|vintage|jeep|tractor|truck|army|military|willys|land ?rover|antique|classic|1940|194\d).*(engine|start|idle|motor|car|run|drive|pass)|(engine|start|idle)\w*.*(old|vintage|jeep|tractor|truck|army|military|willys|land ?rover|classic)|jeep','race|electric|game|music|horn|bmw|computer|fire|loop|radio|door',(2,9),'Engine Vehicle Car Truck Idling Motor',want=2,db=86,at=8,era=1),
'jerrycan':v('Fuel sloshing in a can','',r'jerr?y ?can|gas ?can|(can|canister|tank|bottle|jug|barrel|container).*(slosh|shak)|slosh','bath|boot|snow|mud|plastic|coke|soda|sea|stomach|washing',(.3,3),want=2,db=62,at=2,era=1),
'phone-bell':v('A field telephone ringing','Telephone|Ringtone|Bell',r'(old|antique|vintage|rotary|field|classic|1940|194\d|bakelite).*(phone|telephone)|(phone|telephone)\w*.*(old|antique|vintage|rotary|classic|bell)','dial|mobile|cell|digital|modem|voice|hang|busy|synth|answer|line|booth|click|pick',(.6,5),'Telephone Bell Ring',want=2,db=80,at=5,era=1),
'wire':v('Taut wire plucked and shaken','',r'\bwire|fence.*(hit|wire|metal|rattle|twang|chain)|barbed|\bcable\b.*(hit|twang|snap|tap)|twang','less|tap|guitar|bass|telephone|firewire|electr|noise|buzz|synth|harp|cut|xlr|jack|usb',(.2,2.5),db=64,at=3,era=1),
'cards':v('Cards shuffled and dealt','',r'\bcards?\b.*(shuffl|deal|flip|play|deck|drop)|(shuffl|deal)\w*.*\bcards?\b|deck of cards','credit|sd|sound card|memory|birthday|greeting|swipe|cardboard|bike|sim|key',(.3,3),want=2,db=56,at=1,era=1),
'case-latch':v('A suitcase or ammunition tin snapped open','',r'suitcase|briefcase|tool ?box|ammo|(case|box|tin|can)\b.*(latch|clasp|open|clos|lid|snap)|(latch|clasp|lid)\w*.*(case|box|tin|metal)','wheel|roll|beer|soda|zip|music|cardboard|cd|dvd|glasses|plastic|gift|juke|pizza|mail|pandora|coke|spray|drink',(.12,1.8),db=66,at=2,era=1),
'card-box':v('A cardboard carton handled','',r'cardboard|\bcarton','synth|tear tape|glitch|drum',(.2,2),want=2,db=56,at=2,era=1),
# ---- found missing while reading the shelf
'wood-light':v('A small wooden thing put down','','',secs=(.06,1),db=62,at=2),
'wood-heavy':v('Heavy timber knocked','','',secs=(.1,1.6),pitch=-3,db=80),
'door-open':v('A boarded door swung open on iron hinges','','',secs=(.5,4),pitch=-2,db=70,at=4),
'door-shut':v('A boarded door shut','','',secs=(.15,2.5),pitch=-2,db=78,at=4),
'cupboard-shut':v('A cupboard door shut','','',secs=(.1,1.6),pitch=-1,db=70),
'iron-squeak':v('A lantern or hook squeaking as it swings','','',secs=(.2,2.5),want=2,db=56,at=2),
}
# Ingredients chosen by reading every candidate's name. A number is an FSD50K clip; words match a file in the second library. An empty string means nothing honest was found: it ships short and says so.
PICK=dict(l.split(' = ') if ' = ' in l else (l.split(' =')[0],'') for l in """
timber-drag = 188204 104006 104008 120178 120180
stone-drag = 390858 */stones_* */sfx100v2_stones_*
stone-knock = 369981 389692 */impactMining_* */bfh1_rock_hit* */item_stone_*
iron-drag = 328525 319527 319528 319531 319532 340521 340522 340605 340606 81193 121677 337409 337399 337383 *Big?Knife?-?Scrape*
pot-set = *Ceramic?Bowl* 377500 209014 214187 214188 214189 214190 214191 214192 214193 240785 389432 390342 390340 389685 */impactPlate_light* */impactPlate_medium* *bowlhit*
pot-break = 179250 179251 179249 194682 194683 194684 194685 50048
glass-set = 235496 206153 235602 434464 */impactGlass_light* */impactGlass_medium* */100-CC0-SFX/glass_* */sfx100v2_glass_*
copper-knock = 221791 257938 201998 202010 202009 208912 208919 208932 208933 80110 80111 80113 80114 209002 */metalPot* *Metal?Lid*
tin-knock = */impactTin_medium* 194647 194648 194650 204047 392070 *Small?Can?-?Tap*
drum-boom = 340496 340533 184580 104370 104364
big-iron = 400832 386215 414848 379007 319529 273975 */impactMetal_heavy* */metal_slam* */bfh1_metal_hit*
soft-thud = 209012 386007 */impactSoft_medium* *Slap?the?Melon* *Tap?the?Melon* *Knock?the?Melon*
sack-drop = 389999 346692 346693 346694 346695 187136 400188 */impactSoft_heavy* *Beefy?Thud*
basket =
straw = 319206 31153 370931 */footstep_grass_* *Scratchy?Fabric* 137257
leaves = 421791 411070 362253 178615 106115 381192 390849 386667 253612 129427 129429 168423 347557 368453
grass = 155920 362249 335176 85603 370931 9907 48248 274679 321671
reeds = 411846 323629
branch-snap = 354102 164472 257105 319230 319231 257094 257100 354103 354099 415284 415289 212829 322415 144945 144890
tree-creak = 95264 91444 17144
tree-wind = 336652 371719 380941 68749 361120 381154 5997 238040 17510 250653 79253
earth-dig =
earth-fall = 169547 */bfh1_rock_falling_* */bfh1_rock_breaking_*
water-stir = 388014 398720 62335 20433 20434 20436 20437 20438 389240 119923
water-lap = 350755 424785 31006 */sfx100v2_loop_water_* */loop_water_*
pot-bubble = 415892 415893 379829 426355 364903 329115 19841 212612 388698 415928 248295
chest-lid = 369988 117643 *wooded_box_open* */wood_close_* */wood_slam_*
cupboard = 70337 70338 70339 70340 70341 70344 70350 70352 70357 70364 70377 70379 24242 24243 24244 24245 24246 24247 24248 24249
cupboard-shut = 117643 51135 402143 382665 382666 161600 96471 */doorClose_* */wood_close_*
latch = 197306 125343 256842 399449 */metalLatch* */metalClick* */lock_open_* */sfx100v2_lock_open* */80-CC0-RPG-SFX/lock_*
gate-field = 399677 54269 219587 399453 49177 17872 394673
seat-creak = 159645 42112 42113 57504 57505 57507 151892 266319 78505 371023 120174
board-creak = 248258 36920 340212 328156 351122 265754 340224 164494
rope-creak = 68160 179898 179899 179900 179903 179904 179905 179906 179907
winch = 328740 170320 68160 386172
pump =
loom = 104001 349268 385834 */bfh1_wood_hit*
wheel-wood = 214879 389687
page = 211246 *Page?Turn* */bookFlip* */page-turn* */book-flip*
book-shut = */bookClose* */bookPlace* */book-place* *Hardcover?Tap*
cloth-flap = 389170 280205 244976 244977 244978 244979 371717 367328 78966
leather = 127555 145031 145032 145034 327921 */beltHandle* */handleSmallLeather* */clothBelt*
sweep =
cut = 237359 77920 393788 369232 369233 211699 211700 211701 211702 433712 419505 87984 360649 79056 */chop*
blade-draw = 245204 429148 387197 */drawKnife* *Unsheath* */80-CC0-RPG-SFX/blade_*
blade-clash = 326782 326795 326800 326802 326838 326841 326848 326850 326851 427257
shield = 190025 349196 */impactPlank_medium* */bfh1_wood_hit*
rat = 134791 288941 134791 238147 415230 143250 154477
rifle-bolt =
engine = 319691 250009 256808 194973 149193 340720
jerrycan = 258236 258237 165197 199443 199444 199450 386426
phone-bell = 69652 344178 332073 432689 275053 25480 30085 34381 267199
wire = 189223 189224 124430 124431 */100-CC0-SFX/spring_* */metal_spring_*
cards = 327852 19245 217501 217502 344646 412550 220851 327515 202544 134999 423767 68655 45819 120064
case-latch = 424371 43436 43437 43438 386402 386403 386404 */metal_open_*
card-box = 215472 215473 215476 213876 364734
wood-light = 319610 435557 406270 406271 406276 406277 */impactWood_light* */card-place*
wood-heavy = 190020 104001 386226 349268 */impactWood_heavy* */bfh1_wood_falling*
door-open = 104094 104095 104096 104097 104103 369246 389698 318892 35617 125956 */creak?.ogg */doorOpen_*
door-shut = 352439 330395 161600 416883 347761 213395 406594 406595 */doorClose_*
iron-squeak = 218711 399453 31231 *Metal?Hinge* 256842 398919 395041
""".strip().split('\n'))
PICK['wood-light']=PICK['wood-light'].replace(' */card-place*','')
KINDS.update({'glass-break':v('A lamp glass or bottle breaking','','',secs=(.3,2.5),db=84,at=3),'ice-crack':v('Thin ice cracking','','',secs=(.2,2),want=2,db=70,at=3),'bell-far':v('A church bell heard across country','','',secs=(3,9),want=2,db=96,at=60,pitch=-2),'stack':v('Logs tumbling off a stack','','',secs=(.4,3.5),want=2,pitch=-2,db=82,at=4)})
PICK.update({'glass-break':'390700 390701 390702 336425 346173 344266 344267 344269 344272','ice-crack':'329744 177214 262632 262634 262635 342546 426204 426205','bell-far':'76405 160689 171427 198843 41337 259278 252789 55044 383192 412918 341866 426216 153580','stack':'258042 89391 84693 */wood_falling_* */bfh1_wood_falling* 349268'})
for n in KINDS: KINDS[n]['pick']=PICK[n].split()
KINDS['reeds']['want']=2; KINDS['wheel-wood']['want']=2
# No honest single recording exists, so real parts are laid together: (ingredients, what moment to look for, shortest, longest, starts at, dB, semitones). Take n uses the nth of each.
MIX={'earth-dig':[('*/mud_*','a thud into wet earth',.12,.8,0,0,-4),('340522 340605 81193','metal scraping',.15,.5,.02,-15,-4),('*/bfh1_rock_falling_* 169547','small stones falling',.2,1.2,.22,-13,-2)],
'sweep':[('*Scratchy?Fabric* *Course?Fabric*','a rough brush stroke',.25,.8,0,0,-2),('319206 31153 370931','dry grass crunching',.2,.7,.04,-7,2)],
'pump':[('236869 236874 218711','a metal squeak',.25,1.2,0,-6,-6),('*/impactWood_heavy*','a heavy wooden knock',.1,.8,.45,-6,-4),('388014 20436 20433','water sloshing out',.3,1.6,.6,0,-2)],
'rifle-bolt':[('*/lock_open_* */metalLatch* */sfx100v2_lock_open* */lock_*','a metal latch',.08,.6,0,0,-1),('*/impactMetal_light* */metalClick*','a metal click',.05,.4,.24,-5,-2)],
'basket':[('13840 185830 239162','wood creaking',.15,.9,0,0,2),('*Rattling?Cheap?Wood* */impactWood_light*','a light wooden rattle',.08,.6,.03,-8,3)]}
KINDS['engine'].update(loop=1,want=1); PICK['engine']='149193 194973'; KINDS['engine']['pick']=PICK['engine'].split()      # idling never ends
for n in MIX: KINDS[n].update(mix=MIX[n],want=2,never='',secs=(.15,3))
