"""Background sounds for the gatehouse and village. One line a kind. This is what a person approves: the kinds and the way they are made, not each sound.
want: how many to ship. labels: what the set's makers tagged it. must/never: the owner's own title. pitch: semitones (bigger, heavier things lower). hear: what judge two should call it. at: metres away when it is tried out."""
def k(says,want,labels,must,secs,hear,pitch=0,at=12,db=75,never='',loop=0): return dict(says=says,want=want,labels=labels,must=must,secs=secs,hear=hear,pitch=pitch,at=at,db=db,never=never,loop=loop)
KINDS={
'fire':k('A hearth or brazier burning',2,'Fire|Crackle',r'fire|camp|burn|hearth|stove|crackl',(12,30),'Fire Crackle',0,3,55,'firework|gas|match|lighter|vinyl|engine',1),
'axe':k('Someone splitting logs',3,'Chop|Wood|Crack',r'chop|axe|split|log\b',(.3,4),'Chop Wood Crack Hammer Thunk',-2,15,88,'vegetable|onion|carrot|food|kitchen|knife|chain'),
'anvil':k('The smith at work',3,'Hammer|Tools',r'anvil|blacksmith|forge|hammer',(.4,5),'Hammer Clang Ding Tools',-1,25,92,'nail|roof|glass|bottle|drill|pneumatic|jack|air|electric|piano'),
'hooves':k('A horse walking through',3,'Walk_and_footsteps|Animal|Vehicle|Domestic_animals_and_pets|Livestock_and_farm_animals_and_working_animals',r'horse|hoof|hooves|pony|clip.?clop',(2,8),'Clip-clop Horse',0,8,72,'snort|neigh|whinn|coconut|race|carousel|gallop|fast|running|spinning|wild'),
'horse':k('A horse breathing and blowing',2,'Animal|Domestic|Livestock|Breath',r'horse|pony|neigh|snort|whinn',(.6,5),'Horse Neigh Snort Animal',0,8,78,'hoof|walk|gallop|carousel'),
'cart':k('A wooden cart over ruts',2,'Vehicle|Wood|Rattle|Squeak|Mechanisms',r'cart|wagon|wheelbarrow|carriage',(1.5,9),'Rattle Squeak Vehicle Creak Clip-clop Wood',-3,10,74,'shopping|super|go.?cart|train|trolley|golf|cartoon|luggage'),
'crow':k('Crows over the wall',2,'Crow|Bird',r'crow|raven|rook|jackdaw|caw',(.5,7),'Crow Caw Bird',-1,30,86,'crowd|parrot'),
'hens':k('Hens in a yard',3,'Chicken_and_rooster|Fowl|Bird',r'chicken|hen\b|hens|poultry',(1,8),'Chicken Cluck Fowl',0,8,70,'rooster|cock|toy|rubber'),
'cock':k('A cock at first light',1,'Chicken_and_rooster|Fowl',r'rooster|cock',(1,5),'Crowing Chicken Rooster Fowl',-1,40,92,'toy|cockpit|cocktail'),
'sheep':k('Sheep or goats penned',2,'Livestock|Animal|Domestic',r'sheep|goat|lamb',(.5,6),'Sheep Goat Bleat',0,12,80,'human|imit'),
'dog':k('A dog a few houses off',2,'Bark|Dog',r'dog|bark',(.4,6),'Dog Bark',-1,45,95,'toy|human|pant|growl|squeak|tree|shih|terrier|chihuahua|puppy|small|alarm|loop|interior'),
'rain':k('Rain on the yard',2,'Rain|Raindrop',r'rain',(12,30),'Rain Raindrop',0,2,58,'car\\b|umbrella|train|thunder|windscreen|tent',1),
'drip':k('Water dripping from eaves',2,'Drip|Water|Raindrop',r'drip|drop',(.8,10),'Drip Water',0,4,55,'coin|tap |faucet|sink|bath|synth|shower'),
'bucket':k('A pail filled or emptied',2,'Water|Pour|Fill_(with_liquid)|Splash_and_splatter',r'bucket|pail|pour|well\b',(.8,6),'Pour Water Liquid Splash Fill Slosh',-1,8,70,'glass|coffee|tea|beer|wine|cereal|bottle|cup|toilet|coke|plastic|tissue|bath|kettle|sink'),
'mud':k('Boots through wet ground',3,'Walk_and_footsteps',r'mud|wet|swamp|squelch|slush|puddle|bog',(1.5,8),'Walk Squish Splash Slosh Footstep',0,5,62,'kitchen|tile|squeak|shoe on'),
'snow':k('Boots on snow',2,'Walk_and_footsteps|Crushing|Crack',r'snow',(1.5,8),'Walk Footstep Crunch Crush',-1,5,62,'ball|shovel|mobile|board|ski'),
'stack':k('Firewood dropped and stacked',2,'Wood|Thump_and_thud|Crushing',r'(wood|log|timber|plank|lumber).*(drop|stack|throw|pile|fall|toss)|(drop|stack|throw|pile|fall|toss).*(wood|log|timber|plank|lumber)',(.4,5),'Wood Thump Thunk Chop Clatter',-3,10,80,'floor|door|coin|glass|synth'),
'shutter':k('A house door or shutter',2,'Door|Slam|Squeak',r'shutter|(old|wood|barn|shed|cellar|cabin|hut).*door|door.*(old|wood|barn|shed|cellar|cabin|hut)',(.4,4),'Door Creak Slam Squeak Wood',-2,14,80,'car|garage|camera|metal|fridge|elevator|glass|roller|cabinet|entrance|office'),
}
