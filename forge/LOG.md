# Forge log

**24 December 2026, first night.** Built the forge. Made: field car (master and headset), eight houses, nine trees, two wall sections, gatehouse. Fetched: ferns, grasses, nettles, trunks, stump, boulders, branches, barrel, bucket, lantern, doors, then the scans list. Lessons: pictures beat labels; separate dice for decisions; a part's grade matters. Next shift: the caravan wagon.

The unattended run did 49 jobs with no failures, and ten were then rejected by eye. The checks measure shape, not taste. The broken-roots scans are red earth and want recolouring to peat before use.

**24 December, night.** Matt agreed to nightly shifts, three a night. The whole shift was tested from a clean copy: set-up, search, a house, its picture, a scan, the index and the tests. The forest comes first: needles, then leaves.

**24 December, late.** Matt said the village was too uniform, and he was right: `variety.py` found 8 of the 10 forest houses were clones. They all shared one plan, one roof and one moss pattern. Every house has been replaced with a planned family of 20: thatch, slate and shingle, wings, lean-tos, dormers, porches, props, and settled walls. New: `matter.py` (brings in and recolours surfaces), `variety.py`, `yard.py` (log piles, fences, carts, wells, washing lines, troughs). The trees and rocks passed the clone test.

**24 December, second shift (three recipes, 17 assets).** The forest is alive. Made: dark firs `tree-fir-a` to `e`; oaks in summer and autumn leaf, `tree-oak-green-a` to `c` and `tree-oak-brown-a` to `c` (same letter, same tree, so one spot can change season: never put a green and a brown of the same letter in one scene); hanging moss `moss-hanging-a` to `c`, and bare oaks draped in it, `tree-oak-bearded-a` to `c`. New materials: fir bark, fir needles, green and brown oak leaves, hanging moss (`recipes/leaves.py`).

Turned down along the way: first needle sheet (packed so tight the boughs looked like flat leaves), first two moss sheets (bottle brushes, then icicles), first far versions (the fir lost its trunk, the oak had metre-wide leaves). No finished asset was rejected.

For the next shift:
- Leaves are cut-out sprays: `s.spray(...)` in `structure.py`, four to a sheet. `beard=1` hangs moss on any tree, `leaf=` and `full=` leaf an oak, `bare=` lifts a fir's skirt. `moss.curtain()` hangs moss on anything, so use it on `root-arch` and `willow-pollard`. A recipe with `SOFT=True` has no hit shape.
- Seeds did not repeat before tonight: Blender seeds its noise from the clock. Fixed in `structure.py`. The older bare trees, walls and gatehouse are fine as files, but building one again gives a different one, so do not rebuild them to change a detail.
- Look at the far version too, not only the near one. The shelf picture never shows it. Look in the real viewer (`world.js`) as well: the icicles only showed there, and the cause was shine, not colour.
- The shelf pictures show the moss darker than a scene does, because the camera is on its shaded side.
- `village.html` was left alone. It still has only bare trees: swapping some `tree-mast` for `tree-fir` near the path is the obvious next thing, if Matt wants it. Not tried on a real graphics card yet.
- Next in the queue: `root-arch`.
**24 December, last thing.** Matt asked for natural ground, centralised tools and a loop on realism. Made `forge.py` (one front door), `land.js`, `settle.js`, smoke, rooms behind windows, `stills.py`, `REALISM.md`. The village is rebuilt on a hill with 39 houses.

**25 December 2026, first shift (three recipes, 21 assets).** Made: oaks grown into arches over a path, `root-arch-a` to `g`; pollarded willows, `willow-pollard-a` to `d`, `f`, `g`; fen plants, `reed-bed-a` to `h` (a, d, h tall reeds; b, e reedmace; c, f, g sedge tussocks). New matter: willow bark, willow leaves, reeds, reedmace and sedge, the last three in summer and winter dress. Lanes in `world.js` now have ruts, water and trodden dents.

Turned down: `willow-pollard-e` (two lumps on top like ears: a toy). Changed after looking: arch crowns like pom-poms, willow knuckles like potatoes on sticks, side shoots like thorns, reed plumes that looked like broad leaves from ten metres, a tussock in a plant pot, footprints like a biscuit cutter. A bolder version of the square's cobbles was tried and undone: worse than what was there.

