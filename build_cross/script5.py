"""24 Dec, after he played it: the dugout stores, a loader who is really there, and the man from Ohio."""
from script import *
W='Weaver'
NEW={
'zk_come':[(K,'s',"Armor! Haney, get to the dugout! The bazooka's in the dugout!")],
'zk_where':[(T,'s',"The dugout, Haney! Get the bazooka! Rifles won't scratch that thing!")],
'zk_miss':[(T,'s',"You missed! Load it again!")],
'zk_none':[(K,'s',"That's the last rocket! Use grenades when it gets close!")],
'zk_go_Tully':[(T,'s',"I'm coming, Haney! I'll load for you!")],'zk_go_Kowalski':[(K,'s',"Stay there! I'm coming to load you!")],'zk_go_Ames':[(A,'s',"I'll load! I'm coming! I'm coming!")],'zk_go_Vance':[(D,'s',"I'll load it! Hold on!")],'zk_go_Doyle':[(Y,'s',"I'm on my way! I'll load you!")],'zk_go_Petrov':[(P,'s',"I will load! Wait for me!")],'zk_go_Weaver':[(W,'s',"I can load it! I'm coming!")],
'zk_up_Tully':[(T,'s',"You're up! Fire!")],'zk_up_Kowalski':[(K,'s',"You're loaded! Fire!")],'zk_up_Ames':[(A,'s',"It's in! It's in! Shoot!")],'zk_up_Vance':[(D,'s',"Loaded! Go!")],'zk_up_Doyle':[(Y,'s',"You're up! Hit it!")],'zk_up_Petrov':[(P,'s',"Is loaded! Shoot!")],'zk_up_Weaver':[(W,'s',"You're up! You're up!")],
'am_first':[(K,'t',"Listen to me. What's in that dugout is all there is. No trucks, no planes, nobody is bringing us any more. When you run low, go there and fill up. And aim.")],
'am_low':[(K,'c',"Haney, you're nearly out! Get to the dugout and fill up!")],
'am_out':[(T,'s',"You're out? Use the pistol! There's clips in the dugout!")],
'am_store':[(K,'c',"That's nearly the last of the dugout! Every round counts now!")],
'am_band':[(T,'c',"Haney! There's clips lying in that empty hole! Bring them in!")],
'am_give':[(T,'t',"You're a good man, Haney. I take back half of it.")],
'push_need':[(K,'s',"Haney! We can't hold this without you! Get up and shoot!")],
'push_lost':[(K,'s',"They're in the holes! Fall back on the dugout! Fall back!")],
'push_back':[(K,'c',"That's it! That's ours again!")],
'ping_rush':[(T,'s',"They heard you go empty! Here they come!")],
# ---------- the man from Ohio ----------
'oh_hear':[(T,'q',"Hold on. You hear that? One man. He's not even trying to be quiet.")],
'oh_word':[(W,'c',"Don't shoot! Please don't shoot! I don't know the word!")],
'oh_where':[(K,'c',"Stand still! Where are you from?")],
'oh_ohio':[(W,'c',"Ohio! I'm from Dayton, Ohio!")],
'oh_cap':[(K,'c',"What's the capital of Ohio?")],
'oh_col':[(W,'c',"Columbus! It's Columbus! Please. I can't feel my feet.")],
'oh_in':[(T,'t',"No German knows that. I didn't know that."),(K,'c',"Come in slow. Hands where Haney can see them.")],
'oh_sit':[(W,'q',"Thank you. Oh, God. Thank you."),(K,'t',"What outfit?"),(W,'q',"Twenty-eighth. Weaver. Eddie Weaver."),(K,'t',"Where's the rest of you?"),(W,'q',"I'm the rest."),
 (W,'q',"There were two hundred of us on Saturday. They told us to hold a town, so we held it."),(W,'q',"Then it went quiet on the left. And that was B Company."),(T,'q',"What's out there?"),(W,'q',"Tanks. Parked nose to tail in the trees, all the way back. I walked right past them. They were singing."),
 (K,'q',"You got a rifle?"),(W,'q',"I've got a rifle. I haven't got anything to put in it."),(K,'t',"Haney. Give him a clip.")],
'oh_clip':[(W,'q',"Thanks. I'll try and make them last.")],
'oh_join':[(K,'t',"There's a hole by the log with nobody in it. That's yours now. You're with us."),(W,'t',"Yes, Sergeant."),(T,'q',"Hey, Ohio. Welcome to the quiet sector.")],
'd2_weaver':[(W,'c',"Sergeant? They sound just like that when they're about to come."),(K,'c',"You heard the man. Heads down.")],
'sit_Weaver':[(W,'q',"You ever been to Ohio?"),(H,'q',"Drove through it once."),(W,'q',"That's what everybody says."),(W,'q',"My mother has a bakery. Right about now she's got two hundred loaves in, and she's mad at somebody."),(H,'q',"You'll be back there."),(W,'q',"I ran, Haney. When they came. I want you to know that about me. I just ran."),(H,'q',"You ran to us."),(W,'q',"Yeah. I guess I did.")],
'lost_Weaver':[(T,'q',"His name's not on any list. Nobody even knows he was here."),(K,'q',"We know. Write it down. Weaver. Dayton, Ohio.")],
}
NEW['more_two']=[('Kowalski','t',"Two more came in before light. Hollis and Reyes. Twenty-eighth Division, what's left of it. Find them a hole.")]
NEW['more_one']=[('Tully','t',"New fella came up the road before light. Says his whole company's gone. He can shoot, though.")]
MORE={'Hollis':'1080','Reyes':'1048'}
# what he shouts in a fight, once he is one of them
WB={'north':"They're on the road! The road!",'west':"They're in the west woods!",'east':"In the draw! They're in the draw!",'south':"Behind us! They're behind us!",'far':"I see them. Down by the barn.",'mg':"Machine gun!",'sniper':"Sniper! Get down!",'nade':"Grenade! Grenade!",'load':"Loading!",'low':"I'm nearly out!",'move':"I'm moving!",'hit':"I'm hit! Oh, God, I'm hit!",'medic':"Medic! Somebody!",'gone':"He's dead. He's dead.",'okay':"I'm all right. I'm all right.",'got':"I got one.",'nice':"Good shot!",'close':"They're here! They're right here!",'back':"They're running! Look at them!",'shell':"Get down! Shells!",'armor':"Tank! There's a tank!",'junction':"They've got the crossroads!",'pinned':"I can't get my head up!",'cold':"I can't feel my feet.",'breath':"Okay. Okay. I'm okay."}
