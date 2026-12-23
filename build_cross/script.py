"""Everything anybody says. (who, how, text). how: q quiet, t talk, c calling across the hill, s shouting."""
K,T,B,A,D,Y,P,H='Kowalski','Tully','Brooks','Ames','Vance','Doyle','Petrov','Haney'
VO={K:(17,.90),T:(18,.98),B:(16,.90),A:(15,.95),D:(14,.93),Y:(11,.92),P:(12,.88),H:(13,.95)}   # Kokoro voice, pace
BARK={ # said by whoever is standing
'north':("s","On the road! By the barn!","North road! Here they come!"),'west':("s","West side! In the trees!","They're in the west woods!"),'east':("s","East! They're coming up the draw!","They're in the draw! East side!"),'south':("s","Behind us! Behind us!","South side! They got round us!"),
'far':("c","Movement. Down on the road.","I see them. Far side of the barn."),'mg':("s","Machine gun! Get that gun!","They've got a gun set up!"),'sniper':("s","Sniper! Heads down!"),'nade':("s","Grenade! Get out of there!","Grenade!"),'load':("s","Loading!","Changing over! Cover me!"),'low':("c","I'm getting low here!","Last few clips!"),
'move':("s","Moving!","I'm moving! Cover me!"),'hit':("s","I'm hit! I'm hit!","Ah! They got me!"),'medic':("s","Medic! Medic!","Doc! Get over here!"),'gone':("c","He's gone. He's gone.","Leave him. He's dead."),'okay':("t","I'm all right. I'm all right.","I can still shoot."),
'got':("c","Got one.","He's down."),'nice':("c","Good shot!","That's it! That's the way!"),'close':("s","They're right on top of us!","They're in the wire! They're coming in!"),'back':("s","They're pulling back!","They're running! Hold your fire!"),'shell':("s","Incoming! Get down!","Shells! Get in your holes!"),'armor':("s","Armor! On the road!","Armored car! North road!"),
'junction':("s","They're at the crossroads! Push them off it!","Don't let them have that road!"),'pinned':("s","I can't move! They've got me pinned!","I can't get my head up!"),'cold':("q","I can't feel my feet.","God, it's cold."),'breath':("q","Okay. Okay. Okay.","Breathe. Just breathe.")}
DAY1={ # scenes, in order
'pre':[(T,'q',"You're Haney, right? The new fella."),(T,'q',"Tully. That lump on your left is Brooks. Don't wake him. He's got the big gun and a bad temper."),(B,'q',"I'm awake. It's eleven below. Nobody's asleep."),(T,'q',"Welcome to the quiet sector. Nothing ever happens here. That's a direct quote from the army."),(K,'q',"Tully. Keep it down."),(T,'q',"That's Sergeant Kowalski. He's all right. He just hates noise, and jokes, and me."),
 (K,'t',"Haney. Look down the hill. That's the crossroads. Four roads. Everything they've got has to come through it. So we don't let it."),(K,'t',"Barn's north. The draw is east, on your right. Woods on the west side, and more woods behind us. Learn it now, while it's quiet."),(A,'q',"Sarge? There's lights. Over the ridge."),(B,'q',"That's not lightning."),(K,'s',"Down! Everybody down! Get down!")],
'shells':[(K,'s',"It's the trees! They're hitting the trees! Stay low!"),(A,'s',"Make it stop! Make it stop!"),(T,'s',"Stay with me, Haney! Stay down!"),(B,'s',"Stay in your hole!"),(T,'s',"This is the quiet sector! You hear me? This is quiet!")],
'soundoff':[(K,'c',"Sound off! Tully!"),(T,'c',"Still ugly!"),(K,'c',"Brooks!"),(B,'c',"Here."),(K,'c',"Doc!"),(D,'c',"Here. Anybody hurt?"),(K,'c',"Ames! Ames!"),(A,'t',"I'm here. I'm here, Sarge."),(K,'t',"All right. Eyes front. That was them ringing the doorbell.")],
'fog':[(T,'q',"Can't see a thing. You see anything?"),(B,'q',"Quiet. Listen."),(B,'q',"Boots."),(K,'q',"Hold your fire. Nobody shoots until I say."),(K,'q',"Wait."),(K,'q',"Wait."),(K,'s',"Now! Let them have it!")],
'early':[(K,'s',"Who fired? I said wait!")],
'probe_end':[(K,'c',"Cease fire! Cease fire!"),(T,'t',"That's it? That's all they've got?"),(K,'t',"They weren't attacking. They were asking where we are. And we just told them.")],
'lull':[(A,'t',"Is it always like that?"),(T,'t',"No. Sometimes it's bad."),(D,'t',"Haney, show me your hands. Keep those fingers moving. I'm not cutting anything off before Christmas."),(B,'t',"You married, Haney?"),(B,'t',"I am. She's having a baby in March. I keep doing the sums."),(B,'t',"If it's a girl, it's Ruth. If it's a boy, it's anything but mine."),(K,'c',"Haney! Run that ammunition over to Brooks. Keep low.")],
'ammo_done':[(B,'t',"Thanks. Now get back before they wake up.")],
'main':[(Y,'c',"Sergeant! The road's full of them!"),(K,'s',"This is it! Watch your ammunition! Pick your targets!")],
'flank':[(A,'s',"East side! They're in the draw!"),(K,'s',"Haney! Get over to the east side! Go!")],
'west2':[(P,'s',"West woods! They're coming through the woods!")],
'car':[(T,'s',"What is that? What is that noise?"),(K,'s',"Armor! Armor on the road! Haney, grenades! Let it get close!")],
'carburn':[(T,'s',"It's burning! Look at it! It's burning!"),(B,'s',"Beautiful! Do it again!")],
'lostroad':[(K,'s',"They've got the crossroads! Get them off it!")],'retook':[(K,'c',"That's our road again! Keep it that way!")],
'break':[(T,'c',"They're going! Look at them go!"),(K,'c',"Cease fire. Save it. They'll be back.")],
'dusk':[(K,'t',"Get the holes deeper. It'll be colder tonight, and they'll be closer."),(D,'t',"I need bandages. I need about everything.")],
'jobs':[(K,'t',"Somebody has to go and look for ammunition. Somebody has to watch the road. And somebody has to sleep. You pick, Haney. I'm sick of picking.")],
'watch':[(K,'q',"You've got the watch. If anything comes up that hill, you challenge it. The word is maple. The answer is syrup."),(K,'q',"Ours will know it. Theirs won't. Be sure, Haney. Be sure before you shoot.")],
'dawn':[(K,'t',"That's one day. Nobody thought we'd manage one."),(T,'t',"Merry Christmas, everybody. Only eight more days of this."),(B,'t',"It's getting light.")]}
LOST={T:[(B,'t',"We lost Tully."),(B,'q',"It's quiet without him. I hate it.")],B:[(T,'t',"We lost Brooks."),(T,'q',"Somebody has to write to his wife. I'll do it. I'll do it.")],A:[(D,'t',"We lost Ames."),(D,'q',"He was nineteen. He told everybody he was twenty.")],D:[(T,'t',"We lost the doc."),(T,'q',"So who fixes the doc?")],K:[(T,'t',"The sergeant's dead."),(T,'q',"So who's in charge now? Don't all look at me.")]}
TAKE=[(T,'s',"Haney's down! Somebody take his spot!")]
YOU={'halt':[(H,'c',"Halt! Maple!"),(T,'c',"Halt! Maple!"),(B,'c',"Halt! Maple!"),(A,'c',"Halt! Maple!"),(D,'c',"Halt! Maple!"),(K,'c',"Halt! Maple!")],'syrup':[(Y,'c',"Syrup! Syrup! It's Doyle! Don't shoot!"),(P,'c',"Syrup! For God's sake, syrup!"),(A,'c',"Syrup! It's me! It's Ames!")],'late':[(Y,'c',"Wait! Wait! I forgot the word! I'm from Ohio!")]}
SIT={ # sit with a man at night. One each
T:[(T,'q',"My mother thinks I'm a cook. I told her I was a cook."),(T,'q',"She writes me recipes. Every letter. Pot roast. I've got eleven recipes for pot roast in this coat."),(T,'q',"If I don't get back, you have to learn to cook, Haney. Somebody's got to use them.")],
B:[(B,'q',"You know what I did before this? I tuned pianos."),(B,'q',"You can't tune one of these. It only knows the one note."),(B,'q',"I listen to it, though. When it's about to jam, it goes a little flat. Don't tell the others that.")],
A:[(A,'q',"I didn't fire. This morning. When he said now, I just held it."),(A,'q',"Nobody saw. I think nobody saw."),(A,'q',"I'll do it tomorrow. I will. I'll do it tomorrow.")],
D:[(D,'q',"I was going to be a dentist. My father's a dentist."),(D,'q',"People are scared of dentists. Nobody out here is scared of me. They call for me like I'm their mother."),(D,'q',"I don't always get there. You should know that. I run, but I don't always get there.")],
K:[(K,'q',"I had this same hill in the last war. Not this one. One just like it."),(K,'q',"We held it eleven days. Then somebody moved the war, and nobody ever needed that hill again."),(K,'q',"Don't ask me what it's for, Haney. Ask me who's still on it.")]}