For the next shift:
- `forge/trial.html` is new. It stands anything on real ground in the real viewer: `put=id:x:z:turn:size`, `view=`, `wood=1`, `pond=1`. Most faults above only showed there.
- Every arch can be walked through: at least 2.7 m of headroom. `root-arch-a`, `b`, `e` and `g` are over 2.3 m wide between the legs at body height, `c` and `d` about 1.9 m. The path runs through along z.
- `tree.py` now lends its parts: `fuse()` melts limbs into one skin, `twigs()`, `bearded()`. Checked: `tree-oak-bearded-a` rebuilds exactly the same.
- `recipes/leaves.py` has `blade()` for drawing any long leaf.
- Reeds cost about 1,500 triangles or fewer a clump, so plant them thickly. They start 0.3 m below the ground, so they can stand in shallow water. Turn neighbours much the same way: the wind has them all over to one side.
- `variety.py alike` cannot judge soft things (no hit shape), so the reeds were compared by eye.
- Not tried on a real graphics card: the lanes' new relief adds work for every pixel of road.
- Next in the queue: `caravan-wagon`.

**25 December 2026, second shift (three recipes, 23 assets, and 11 bank pieces for realism).** Made: caravan wagons `caravan-wagon-a` to `h` (a wreck, b and d roped loads, c and e boarded, f and g covered, h bare hoops; e and g are two-wheeled carts); pyres `pyre-a` to `g` (a, e laid; b part built; c, d, f burnt out; g swept); peat stacks `peat-stack-a` to `h`. New matter: wagon cloth, waxed canvas, old sacking, hewn and sooted stone, wood ash, charred timber, dried turf. Realism: banks beside the lanes are now held up by dry-stone walls, with steps and turf edges (`bank-wall-a` to `e`, `bank-lip-a` to `d`, `bank-steps-a`, `b`).

Turned down: the first wagon family (six of eight were clones: all one length with one pole, so carts, roped loads, deep trays, pitched roofs and other poles were added); one cart, one wagon, two pyres and three peat stacks swapped for something more different. Changed after looking: hoops poking through the cloth, sailcloth stained like cowhide, torn edges like stairs, boulders striped like humbugs, ash that shone like wet lead, spikes of earth in front of the bank walls.

For the next shift:
- `variety.py alike` marks every bank piece CLONE. They were kept on purpose: they join end to end, so they must share an outline. By eye the stones all differ.
- Wagon wheels are 1.40 m apart and sit in the ruts of `land.track`. `asset.json` has `hooks`: where to hang the `lantern`. There are no horses yet.
- Nothing burns yet. A burnt-out pyre has a `smoke` point, but `world.js` has no flames: a lit pyre needs them.
- Canon, checked in the second brain: Moorrand is the peat-cutting town. It refuses peat for its dead, not for its hearths or its trade, so stacks belong there. Never put one beside a pyre.
- PROPOSED, for Matt to rule on: boarded wagons, the round pyre, and iron corner posts on pyres.
- `village.html` has the bank walls but no wagon, pyre or peat stack.
- `s.sheet(..., span=)` is needed for any closed lump, or its picture stretches into stripes. Cloth is now smooth-shaded: the washing lines will look better if rebuilt.
- `night.py` can outlast a two-minute limit: give it a longer one, and do not pipe it into `head`.
- `wall-drystone` can borrow `rubble()` from `bank.py`. Not tried on a real graphics card.
- Next in the queue: `jetty`.

**25 December, morning.** Matt asked for an anvil and a set designer. Made `anvil.html`, `inside.html`, `inside.js`, `dress.js`, `furniture.py` (32 kinds), `room.py` (8 rooms), `props.json`, `small/` for phones, fire and candle flames in `world.js`, and 27 household scans. The view from above found the designer's worst bug (bare walls): use it.

**25 December, sound.** Matt asked for a sound forge, tried on the gatehouse. Added `soundforge/`, `forge.py sound` and `sounds/gatehouse/`. Eight of nine sounds pass the critic; the chain fails, as no heavy iron chain is on the shelf. Matt has not judged any of them, so do not use them as finished. PROPOSED: the dead make no vocal sound at the gate.

