from script import *
S_='Sawyer'; VO[S_]=(19,.95)
DAY2={
'd2_open':[(T,'q',"I can't see the crossroads. I can't see the barn. I can't see my own feet."),(K,'q',"Good. Then they can't see us."),(T,'q',"That's not how they do it, Sarge. They don't need to see us. We're the ones who have to be here."),(B,'q',"Snow's quiet. You'll hear them breathe before you see them."),(K,'t',"Nobody shoots at a noise. Doyle was a noise last night. Wait until it's got a face.")],
'd2_ames':[(A,'q',"Haney. I fired one. Just now, in the night. I don't know if I hit anything."),(A,'q',"I thought I'd feel different.")],
'd2_close':[(B,'q',"Stop. Listen. That's cloth."),(K,'s',"They're inside the trees! They're right here! Fire!")],
'd2_mid':[(K,'c',"Hold up! Hold up! Let the snow settle!"),(D,'c',"Who's hurt? Shout if you're hurt!"),(T,'c',"I'm hungry. Does that count?")],
'd2_boy':[(T,'t',"You hear that? By the wall."),(D,'t',"He's calling for his mother. It's the same word."),(B,'t',"He's been at it an hour."),(D,'t',"I can get to him. It's sixty yards. Let me get to him, Sarge."),(K,'t',"Ask Haney. I've had enough of that today.")],
'd2_go':[(D,'t',"All right. If anybody shoots, tell them I'm a dentist."),],
'd2_got':[(D,'c',"I've got him! He's alive! Hold your fire, I'm coming in!")],
'd2_in':[(D,'q',"He's sixteen. Maybe. He won't let go of my sleeve."),(T,'q',"What's his name?"),(D,'q',"Emil. He says it's his birthday."),(T,'q',"Well, don't look at me. I didn't get him anything.")],
'd2_stay':[(D,'q',"He's stopped."),(B,'q',"Yeah."),(D,'q',"I could have got there. It was sixty yards.")],
'd2_sniper':[(K,'s',"Sniper! Somebody's in that barn! Heads down!"),(B,'c',"He's good. He'll wait all day. Watch for the glass.")],
'd2_snipedone':[(B,'c',"That's him. That's him down."),(T,'c',"I'm never putting my head up again. I'm just going to live like this.")],
'd2_flag':[(T,'t',"Sarge. Somebody's shouting. They've got a white flag."),(K,'t',"They want to surrender?"),(T,'t',"No. They want us to."),(K,'t',"Huh."),(K,'s',"Tell them we'd love to, but we don't have room for them all!"),(T,'t',"They're going away. I don't think they got it."),(K,'t',"They got it. Get your heads down. Here comes the answer.")],
'd2_main':[(Y,'s',"All round us! They're all round us!"),(K,'s',"Pick a side and hold it! Nobody goes anywhere!")],
'd2_end':[(K,'c',"That's it. That's all of them. Cease fire."),(T,'t',"How are we still here?"),(B,'t',"Don't ask it out loud.")],
'd2_dusk':[(K,'t',"Count what you've got. Then count it again, in case it's more."),(B,'t',"One belt of nothing, and a full magazine."),(T,'t',"I've got four clips and eleven recipes.")],
'd2_night':[(K,'q',"Haney. If I'm not here, you've got them. All right? You don't have to be good at it. You just have to be there."),(K,'q',"They look at whoever's still standing. That's all it is. That's all it ever was.")]}
DAY3={
'd3_open':[(T,'q',"Would you look at that. That's a sky."),(B,'q',"First one in nine days."),(T,'q',"It's beautiful. I hate it. They can see everything."),(K,'t',"So can the air force. If they come. Listen to me. One clip at a time. Every round has somebody's name on it, so read it first.")],
'd3_few':[(D,'q',"There aren't enough of us to go round the hill any more."),(K,'q',"Then we'll run.")],
'd3_main':[(A,'c',"They're forming up! All along the ridge! I can see all of them!"),(K,'s',"Let them come! Wait for the wall! Wait for the wall!")],
'd3_fire':[(A,'s',"I got one! I got him! Come on! Come on!")],
'd3_car':[(T,'s',"Another one! They've got another one! East road!"),(K,'s',"Same as before, Haney! Let it get close!")],
'd3_dry':[(B,'s',"That's it! I'm out! That's my last one!"),(T,'s',"Take their guns! Use their guns!"),(K,'s',"Fix it with your hands, then! Stay on this hill!")],
'd3_planes':[(T,'c',"What's that? Is that more of them?"),(B,'c',"No. That's not them."),(T,'s',"That's ours! That's ours! They came! Look at them! They came!"),(K,'s',"Get down, you idiot! They don't know which ones we are!")],
'd3_after':[(K,'c',"Sound off."),(T,'c',"Still ugly."),(B,'c',"Here."),(A,'c',"Here, Sarge."),(D,'c',"Here."),(K,'t',"All right. All right.")],
'd3_wait':[(T,'q',"What do we do now?"),(B,'q',"Same as yesterday. Sit here."),(D,'q',"Somebody's coming. Behind us. In the trees.")],
'd3_maple':[(S_,'c',"Halt! Maple!")],
'd3_in':[(S_,'t',"Fourth Armored. We've been trying to get to you for five days. How many of you are there?"),],
'd3_last':[(K,'t',"This is all of us."),(S_,'t',"You held this with that?"),(K,'t',"It's a crossroads. Somebody had to stand on it.")],
'd3_last_b':[(S_,'t',"You held this with that? What was it for?"),]}
ANS=[(who,'c',"Syrup!") for who in (H,T,B,A,D,K,Y,P)]
