# How to use the Ruddler kit

For any chat building a story or a game for Matt. Read this first, then use what is here before making anything new.


## One front door

`./setup.sh` once, then `python3 forge.py` lists every tool: find, plan, family, alike, make, bring, matter, master, night, stills, check, save. Tools are in the search too: `forge.py find "make several different ones"`.

**Any chat that makes something reusable puts it back here**: tool in `forge/`, listed in `forge/tools.json`; browser code beside `kit.js`; assets through `make` or `bring`. Then `check` and `save`.

## Inside a house

- `dress.js` is the set designer. `dress(props, { room, seed, who, moment })` fills an empty room and gives each piece a reason (`why`). `props` is `props.json`. `WHO` and `MOMENT` list the choices: a weaver at supper, a family that left in a hurry.
- It works in this order: the fire, the bed away from the draught, the table near light and fire, seats left as people leave them, the work of the house, shelves and pegs where hands need them, stores in corners, then small things in odd numbers with a gap left. A room must always leave a way through.
- `inside.js`: `openRoom(THREE, kit, world, props).show(set)` draws it. `inside.html` is the worked example, for a phone.
- A new piece joins in by saying where things go: `s.top(...)` and `s.hook(...)` in its recipe, and a tag of `house`. Then name it in `WHO` or in the designer's lists.
- Phones: `openKit(THREE, './', { small: true })` loads the light pictures in `small/`, which `forge.py check` makes.

## The anvil

`anvil.html#<name>` puts one object on its own: every version, its touch shape, its light, its sounds, a drop test with real physics, and Matt's notes. Look at anything new there before saving it.

## Natural ground and villages

- `land.js`: `openLand({ seed, hills, roll, fen, lanes, flats })` gives `height`, `slope`, `path`, `wet`, `shade`. Never use flat ground: even a yard has a fall to it. Pass its functions to `world.ground(...)`; `track: land.track` cuts cart ruts, puddles and prints along the lanes.
- `settle.js`: `settle(world, land, { bag, R, inside, skip, lanes })` grows houses along the lanes and digs a terrace for each.
- `banks(land, { R, walls, lips, steps, homes, inside })` in `settle.js`: holds up steep banks beside the lanes with dry stone, turf and steps. Call it after `settle` and before `world.ground`, then place what it returns.
- `world.smoke([[x, y, z], ...])`: chimney smoke. Houses list their chimneys in `asset.json` as `smoke`.
- Lit windows show a room with depth. No setting needed.

## Depth: nothing is a picture on a box
Matt, 25 December: stone, timber and daub have depth, and that has to be solved low in the pyramid. Two layers now do it, so everything above gets it for nothing.

- **Matter.** The blue of each `_orm` picture is the height of every point, and `relief` in `kit.json` says how deep that goes in metres. `python3 forge/relief.py` works it out for a new material. `world.js` uses it to make the surface shift, hide what is behind it and shadow itself. `openWorld(..., { steps: 8 })` for a phone, 14 for a PC, 0 for off.
- **Form** (`forge/form.py`), between matter and part. In a recipe use `s.beam` (hewn, waney, tool-marked), `s.masonry` with `s.path` (stones laid one by one round corners), `s.slab`, `s.flags`. Never wrap a wall picture round a block. Beams want a jointless wood: `timber/oak` and its colours. Set `s.fine = True` for things seen at arm's length.
- After changing a low layer: `python3 forge/again.py all` builds everything above it again, or name the recipes.

## Houses you can walk into
`street.html` is the example: a lane at night, light enough for a phone, where every door opens.

- **The house is built round the room.** `python3 forge/structure.py house home-x 611 room=room-a storeys=1 cover=thatch ...` takes its width, depth, door, windows and chimney from `room-a`. There are eight, `home-a` to `home-h`.
- **`homes.js`** does the rest: `const H = await openHomes(THREE, kit, world, props, [{ id, x, y, z, turn, seed }])`, add `H.group` and `H.doors` to the scene, and call `H.step(feet, t, dt)` each frame. The nearest house is furnished, its door opens as you come, and its light stays inside its walls.
- **Openings.** In a recipe a hole can be `'way'` (doorway, no door) or `'gap'` (window, no glass). The door is its own piece, `door-leaf-a` to `-c`.
- **Walking** goes by the door: see `way` in `street.html`. Test every house in and out after a change.