**25 December, chains.** Matt chose by ear, blind: a remix of two real recordings for the gate opening, the first version for it closing. Added `soundforge/remix.py`, `synth.py`, `ears.json` and 773 credit-only recordings to the sound shelf. One needs a credit: see `CREDITS.md`.
**25 December, depth.** Matt: surfaces look like textures over shapes, and the footsteps neither match nor belong. Added heights to every material (`relief.py`), a depth shader, the form layer (`form.py`), `again.py`, jointless oak and stone faces, and `mechanics/gait.js`. Rebuilt rooms, furniture, houses and yard pieces from them. Matt has not heard the new footsteps yet, and the frame rate on a real phone is not measured.

**25 December, Stand To's crossroads.** Matt asked for more realism there, made with the forge. New recipes `ardennes.py` (a shelled farm: barn, farmhouse, pigsty, waggon and yard things) and `war44.py` (tank, jeep, parachutes, signs, graves and what soldiers carry): 59 assets, all named `ww2-`. New matter: olive paint, heavy rust, green shutter paint, painted signs. All of it is 1944: never for Aschehafen.

Fixed for everyone: `beam()` laid one stretched line of the picture across every plain timber, so boards looked like combed hair. Each face now shows a whole board. Older assets keep their old files until they are rebuilt.

For the next shift:
- `rag()` in `ardennes.py` builds a wall of real thickness with any ragged top and any holes, inside and out. `slates()` lays a roof in cells, so a hole has a broken edge. Both suit any ruin.
- Stand To tints one shared sheet of 16 surfaces and lays snow by shader, so its colours differ from the shelf's. `shelve()` picks the nearest shelf surface.
- `soot()` blackens round given points. The hit shape is now as detailed as the headset one for these.
- Weak spots: the tank's turret is plainer than a real one, and the two rifles are for lying in snow, not for holding.
- Not tried on a real headset.

**25 December, the gate.** Matt chose the gate opening (first version) and shutting (a slow creak and one massive door), blind and in the scene. The slam needs a credit: see `CREDITS.md`.
**25 December, second pass on the 1944 pieces.** Matt could see the triangles, and he was right: 8 to 14 sides on round things, and faces lit flat. All 59 were remodelled.
- `soften()` in `structure.py` is for everyone: put `ROUND=44` at the top of a recipe and light flows over anything gentler than 44 degrees and breaks at anything sharper. It works on loose faces and thin cloth.
- New in `ardennes.py`: `soft()` a stuffed or pressed box with rounded edges, `pipe()` wire or cord along a curve, `strap()` webbing, `loft()` a carved shape, `spl()` a curve through points, `fine()` how many sides. `spun()` in `war44.py` turns a smooth outline and lines the inside.
- Look at a piece from the distance a hand would hold it, not only from the shelf camera. That is where these failed.
- A recipe that needs light and close versions should spend sides on what is held and almost none on what is across a field.

**25 December, collisions and roofs.** Giving daub its depth moved the wall face 10 cm in, but the set designer and the shutters still measured from the old one: about 26 cuts a room. Added `pair` to `solid.js`, `fit.js`, `w.clear` and `test/fit.test.mjs`. Now none in 300 rooms, and only meant joins in the village. Small boards had one line of their picture stretched across them, so ceilings looked painted: mended in `form.py`. Slate roofs are now laid slate by slate, and thatch is laid in coats.
**25 December, bar and boots.** Matt chose the dock walk for the patrol (excellent) and called all four bars fake. His bass rule is in `soundforge/README.md`.

**25 December, soft things.** Sacks, pillows, blankets, cloaks and dropped cloths now come from a cloth simulation (`soft.py`), with four better weaves. Windowsills hold things, tall shelves keep clear of windows, and each window looks out on the village at night.

**25 December, in from the street.** `home-a` to `home-h` are built round `room-a` to `room-h`. `homes.js` and `street.html` join them: seven houses on a lane, all entered and left by script. On the way: middle rails no longer cross doors or windows on any house. The frame rate on a phone is not measured. The village (`village.html`) does not use `homes.js` yet.

