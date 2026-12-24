"""What they shout in a fight, about this ground. Two parts: which way to look, then what is there. Said by whoever is nearest and alive."""
from script import *
CALL={
 'at_front':('s',["Straight ahead!","Right in front of us!"]),'at_left':('s',["On your left!","Look left!"]),'at_right':('s',["On your right!","Look right!"]),'at_behind':('s',["Behind you! Turn around!","They're behind us!"]),
 'spot_north':('s',["They're coming down the north road, past the barn. A whole squad.","North road! They're in the ditch on both sides, coming this way."]),
 'spot_barn':('s',["There's movement round the barn. They're using the walls.","They're coming out from behind the barn, keeping low."]),
 'spot_east':('s',["They're in the draw, over on the east side. I can only see their helmets.","East side! They're crawling up the draw!"]),
 'spot_road':('s',["They're coming along the east road, heading for the crossroads.","East road! They're running for the crossroads!"]),
 'spot_west':('s',["They're crossing the west field, running from tree to tree.","West side, out in the open field! Get them before they reach the trees!"]),
 'spot_wood':('s',["They're in the woods to the north west. Watch between the trunks.","Something's moving in the woods, off to the left of the barn."]),
 'spot_south':('s',["They've got round the back! They're coming up the south side of the hill!","South side! They're coming up the back of the hill!"]),
 'near_north':('s',["They've reached the wall at the bottom of the hill!"]),'near_barn':('s',["They've left the barn. They're at the foot of the hill!"]),'near_east':('s',["They're out of the draw, and they're close! East side!"]),'near_road':('s',["They're on the crossroads! They're behind the wall by the cross!"]),
 'near_west':('s',["They're across the field! West side, they're nearly on us!"]),'near_wood':('s',["They're out of the woods and coming up the slope!"]),'near_south':('s',["They're almost at the back holes! Somebody get on the south side!"]),
 'charge':('s',["Here they come! They're rushing us!","They're up! They're all getting up! Shoot!"]),
 'regroup':('c',["They're falling back to get their breath. They're not finished. Reload.","They've gone to ground. They'll try that again in a minute."]),
 'flee':('c',["They've had enough. That lot are going home.","They're running! Let them go. Save your rounds."]),
 'pinned_':('s',["You've got them stuck down there! Keep them there!","They can't move! Keep their heads down!"]),
 'more':('c',["There's more of them behind that lot.","That was only the first of them. Here come the rest."])}
CALLERS=(K,T,B)
AMMO={
 'first':[(K,'t',"Listen to me. What's in your pockets is all there is. No trucks, no planes, nobody is bringing us any more. So you aim, and you fire once.")],
 'half':[(K,'c',"Haney! You're halfway through your ammunition! Slow down!")],
 'low':[(K,'c',"Haney, you're nearly out! Make every one of them count!")],
 'out':[(T,'s',"You're out? Use the pistol! There's rifles lying all over that hill!")],
 'mine_T':[(T,'c',"I've got two clips left, and then I'm throwing snowballs.")],'mine_B':[(B,'c',"I'm on my last magazine. When this is gone, it's gone.")],'mine_K':[(K,'c',"I'm down to my last clip.")],'mine_A':[(A,'c',"I've only got one clip. Has anybody got any?")],'mine_Y':[(Y,'c',"I'm running dry over here!")],'mine_P':[(P,'c',"I have eight bullets. Eight.")],
 'dusk':[(K,'t',"Count what you've got."),(T,'t',"Eleven rounds."),(B,'t',"Half a magazine."),(A,'t',"Six. I've got six."),(K,'t',"Then somebody goes down there tonight, or we fight tomorrow with shovels.")]}
ZOOK={
 'come':[(K,'s',"Armor! Haney, get the bazooka! It's on the edge of your hole!")],'where':[(T,'s',"The bazooka, Haney! Pick it up! Rifles won't scratch that thing!")],
 'wait':[(K,'s',"Let it come. Not yet. Aim for the side, or the wheels.")],'hit':[(T,'s',"You hit it! It's still moving! Give it another one!")],'miss':[(T,'s',"You missed! I'm loading you! Hold still!")],'up':[(T,'s',"You're loaded! Fire!")],
 'none':[(K,'s',"That's the last rocket! Use grenades when it gets close!")]}
RUN_={
 'brief':[(K,'t',"There's a dead truck past the crossroads. It was carrying ammunition when they hit it."),(K,'t',"Go wall to wall. Stop at every one and listen. If they put a flare up, get down and don't move. They shoot at what moves."),(K,'t',"When you come back up, somebody will challenge you. The answer is syrup. Say it loud.")],
 'go':[(T,'q',"Bring me back a sandwich.")],'flare':[(K,'c',"Flare! Get down!")],
 'back':[(T,'c',"Halt! Maple!")],'again':[(T,'s',"I said maple! Last chance!")],'ok':[(T,'q',"Jesus, Haney. I nearly shot you. Get in here.")],
 'syrup':[(H,'c',"Syrup! Syrup! It's Haney! Don't shoot!")],'box':[(H,'q',"That's one.")],
 'count':[(K,'t',"How much?"),(K,'t',"That's a clip and a half for every man on this hill. That's tomorrow morning. Well done.")],
 'little':[(K,'t',"One box. All right. One box is better than none.")],'nothing':[(K,'t',"Nothing? Then we'll make do with nothing.")],
 'sent_T':[(T,'q',"Me? Fine. If I'm not back in ten minutes, wait longer.")],'sent_B':[(B,'q',"I'll go. I can carry more than any of you.")],'sent_A':[(A,'q',"I'll do it. I want to do it.")],'sent_K':[(K,'q',"I'll go myself. Watch over me.")],'sent_D':[(D,'q',"There may be bandages down there. I'll go.")],
 'cover':[(K,'q',"Watch over him. If they get near him, shoot them first."),],'cover2':[(T,'q',"Keep an eye on him. If anybody gets close to him, shoot.")]}