## Cloth falls
`forge/soft.py` drops, fills or hangs real cloth with Blender's own simulation, and the shape it settles into is the piece. In a recipe: `K = soft.sack(...)`, `soft.pillow(...)` or `soft.sheet(...)`, then `s.cloth(matter, K, at)`. Never draw a fold by hand. Weaves: `cloth/burlap`, `cloth/flax`, `cloth/homespun`, `cloth/fleece`.

## Light: the top of the pyramid

`python3 forge.py light 5 house` takes the room that seed 5 makes and works out its light once, properly: about 8 minutes, or 80 seconds with `--fast` for a look. `lit.js` shows it. `light.html` is the example, with a button between old and new.

- It drops every triangle nobody in the room can see, then joins what is left into one piece for each material.
- For every spot, about 12 mm across, it stores how much of each flame can be seen (`v.webp`) and what has bounced off everything else, kept apart for the fire, the candles and the moon. So each flame can flicker and take its own bounced light with it.
- Grain and shine still answer to where each lamp really is, so walls do not go flat.
- No shadows are drawn while you look. This room went from 91 draws to 40, and from 505 on the frames when shadows were redrawn.
- **Honest paleness.** Every surface's card in `kit.json` says how much light it gives back (`gives`, a share of 1) and what its picture must be multiplied by to get there (`pale`). `world.js` and `light.py` both read it. The figures are Claude's estimates of real materials, not measurements.
- Not for things that move indoors yet.
- For a house standing in a place: `forge.py light street:2 lane-2`, then hand `openHomes` `{ lit: 'lit/lane-' }`.

**Out of doors**, light is kept in the air: `forge.py airlight street lane` (about 4 minutes) fills a grid of points half a metre apart with what comes from the sky, off the ground and walls, and from windows and lamps, and from which side. Hand it to `openWorld` as `{ air: await openAir(THREE, kit, 'lit/lane/') }`. Everything takes its light from it, moving things too. The moon stays live. A lamp indoors reaches outside only through the open door, and the patch it throws widens as the door swings. `street.html?dark` shows the lane without any of it.

## Light on its feet

Detail is paid for in three places: the road (megabytes), the graphics chip's memory, and drawing. Spend on what is near the eye and nowhere else.

```js
import { thinner } from './thin.js';
const kit = await openKit(THREE, './', { small: true, fast: true, thin: thinner(renderer) });
```

- `fast`: shapes come from `fast/`, packed to a fifth or less. `forge.py check` makes them (`forge/fast.mjs`). Exact to a third of a millimetre.
- `thin`: colour and normal pictures are squeezed as they arrive and stay squeezed, at an eighth and a quarter of the memory. ETC2 and EAC on phones and headsets, BC1 and BC5 on PCs. Pictures with holes cut in them, and `_orm`, go up as they are.
- `w.place` brings a `pc` shape only when somebody comes near. `w.coming` says how many are on the way, and `await w.ready(camera)` waits for the first ones and works out every material before you show anything.
- Moon shadows are thrown by one plain shape for each asset and redrawn when you have moved 4 m. If something that throws a shadow moves, call `w.reshade()`.
- **A lamp with a shadow looks six ways, so it draws everything round it six times.** Never let one see the whole scene.
- **Never write a number into a shader if it can be a uniform.** Each different number makes the phone compile the whole thing again. Taking the depth of each surface out of the source cut the lane from 110 programs to 62.
- `street.html` has a governor worth copying: fewer dots when it is slow, then no carved depth, and both back when there is time. Tap the title on the page to see frames a second, sharpness, how long each part of loading took, and the graphics chip.
- `python3 forge.py weigh street.html phone` measures all of it against a budget. Run it before a scene goes out.

## Nothing inside anything else
Matt, 25 December: whatever the engine, the collision has to be good enough that assets never overlap or clip. Place things roughly, then let these make them fit. Never place by a number alone: surfaces have depth, and it changes.

- `solid.js` `pair(a, matA, b, matB)` answers "do these two cut?" with real triangles against real triangles, for any small move.
- **A room:** `fit(set, props, world)` in `fit.js`, run for you by `openRoom`. Each piece slides out of the wall, comes down until it rests, goes up to its hook, or is left out.
- **Outdoors:** `await w.clear(spots, { order, join, skip })` before `w.place`. What comes later in `order` gives way. `join` names things meant to run together, like fence panels.
- **The proof:** `node test/fit.test.mjs 300` sets 300 rooms and checks them with a second test. One cut deeper than 4 mm fails it. `forge.py check` runs 100.
- If you move a surface in a recipe, move what measures from it: `room.skin` says how far the inside wall stands in from the plan.