**25 December, load and headroom.** Matt found the lane slow to load. It was packing, not the number of things. For the lane on a phone: 34.6 MB before you could walk is now 12.3; pictures in memory 403 MB, now 141; the worst moment, walking up to a house, drew 2.8 million triangles and now draws under 1.1. `fast.mjs`, `thin.js`, `weigh.py` and shadow stand-ins are new, and every page uses them. The BC pictures were checked by reading them back (35 to 49 dB). The ETC ones were checked with a separate decoder (35 to 51 dB) and have not been seen on a real phone. 5,143 stray previews in a folder called `--help` were removed.
**25 December, sounds in bulk.** First batch, the village: 421 recordings tried, 33 shipped, 7 short (cart, mud, firewood). Waiting for Matt to hear a sample of ten. Do not use it as finished until `sounds/village/sounds.json` says it passed.
**25 December, the quality floor.** Matt said Stand To's tank looked like low-quality material and asked for the floor to be raised. He was right, and the forge would not have caught it: nothing here measured a surface. Added `floor.py` (runs in `check`), `metals.py`, `coat.py`, `bake_in.py` and `materials/grit.webp`, a shared close-up layer. The limits come from measuring our own scans.
- Olive paint was marked as solid bare metal, and heavy rust as mostly metal. Both remade from scans, so every 1944 piece that wears them changes.
- All scanned things had their bumps read upside down (`world.js`): dents stood out and bosses sank in. Mended.
- `ww2-sherman` and `ww2-jeep` are now the game's own versions, with baked pictures and the close-up layer.
- The pieces that fall short are in `floor.json` under `owed`. Worst: the field car, the carved press, chest, cupboard and settle, and tarred, bare and worn timber, all too blurred up close.
- The floor measures; it does not see. It would pass an ugly thing. Look as well.
- Not tried on a real headset.

**25 December, walls, middens and a pigsty.** Matt: keep making the models better, only through the forge, and flag what is wrong with the forge. New recipes `drystone.py` (a wall laid stone by stone; `lay()` builds any wall with any top and holes, for other recipes), `midden.py` and `sty.py`, and new matter `straw/rotten`. `pack.py` came in from Stand To and now checks what it packs. Snags have their own list: `SNAGS.md`. `wall-field-d` and `wall-field-e` are marked `needs a look`: their touch shape is up to 100 mm out where they have collapsed. Not tried on a headset.
**25 December, light.** Matt felt the rooms were still uncanny and asked whether light should be the top of the pyramid. It is now: `light.py`, `light.c`, `lit.js`, `light.html`. The first room is seed 5. It looks far more solid and costs less to draw. The biggest surprise was how dark our materials are: with their true paleness, twice as much light comes back off the walls. Next: honest paleness in matter itself, things that move inside a baked room, then the lane.

**25 December, every asset speaks.** Matt: assets need all their parts, sounds included. All 445 have a voice card (`sounds/voices.json`): 88 shared sounds, 250 takes, 1,692 jobs. 168 takes are new, from 722 tried. `forge.py check` now fails on a silent asset. Still missing: the gate's bar, which Matt called fake; a heavy timber knock stands in. Thin, one take only: winch. Nothing in `sounds/things/` has been heard yet: his sample is waiting. The village batch was cut before the ringing-tail fix and may be worth a second pass.

**25 December, seeing through things.** Matt said yes to the two checks and the farm. New: `compare`, `daylight`, `facing.py` (`coursed` wall stones, `heads` for broken tops, `slated` roofs) and `right_way()` in `structure.py`. The barn and farmhouse are rebuilt with them. Two mistakes worth knowing: a sheet given a back must split into the same triangles as its front, or the two show through each other; and a checker that reports nonsense should be doubted before the thing it checks. Not tried on a headset.
**25 December, honest paleness and a lit lane.** 77 surfaces lifted to about their real paleness, by a number on the card, so the pictures are untouched. The lane's light is kept in the air (`airlight.py`), and its seven rooms are worked out one by one. Doors are now as wide as their frames. Two traps: anything lit beforehand must still receive the moon's shadow, or moonlight comes through the walls; and a room worked out with its doorway open fills with sky, so homes take only two fifths of it. "New people" is gone from the lane, because each room's light belongs to its furniture. The lane is 22 MB to start straight from the branch, over its 20 MB budget; the packed copy is under 17.

**25 December, sharp, small and dirty.** Matt: buildings blurred in the game though the model looks great, a little too clean, and too big to ship. Cause of the blur: the game's shared sheet held each surface at 512 dots, the shelf at 2048. Now 1024 and squeezed on the chip (`thin.stack`). Also: a size limit for headset pieces (`budget.json`), squeezed game packs (`pack_small.mjs`), weathering on every building (`grime`), `only=[...]` for the village so a game can have a few of its houses, and rust and paint in Stand To's sheet from scans. Check pictures at the size people will see them: 800 dots wide hid this for a day. Not tried on a headset.
**25 December, slow and odd.** Matt: slow to load, odd things in the light, maybe the frame rate. Done: nearly half the shader programs gone, pictures squeezed in one wait instead of eleven, stored light packed smaller, nearest things drawn first, unseen lamps skipped, a quicker governor, and only two rooms' light kept in memory. The oddities: a window's glow winked out when it stopped being one of the eight nearest (now it fades), and seven overhanging houses had no floor over their joists, so you saw into the lit bedroom. Speed on a real phone is still unknown: software drawing gives no useful guide to it, so the page now reports its own.
**25 December, the pyramid made real.** Matt worried that the forge was making hybrids, and an audit said he was right. `PYRAMID.md` is now the one description of the seven layers. The best private code moved to a shared bench (`forge/bench/`, 51 parts), word for word: 323 of 328 assets come out identical, point for point, on PC and headset. The other five were meant to change. The handcarts and the hay waggon now have the wheelwright's proper wheels, and the pigsty has the shared slates. Every asset's card lists its forms, parts and finishes, and `forge.py pyramid` runs inside `check`.

For the next shift:
- **Parts before assets.** `python3 forge.py parts <word>` first. If a part is missing, make it on the bench with `@part(...)`, look at it, then write the recipe that uses it.
- `forge/assets/wright.py` and `facing.py` have gone: they are `forge/bench/wright.py`, `stone.py` and `roof.py`. Moss, limbs, turf, straw and logs are in `growth.py`; wire, webbing, tins and tyres in `bent.py`; windows, doors, gables and ironwork in `wall.py`.
- A rehearsal of a shift from a clean copy found that three parts did not work outside their old recipes. All 51 now build on their own in every version, and `check` tries them each time.
- 49 old debts are in `forge/pyramid.json`. Pay one off each shift. Best first: `pyre.stone`, which clears seven pyres at once.
- Matt has not chosen between the stoneworks. Do not restyle them or add another.
- The check found a real fault on its first day: shared slates had no underside in the headset version. Mend faults like that in the part.

**25 December, late: privy, pigsty, roofs.** The privy got hinges, a latch, the heart in the door, a seat, mending boards and stones under it. Pigsty: the headset version no longer spends stones on the dark insides, which paid for smaller ones outside. Look at a piece from where the player stands before choosing what to improve: the plan was village walls nobody can see, and the real fault was the roofs.

**25 December, night: the anvil became a workbench.** Matt wanted somewhere to explore assets by light, detail and physics, so `anvil.html` grew instead of a second tool being built. Code in `anvil.js`, physics in `tumble.js`. `props.json` now carries `uses` and `shared`. Lessons: a thin bright line under a pot was shadow leaking through a one-sided shape, so on the anvil both sides throw shadows. The split between two versions found a real fault in its first hour (dark plaster, see SNAGS), which no number had caught.
**25 December, late: the contract, dials and families.** Matt agreed the shape: narrator, scene smith, asset forge, character crafter and sound forge, with a material forge underneath, an engine under everything and a checker. `CONTRACT.md` is the one page. Lessons: mossy is a condition, not a child, or every kind needs making again for every state. Noise on one grid shows as blocks up close, so turn the second octave. Lichen without patches looks like polka dots. A stone narrower at the foot looks dropped there, so press the lower half flat and bury it.

**25 December, near midnight: causes.** Matt loved the dials and asked whether a scene builder could use them. Now it can: a scene file lists things and what has happened, and `causes.js` sets the dials point by point, so a wall is black at the end by the fire and clean at the other. Lessons: an object has to know its age or a week-old barrel gets fifty years of moss. The clash test caught the barrel and the woodpile inside the cottage wall, which looked fine by eye. Strewn grass was half the triangles in the scene.
**25 December, late shift: yards, wall feet, a jetty.** Realism: the first two unticked lines. Every house has a worn path to its lane, the eaves drip, seven kitchen beds, three middens, straw where it gets dropped, and rank growth against the walls and fences. The turf in the village was far too green by moonlight, so `world.js` now greys it (this changes every page that uses `world.ground`). New: `garden.py` (seven beds), `strewn.py` (four), `verge.py` (eight), `jetty.py` (five); parts `greens` and `hurdle`; matter `leaf/greens`. The jetty stands in the mere in the village's fen view.