## Your own feet
`mechanics/gait.js` gives speed, head movement and the moment each foot lands from one clock. Play them with `kit.foot`, never `kit.play`: people tune out their own steps, so they are about a sixth as loud as anybody else's. Call `kit.warm('stone', 'step')` at the first touch, or the first step is late.

## The idea

Four layers, in this order:

1. **Matter.** Timber, stone, iron. Each one has several looks (tarred oak, bare oak) and its own sounds (tap, hit, brush, scrape, footstep). Looks and sounds belong to the matter, not to the object.
2. **Shape.** A thing is a shape whose parts are each given a matter.
3. **Weather.** Wet, snow and ash lie over whatever is underneath. One setting for the whole scene.
4. **Light.** Sky, sun or moon, reflections, fog and exposure, changed together.

**Every asset has a voice.** `sounds/voices.json` says what each one does (a jug: tapped, put down, broken; a door: opened, shut, latch, knocked) and which recording does it. In a page:

```js
import { voices } from './voice.js'; const V = await voices(kit);
V.of('door-leaf-a');                                  // what it can do
V.say('door-leaf-a', 'open', { at: point });          // a different take each time
const quiet = V.live(object, 'fire-pit');             // whatever it does by itself; call quiet() when it goes
```

A new asset gets a voice by itself when `forge.py check` runs, from its family, or guessed from its matter and marked so. If it does something new, add a line to `soundforge/voices.py`. The check fails on any silent asset, and on a 1940s sound in anything that is not a 1940s thing. `judged` on a playing sound says whether Matt has heard it.

A sound comes from two materials meeting, not one. `kit.strike('iron', 'timber', .8, point)` works out both sides.

## Start

```js
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js';
import { openKit } from './kit/kit.js';
const kit = await openKit(THREE, './kit/');
const rig = kit.light(scene, renderer, 'moon');        // moon candle grey low fog
rig.reach(8);                                          // metres of shadow around the middle
scene.add(await kit.thing('coldfen-boat'));
scene.add(kit.box('stone/granite', 2, .5, 1));         // metres. Also kit.ball(id, radius)
kit.weather({ wet: .6, snow: .3, ash: 0 });            // 0 to 1
const man = await kit.person('Tully'); man.play('jog'); // then man.step(dt) every frame
button.onclick = () => kit.wake();                     // sound needs a touch first
kit.play('timber', 'creak', { at: point, gain: .6 });
kit.ears(camera); rig.step(seconds);                   // every frame
```

- Names are in `kit.json`. A wrong name throws an error that lists the right ones.
- Your own shape: `kit.mesh(kit.uv(geometry, 'timber/bare'), kit.material('timber/bare'))`. `kit.uv` lays the material on at its true size.
- Your own material can take the weather too: `kit.weathered(material)`.
- Built for three.js r180 or later. The only shade is still on r128 and needs moving before it can use the kit.

## Rules

1. **Make whole sets.** If a kit has a bed it should have the blanket, the cradle and the chamber pot, whether or not a scene needs them yet (Matt, 25 December).
2. **Reuse, then recolour, then make.** A new look on an old matter is cheaper than a new matter.
3. **What you make goes back in**, with its recipe in `recipes/`, a line in `kit.json`, and where it came from in `CREDITS.md`. CC0 or made here, unless Matt agrees otherwise.
4. **Everything is in metres**, stands on y = 0, and faces +z.
5. **One material per thing.** The Quest 2 minds the number of separate objects far more than the number of triangles. Aim for under 100 objects drawn and 300,000 triangles in view. Give anything over 1,500 triangles a far version.
6. **Matt judges the sound.** Claude cannot hear. Measure against a recording, then ask him. The catalogue has buttons for this, and he can paste his notes into a chat.
7. **The look:** grounded, worn, heavy. Real sizes, real wear, no cartoon.
8. **Stand To's pieces carry 1944 with them.** The crate says US Army and the cross is a German crucifix dated 1871. Do not put them in Aschehafen as they are.

## Changing things

- Materials: `python3 recipes/materials.py`, after `recipes/oak.py` for the timber looks (it writes PNGs to `sheets/`, which are then saved as WebP).
- The boat: `recipes/boat.py`, using Blender as a Python package (`pip install bpy`).
- Leaves and needles: `recipes/leaves.py`. A look marked `cut` in `kit.json` is a sheet of four sprays with the gaps cut out. In a recipe, `s.spray(...)` hangs one; leaves bend, so they are never in the hit shape.
- Sounds: `sound.js` holds the physical numbers for each matter. `recipes/recordings.py` fetches the real ones.
- Voices: `recipes/voice.py`, with the cast in `kit.json`.
- Check: `node test/sound.test.mjs && node test/mechanics.test.mjs`, then open `index.html` and look.