Rejected: a sixth jetty, a near copy of the fifth. The first cabbage leaf, which looked like a torn rag, and the first grass strip, which was too thin to see. Two jetties were changed because the clone check caught them.

For the next shift:
- The way up the main lane was walked by script before and after. 35 of 39 doors can be reached in a straight line from the lane.
- Stills are slow now that they wait for everything. Ask for two views at a time.
- The bench of parts still owes its debts: none was paid this shift.
- The village holds 1,254 MB of pictures on the graphics chip against a budget of 1,200. It was 1,354 when the shift began. `soft` in `openKit` is the way to save more.
- Not tried on a headset or a real graphics card.

**26 December, first shift: the foot of the walls, the palisade, and fish racks.** Realism: two lines ticked. 47 things now lean against the houses, each felt for with the wall itself and kept off doors, lanes and glass. The settlement wall is no longer two lengths repeated but eight, in round trunks with axe-cut points. New: `wallside.py` (twelve), `palisade.py` rewritten (eight), `fish_rack.py` (six: five on the bank by the jetty, one in a yard). Parts: `trunk-post` (any standing trunk, pointed, sawn or snapped), `crock-broken`, `fish-dried`, `lashing`. Matter: `food/fish`, painted by `forge/fishskin.py` over a leather scan, with flesh on one half and skin on the other. The jetty's piles now use `trunk-post`.

Rejected on the way: square palisade posts with pencil points; the first fish, which looked like cardboard labels until they had their own skin; pots lying on their broken side, which seemed to float; a heap of stones that ran through a pot; moss up the whole height of the wall, which looked like carpet.

For the next shift:
- The main lane was walked by script from the gate to the square, and 38 of 39 doors were reached from the nearest bit of lane. `house-fen-b` is the one that was not.
- `forge.py stills` can now stand anywhere: `forge.py stills village.html "@-9.5,-62,1.5:-15,-55,1"` (x, z, height, then what to look at).
- The clone check calls seven of the eight palisade lengths clones. They were judged by eye instead: see SNAGS.
- Small strewn stones and pots are in the hit shape, so people step over them and do not walk through.
- `trunk-post` would do for the posts under the fen houses, which are still square.
- Not tried on a headset or a real graphics card.
- The village holds 1,182 MB of pictures on the graphics chip, against a budget of 1,200. The new surfaces took it to 1,467, so the depth of most surfaces is now kept at 1024 (`soft` in `openKit`). There is little left to save that way: a new surface needs one taken out.

**26 December, second shift: turf, mud, boat sheds, and a slot in every thatched roof.** Realism: three lines ticked. The village yards were woodland floor, orange leaves and all; they are now thin worn turf with short grass standing off it, and earth where feet have been. Moonlit mud shone like snow because the ground kept a shine it should not have; only standing water shines now. Moss is olive. Those last two are in `world.js`, so every page with ground or moss changes. New: `boat_shed.py` (six: a lean-to, a great one, two small, two with half the roof robbed), `sward.py` (six), part `windlass-ground`, matter `ground/turf` and `leaf/sward`. Two sheds stand on the mere, each on ground dug level with its slip cut down to the water, and tubs, baskets and drowned trunks lie along the bank.

Mended in the part: thatch never met at the ridge, so a slot ran the length of every thatched roof. Eight village houses and a well are rebuilt. Rocks now sit in the ground at their lowest side; one had been hovering.

Rejected on the way: the first short grass, cut from the tall sedge picture, which shrank to yellow and green blobs, so it has its own picture of fewer, broader blades; turf at full brightness, which looked like baize; sleepers in fresh orange wood; one bark for every post.

For the next shift:
- The main lane, the bank and both sheds were walked by script. No page errors. The page is inside its budget: 1,187 MB of pictures against 1,200, 755 draws against 900.
- The great shed has no boat in it. `coldfen-boat-again` is at the top of the queue for that reason.
- `home-a`, `home-f` and `home-g` still have the slot in the thatch. They need their light worked out again when they are rebuilt.
- The ground now uses all 16 pictures some graphics cards allow. See SNAGS before adding another.
- No debt of parts was paid this shift. The ash chapel is next after the boat and is a big one: give it a shift of its own.
- Not tried on a headset or a real graphics card.