## The forge: how new things get made

The library is a pyramid. Each level is built from the one below, and every item has a card in `cards/`.

| Level | What it is | Example |
|---|---|---|
| Matter | A scanned surface and its sounds | black timber, oak bark |
| Finish | Matter plus what has happened to it | chipped army paint over steel |
| Part | A piece that goes into bigger things | wheel, seat, shovel |
| Asset | A finished thing | field car, fen house |
| Scene | A place | `village.html` |

**Asked for something new:**

1. List what it needs. `python3 forge/find.py --plan needs.json` says *have*, *fetch* or *make* for each.
2. Search by meaning (`find.py "something to dig with"`) and by picture (`--look`). Labels lie: the best word match for khaki canvas was highlighter yellow.
3. Two shelves are indexed: ours, and 5,143 free (CC0) items on Poly Haven and ambientCG. Fetch one with `forge/bring.py`.
4. Make only the gap, and add it to the library with a card.
5. Look at it. `forge/picture.py` takes its picture. `forge/trial.html` stands it on real ground at walking height (`forge.py stills "forge/trial.html?put=..."`).

**Three ways to make a thing**

- **Shared materials** (`forge/structure.py`): houses, walls, trees. They use the kit's materials and store only their wear, so a village costs no more pictures than a hut.
- **Its own pictures** (`forge/make.py` for a path-traced master, `forge/step.py` to step it down): vehicles, props, anything seen close.
- **A scan off the shelf** (`forge/bring.py`).

**Versions.** One recipe builds them all, so they always match.

| Version | For |
|---|---|
| master | Stills and film. Near-photographic, minutes a frame |
| pc | Up close on a PC |
| headset | Quest, or a PC in the middle distance |
| far | The background |
| hit | Exact touch. Each triangle knows its matter. The distance from the real surface is measured and stored |

For a story where you sit still, light can be baked in too (`step.py --light`): the path-traced look at almost no cost. For a game with moving light, don't.

**Borrow before building.** `forge/assets/wright.py` has bent and turned pieces, cartwheels, barrels, sacks, crates, bales and loose rocks. `pyre.py` has split cordwood, dressed blocks and heaps. `peat.py` has rough bricks laid any way.

**Decisions and decoration use separate dice.** In a recipe, anything that changes *what is there* comes from `s.p`, asked in the same order in every version. Otherwise the hit shape's chimney ends up on the other side of the house. It did.

**Names:** `kind-variety-letter`, plain English, noun first: `house-fen-a`, `tree-oak-b`.

**Grades:** a card's grade is the closest it can be seen: master, pc or headset. Never put a lower grade in a higher one.

## Whole places

`world.js` draws crowds of assets at the right detail, with fog that glows round lamps, wet ground, moonlight and exact touch. `village.html` is the worked example. It is for a PC.

```js
const w = await openWorld(THREE, kit, scene, renderer);
w.hour('night');                                             // night, fen, deep
await w.place('house-fen-a', [{ x: 0, z: 0, turn: 1.6 }]);
w.lamp(3, 2.5, 0);
const hit = w.touch.ray([0, 1.6, 9], [0, 0, -1]);            // { t, point, normal, matter, thing }
const step = w.touch.walk(feet, [0, 0, -.05], { ground: w.height });
w.step(camera, seconds); w.draw(camera, seconds);
```

## Overnight

`forge/queue.json` is the worklist and `forge/SHIFT.md` says how to work a shift. `forge/night.py` does scans and variants by itself. New recipes need a mind on them.

## Still to come in

Tide and moon shade (The only shade), living faces and guns (Stand To), sword duels (Riposte). Clothes and bodies for Aschehafen do not exist yet. The bare pines (`tree-mast`) are still poles: use `tree-fir` near the path.

## Quality floor
`python3 forge.py floor` measures every surface against `forge/floor.json` and `check` fails if anything new falls short. To paint a thing of your own, use `forge/coat.py`, then `forge/bake_in.py`. In a page, `kit.gritty(material, maskPath, span)` lays the close-up layer over any baked picture; things with `grit` in their card get it by themselves. The rules are in `forge/SHIFT.md`.
